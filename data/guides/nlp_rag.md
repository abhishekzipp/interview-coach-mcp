## The modern NLP pipeline

Classical NLP was a long chain of hand-built stages: sentence splitting, stemming, part-of-speech tagging, parse trees, named-entity extraction, then a task-specific model on top. Each stage had its own errors, and they compounded.

Most of that has collapsed. A modern pipeline is short:

Notice what is **absent**: no stemming, no stop-word removal, no lemmatization, no parse trees. Those techniques existed to compress vocabulary and impose structure for models that could not learn it. Transformers learn structure from raw text, and destroying morphology now costs you information. If you find a 2015-era tutorial telling you to strip stop words before embedding, ignore it.

### What still matters

| Concern | Why it survived |
| --- | --- |
| **Cleaning** | Extraction artefacts — broken PDF layout, navigation boilerplate, duplicated headers — genuinely poison embeddings |
| **Chunking** | Entirely new, and the highest-leverage decision in the pipeline (Sections 4–6) |
| **Normalisation** | Light touch only: consistent whitespace, unicode normalisation, fixing encoding errors |
| **Structure preservation** | Tables, headings and lists carry meaning — flattening them loses it |

In document-heavy domains the extraction step dominates quality. A regulatory PDF with multi-column layout, nested tables and footnotes can be extracted into fluent text or into unreadable interleaved fragments — and no amount of clever retrieval recovers from the latter. Budget real effort for extraction before tuning anything downstream.


## Tokenization

Before a model sees text, the text becomes integers. How you split it determines vocabulary size, sequence length, cost, and how gracefully the model handles words it has never met.

### Why not words, and why not characters

| Unit | Problem |
| --- | --- |
| **Whole words** | Vocabulary explodes (millions of forms), and any unseen word becomes a useless `<UNK>`. "Tokenization", "tokenizing", "tokenized" are three unrelated entries. |
| **Characters** | Tiny vocabulary, no unknowns — but sequences become enormously long, and the model must relearn that "c-a-t" means cat from scratch. Attention is quadratic, so length is expensive. |
| **Subwords** | **The compromise everyone uses.** Common words stay whole; rare words split into meaningful pieces. Nothing is ever unknown. |

### Byte-Pair Encoding, the dominant scheme

BPE is learned from data by repeated merging. Start with every character as its own token. Count all adjacent pairs across the corpus, find the most frequent pair, and merge it into a single new token. Repeat until the vocabulary reaches the target size. Frequent sequences like "ing" and " the" become single tokens because they merged early; rare words never merge fully and remain assembled from pieces.

```
Start:   l o w e r   l o w e s t   s l o w
Merge 1: "l"+"o" → "lo"      (most frequent pair)
Merge 2: "lo"+"w" → "low"
Merge 3: "e"+"s" → "es"
...
Result:  "low" "er"    "low" "est"    "s" "low"
         ↑ common stems become single tokens; endings are reusable pieces
```

**Byte-level BPE** (used by GPT models) applies this over raw bytes rather than characters, which guarantees that *any* input — emoji, Devanagari, corrupted bytes — is representable without an unknown token.

### The consequences you will actually feel

| Effect | Detail |
| --- | --- |
| **Cost is per token** | English averages roughly 1 token per 0.75 words. Code, JSON and non-Latin scripts are far less efficient — the same content in Hindi or Tamil can cost several times more tokens than in English. |
| **Character tasks are hard** | "How many r's in strawberry?" is difficult because the model sees a few opaque subword tokens, not letters. This is a tokenization artefact, not a reasoning failure. |
| **Numbers split oddly** | "1234" may become "12"+"34". Arithmetic suffers; some newer tokenizers split digits individually to fix this. |
| **Whitespace matters** | " the" and "the" are different tokens. Trailing spaces in prompts can subtly change behaviour. |

Always measure token counts with the **actual tokenizer of your model**, never by estimating from characters. Chunk sizes, context limits and cost forecasts all depend on it, and the ratio differs substantially across languages and content types.

```
import tiktoken
enc = tiktoken.get_encoding("cl100k_base")
tokens = enc.encode("Regulatory compliance documentation")
print(len(tokens), [enc.decode([t]) for t in tokens])
# count, and exactly how it was split — check this on YOUR domain text
```


## Embeddings in practice

Guide 2 introduced embeddings as learned vectors where meaning becomes geometry. Here we care about the applied version: turning a **passage** into one vector that supports search.

### From word vectors to sentence vectors

Static embeddings gave each word one fixed vector. Transformer encoders give **contextual** vectors — "bank" differs by sentence. But retrieval needs a single vector for a whole chunk, so token vectors must be pooled:

| Pooling | Method | Notes |
| --- | --- | --- |
| **CLS token** | Use the special first token's vector | Only meaningful if the model was trained for it |
| **Mean pooling** | Average all token vectors | Simple, robust, very common |
| **Weighted / attention pooling** | Learn which tokens matter | Used by stronger embedding models |

A raw LLM is **not** a good embedding model. Purpose-built embedding models are trained with **contrastive learning**: pull genuinely related pairs (a question and its answer) together in vector space, push unrelated pairs apart. That objective is what makes the resulting space useful for search. Using mean-pooled hidden states from a generative model usually retrieves noticeably worse.

### Measuring similarity

cos(a, b) = a · b‖a‖ ‖b‖

The dot product from Guide 1, divided by both vectors' lengths. Dividing out magnitude leaves only **direction**, which is what we want: a long document and a short question about it should match on meaning, not on length. The result runs from −1 (opposite) through 0 (unrelated) to 1 (identical direction). If vectors are normalised to unit length beforehand, cosine similarity and dot product become the same computation — which is why most vector databases normalise on ingest.

### Choosing an embedding model

| Consideration | What to weigh |
| --- | --- |
| **Dimension** | 384 to 3072 typical. Larger captures more nuance but costs storage and search time. Some models support truncation to a smaller dimension with graceful degradation. |
| **Max sequence length** | Often 512 tokens. **Text beyond this is silently truncated** — a chunk longer than the limit loses its tail entirely. |
| **Domain fit** | General models handle general prose. Legal, medical and code benefit measurably from domain-tuned models. |
| **Symmetric vs asymmetric** | Question→passage search is asymmetric; models trained for it often expect **instruction prefixes** like `"query: "` and `"passage: "`. Omitting them degrades quality. |
| **Multilingual** | Needed if queries and documents differ in language |

**The truncation trap.** If your embedding model handles 512 tokens and you feed it a 1,500-token chunk, most libraries truncate without warning. Two-thirds of that chunk is then unrepresented in its own vector — it becomes unfindable. Your **chunk size must respect your embedding model's limit**, which is the first hard constraint on the chunking decisions coming next.


## Why chunking decides everything

Chunking is the least glamorous and most consequential decision in a retrieval system. Teams spend weeks tuning prompts and swapping models while the real cause of poor answers is that their chunks were split badly on day one.

### The two failure modes

**Why large chunks fail is worth understanding precisely.** A chunk's embedding is roughly an average over its content. One highly relevant sentence inside twelve irrelevant paragraphs contributes perhaps 5% of that average — so the chunk's vector points mostly at the irrelevant material and never surfaces for the query it should answer. Dilution is not a rounding error; it is the dominant effect.

### The tension, stated plainly

|  | Small chunks | Large chunks |
| --- | --- | --- |
| Retrieval precision | **High** — focused vectors | Low — diluted vectors |
| Context for the LLM | Poor — fragments | **Good** — self-contained |
| Pronouns & references | Often broken ("it", "this section") | Usually resolved |
| Token cost per query | Low | High |
| Index size | Larger (more chunks) | Smaller |

The whole art of chunking is resolving this tension — and the best strategies refuse it entirely by **embedding something small and precise while giving the LLM something large and complete**. Several techniques in the next section do exactly that. Once you see it, most chunking decisions become straightforward.


## Every chunking strategy

Nine approaches, from crudest to most sophisticated. For each: how it works, what it costs, when it is the right answer, and when it is not.

### 1 · Fixed-size chunking

Split every N characters or tokens, ignoring content entirely.

```
chunks = [text[i:i+1000] for i in range(0, len(text), 1000)]
```

| Pros | Cons |
| --- | --- |
| Trivial to implement; perfectly predictable sizes; fast | Cuts mid-sentence and mid-word; destroys logical units; ignores all structure |

**Use when:** you need a quick baseline, or the text genuinely has no structure (transcripts, log streams). **Avoid when:** anything better is available — which is nearly always.

### 2 · Recursive character splitting

Try to split on the most meaningful separator available, falling back progressively: paragraphs (`\n\n`) → lines (`\n`) → sentences (`.` ) → words → characters. Split on the largest unit that keeps chunks under the size limit.

```
from langchain.text_splitter import RecursiveCharacterTextSplitter
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000, chunk_overlap=150,
    separators=["\n\n", "\n", ". ", " ", ""],   # tried in order
)
chunks = splitter.split_text(text)
```

| Pros | Cons |
| --- | --- |
| Respects natural boundaries where possible; still bounded in size; sensible defaults | Boundaries are syntactic, not semantic — a topic shift mid-paragraph is invisible to it |

**Use when:** you want a strong, low-effort default. This is the correct starting point for most projects. **Avoid when:** the document has rich structure (Markdown, code, tables) that a structure-aware splitter could exploit.

### 3 · Document-structure chunking

Split along the document's own hierarchy: Markdown headings, HTML sections, PDF headings, code functions and classes.

| Pros | Cons |
| --- | --- |
| Boundaries align with authorial intent; headings become natural metadata; sections are usually self-contained | Section sizes vary wildly — one heading may cover two lines, another twenty pages; requires reliable structure extraction |

**Use when:** documents are well-structured — technical docs, SOPs, regulations, wikis, codebases. Pair it with a size cap that further splits oversized sections. **Avoid when:** structure is absent or extraction is unreliable.

For regulated documents this is usually the right backbone. A clause or numbered subsection is a genuine semantic unit, and its heading path ("4.2.1 Deviation Handling") is exactly the metadata you want attached for filtering and citation.

### 4 · Semantic chunking

Embed each sentence, then walk through comparing consecutive embeddings. Where similarity drops sharply, the topic has shifted — cut there.

Concretely: compute cosine similarity between sentence i and i+1 across the document, producing a similarity curve. Choose a threshold — often a percentile of the observed distribution rather than a fixed number, since documents differ — and split at every dip below it. Chunks then correspond to stretches of topical continuity.

| Pros | Cons |
| --- | --- |
| Boundaries follow meaning, not formatting; chunks are topically coherent | Expensive (an embedding per sentence at ingest); threshold needs tuning; unpredictable sizes; can misfire on terse or list-heavy text |

**Use when:** documents are long-form prose with poor structural markup, and retrieval quality justifies the ingest cost. **Avoid when:** you have good structure already, or the corpus is huge and re-indexed often.

### 5 · Sentence-window retrieval

Embed **individual sentences**, but store with each one a window of its neighbours. Retrieve on the precise sentence vector, then hand the LLM the surrounding window.

This is the first strategy that dissolves the small-versus-large tension rather than compromising on it. The **search unit** is tiny and precise, so no dilution. The **context unit** is large enough to be coherent. You are no longer forced to pick one.

| Pros | Cons |
| --- | --- |
| Excellent precision with intact context; simple to reason about | Many more vectors to store; windows overlap so context is partly duplicated across results |

**Use when:** answers hinge on specific sentences — policies, definitions, requirements, FAQs. **Avoid when:** answers require synthesising across a whole section.

### 6 · Parent-document retrieval

The same principle at a larger grain. Split into small child chunks for embedding, but keep a pointer to the larger parent section. Retrieve children, return parents.

```
# conceptually
child_chunks = split(doc, size=300)        # small: precise embeddings
for c in child_chunks:
    c.parent_id = enclosing_section_id     # link to the bigger unit
# at query time: search children -> collect unique parents -> send parents to the LLM
```

| Pros | Cons |
| --- | --- |
| Precision of small chunks with the completeness of full sections; deduplicates naturally when several children share a parent | Parents can be long, raising token cost; needs a document store alongside the vector index |

**Use when:** sections are meaningfully self-contained and you can afford the tokens. A very strong default for technical documentation. **Avoid when:** context budget is tight or parents are enormous.

### 7 · Hierarchical / multi-level chunking

Index at several granularities at once — document summary, section, paragraph — and let retrieval work top-down or blend levels.

| Pros | Cons |
| --- | --- |
| Handles both broad questions ("what does this policy cover?") and narrow ones ("what is the retention period?") | Complex to build and maintain; multiple indexes; harder to reason about ranking across levels |

**Use when:** queries genuinely span granularities and you have engineering capacity. **Avoid when:** starting out — this is an optimisation, not a foundation.

### 8 · Contextual chunk enrichment

Before embedding, prepend a short generated description situating the chunk within its document — for example, a one-line summary of what the parent section is about and where this chunk sits.

This directly repairs the worst small-chunk failure: a fragment reading *"This must be completed within 30 days."* is nearly unretrievable, because nothing in it says **what** must be completed. Prefixing *"From Section 4.2, Deviation Handling, on CAPA closure timelines:"* makes the vector carry the missing subject. Retrieval quality improves substantially, and the technique composes with every other strategy.

| Pros | Cons |
| --- | --- |
| Large accuracy gains on fragmentary text; fixes orphaned pronouns and references | One LLM call per chunk at ingest — real cost and time; must be regenerated when documents change |

**Use when:** accuracy matters more than ingest cost, and documents are fairly stable. **Avoid when:** the corpus is vast or churns constantly. A cheaper approximation: prepend the heading path mechanically instead of generating text.

### 9 · Agentic / LLM-driven chunking

Ask an LLM to read the document and decide the split points itself.

| Pros | Cons |
| --- | --- |
| Can respect genuinely subtle boundaries humans would choose | Slow and expensive; non-deterministic; hard to audit; rarely worth it versus structure-aware plus enrichment |

**Use when:** a small, high-value corpus with unusual structure that defeats other methods. **Avoid when:** anything is at scale. Interesting, seldom necessary.

### Special cases worth planning for

| Content | Approach |
| --- | --- |
| **Tables** | Never split a table across chunks. Keep it whole; attach its caption and column headers; consider a generated natural-language summary of the table as an additional retrievable unit. |
| **Code** | Split on function or class boundaries using a syntax parser, not line counts. Keep imports and signatures with the body. |
| **Conversations** | Split on turn or topic boundaries; keep speaker labels; never split a single turn. |
| **Lists & procedures** | Keep numbered steps together — a procedure severed at step 4 is dangerous, not merely unhelpful. |
| **Legal / regulatory** | Chunk by clause, and keep the full clause path as metadata for citation. |

### The comparison, in one place

| Strategy | Precision | Context | Ingest cost | Best fit |
| --- | --- | --- | --- | --- |
| Fixed-size | Low | Low | Trivial | Baseline only |
| Recursive | Medium | Medium | Trivial | **Default starting point** |
| Structure-based | Medium-high | High | Low | Structured docs, SOPs, code |
| Semantic | High | Medium | High | Unstructured prose |
| Sentence-window | **Very high** | Medium | Medium | Fact and definition lookup |
| Parent-document | High | **High** | Low | Technical documentation |
| Hierarchical | High | High | High | Mixed query granularity |
| Contextual enrichment | **Very high** | Medium | **Very high** | Accuracy-critical, stable corpora |
| Agentic | High | High | Extreme | Small specialist corpora |

**A practical recommendation.** Begin with **structure-aware splitting with a size cap**, add **parent-document retrieval** so the LLM receives complete sections, and layer **contextual enrichment** on the portions of your corpus where accuracy matters most. That combination covers the large majority of real systems, and each piece can be added independently and measured.


## Choosing size and overlap

Having picked a strategy, two numbers remain. Both are frequently set by copying a tutorial and never revisited, which is a mistake — they should follow from your data and your model.

### Chunk size

Four constraints bound the decision:

| Constraint | Implication |
| --- | --- |
| **Embedding model limit** | A hard ceiling. Exceed it and the tail is silently truncated (Section 3). |
| **Natural unit size** | Chunks should hold roughly one complete idea. Measure your documents — how long is a typical clause, procedure, or paragraph? |
| **Query specificity** | Narrow factual questions favour smaller chunks; synthesis questions favour larger. |
| **Context budget** | chunk size × top-k must fit comfortably in the prompt alongside instructions and history. |

| Content type | Reasonable starting size |
| --- | --- |
| FAQs, definitions, short policies | 200–400 tokens |
| General documentation, articles | 500–1000 tokens |
| Technical and legal prose | 800–1500 tokens (respect clause boundaries) |
| Narrative, research papers | 1000–2000 tokens |

Treat these as starting points to **measure against**, never as answers. The only defensible way to choose is to build an evaluation set (Section 12) and try three sizes. Teams routinely discover their instinct was off by a factor of two.

### Overlap

Overlap repeats the tail of one chunk at the head of the next, so an idea straddling a boundary survives in at least one chunk intact.

| Overlap | Effect |
| --- | --- |
| 0% | Cheapest, smallest index — but any idea spanning a boundary is broken in both chunks |
| **10–20%** | The usual sweet spot. Cheap insurance against boundary loss. |
| > 30% | Heavy duplication: index bloat, near-duplicate results crowding out diversity, higher cost |

**Overlap is a patch for imperfect boundaries.** If you are splitting on genuine semantic units — whole clauses, whole functions, whole sections — you need little or none. If you are splitting mechanically by size, overlap is doing real work. The better your boundaries, the less overlap you need, which is another argument for structure-aware splitting.

### A concrete tuning procedure

1. Assemble 30–50 real questions with known correct source passages.
2. Build the index at three sizes (say 400 / 800 / 1500) with 15% overlap.
3. Measure **recall@k** — how often the correct passage appears in the top k results — for each.
4. Take the best size, then vary overlap (0%, 15%, 30%).
5. Only then evaluate end-to-end answer quality, since retrieval sets the ceiling.

Do this once, early, and record the numbers. It takes a day and it settles arguments that otherwise recur for months. The single most common cause of a disappointing RAG system is that nobody ever measured whether the right chunk was being retrieved at all.


## Metadata and enrichment

A chunk is not just text. What you store alongside it determines whether you can filter, cite, deduplicate, and debug.

### What to attach to every chunk

| Field | Purpose |
| --- | --- |
| `source_id`, `title` | Citation and traceability — essential for any regulated or auditable use |
| `heading_path` | e.g. "SOP-114 › 4. Deviations › 4.2 CAPA" — gives the LLM orientation and makes citations meaningful |
| `page` / `position` | Lets a user jump to the original location |
| `version`, `effective_date` | Critical where documents supersede one another; lets you filter to what is current |
| `doc_type`, `department` | Pre-filtering to narrow the search space |
| `parent_id` | Enables parent-document retrieval |
| `content_hash` | Detects unchanged content so re-indexing can skip it |

### Metadata filtering: the cheapest quality win available

Semantic search over an entire corpus asks the embedding to do all the work. But many queries carry hard constraints — *this* product, *this* year, *currently effective* versions only. Applying those as a **filter before or during vector search** shrinks the candidate pool dramatically, and precision rises accordingly. A superseded 2019 policy simply cannot be returned if the filter excludes it, no matter how similar its text looks.

```
results = index.query(
    vector=embed(question),
    top_k=10,
    filter={"status": "effective", "doc_type": "SOP",
            "effective_date": {"$lte": today}},   # hard constraints first
)
```

In compliance settings this is not an optimisation but a correctness requirement. Retrieving a withdrawn procedure and answering from it confidently is worse than returning nothing. Version and status metadata should be mandatory fields, and the filter should default to safe.

### Handling updates

Documents change. A re-index strategy is part of the design, not an afterthought:

- Hash each chunk's content; re-embed only chunks whose hash changed
- Delete vectors for removed content — orphaned chunks answer questions from documents that no longer exist
- Keep `version` so old answers remain explicable and audits can reconstruct what the system knew
- Re-run your evaluation set after any large re-index to catch silent regressions


## Vector search

You have millions of chunk vectors and one query vector. Comparing against every stored vector is exact but linear — too slow past a certain scale. Vector databases trade a little accuracy for enormous speed.

### Approximate nearest neighbour

Exhaustive search examines every vector. ANN algorithms instead build an index that lets you skip almost all of them, accepting that you might occasionally miss a true nearest neighbour. In practice recall of 95–99% is achievable at a fraction of the cost — and since the LLM sees several results and a reranker follows, an occasional miss at this stage is usually recoverable.

| Index | Idea | Character |
| --- | --- | --- |
| **HNSW** | A layered proximity graph; search descends from coarse to fine layers, hopping toward closer neighbours | Excellent speed and recall; higher memory. The common default. |
| **IVF** | Cluster vectors, then search only the nearest few clusters | Memory-efficient; recall depends on how many clusters you probe |
| **PQ** | Compress vectors into compact codes | Huge memory savings, some accuracy loss; often combined with IVF |
| **Flat** | Exhaustive, exact | Correct by construction; fine below ~100k vectors |

Below roughly 100,000 chunks, use flat/exact search and stop thinking about it — the complexity of ANN tuning is not worth it. Above that, HNSW with default parameters is a sound choice, and its `ef_search` parameter gives you a direct recall-versus-latency dial at query time.

### What vector search is bad at

| Weakness | Example |
| --- | --- |
| Exact identifiers | "SOP-114-B" — embeddings blur precise strings; a near-miss code looks similar |
| Rare proper nouns | Unusual names may be poorly represented in the embedding model's training |
| Negation | "documents *not* requiring approval" often retrieves documents requiring approval |
| Numeric and date constraints | "after March 2024" is a filter, not a similarity |

These weaknesses are structural, not fixable by a better embedding model. They are precisely why the next section exists — keyword search and metadata filters cover exactly what dense vectors cannot.


## Hybrid search and query transformation

### Dense plus sparse

**Sparse** retrieval (BM25, the classic keyword algorithm) scores documents on exact term overlap, weighted by term rarity. **Dense** retrieval matches meaning. Their failure modes are almost perfectly complementary.

| Query | BM25 | Dense |
| --- | --- | --- |
| "SOP-114-B revision history" | **Excellent** — exact code match | Weak — code gets blurred |
| "how do we handle things going wrong?" | Poor — no shared words with "deviation management" | **Excellent** — meaning matches |

#### Combining them: Reciprocal Rank Fusion

RRF(d) = ∑lists 1k + rank(d)

For each document d, look at its **rank** in each result list (1st, 2nd, 3rd…) and add up 1/(k + rank), with k a constant around 60. A document ranked highly in either list scores well; one ranked highly in both scores best. The elegance is that it uses only **ranks**, never raw scores — so you avoid the intractable problem of making a BM25 score and a cosine similarity numerically comparable.

Hybrid search is usually the single largest retrieval improvement available after fixing chunking, and it is cheap to add. If your corpus contains identifiers, product codes, or domain jargon — which most enterprise corpora do — treat it as a default rather than an enhancement.

### Fixing the query before you search

Users write short, ambiguous, context-dependent queries. Several transformations help:

| Technique | What it does | Use when |
| --- | --- | --- |
| **Query rewriting** | An LLM rewrites the query into a standalone, well-formed question | Always in chat — "what about the second one?" is unsearchable alone |
| **Multi-query** | Generate several paraphrases, search each, fuse the results | Recall matters more than latency |
| **HyDE** | Have the LLM write a *hypothetical answer*, embed that, and search with it | Short queries whose vocabulary differs from the documents' — an answer looks more like a passage than a question does |
| **Decomposition** | Break a multi-part question into sub-questions, retrieve for each | "Compare the 2023 and 2024 requirements" needs two retrievals |
| **Step-back** | Ask a more general question first to gather background | Narrow questions needing broader grounding |

**Every transformation costs latency and money**, usually an extra LLM call before retrieval even begins. Add them one at a time, measured. Query rewriting for conversational context is nearly always worth it; the others are situational.


## Reranking

Retrieval optimises for speed across millions of candidates, which forces a compromise: query and document are embedded **separately**, so the model never compares them directly. Reranking revisits that compromise for the shortlist.

### Bi-encoder versus cross-encoder

A bi-encoder must summarise a document into one vector **before knowing the question** — it has to be ready for any query, so it captures general meaning. A cross-encoder reads the query and document **jointly**, so attention can connect a phrase in the question directly to a phrase in the passage. It is far more accurate, and far too slow to run over a million documents. So: retrieve broadly with the fast method, rescore precisely with the slow one.

### The two-stage pattern

```
candidates = hybrid_search(query, top_k=50)          # fast, high recall
scores     = cross_encoder.predict([(query, c.text) for c in candidates])
final      = [c for _, c in sorted(zip(scores, candidates), reverse=True)][:5]
# send 5 precisely-ranked chunks to the LLM instead of 50 loosely-ranked ones
```

| Benefit | Detail |
| --- | --- |
| Accuracy | Typically the second-largest quality gain after chunking and hybrid search |
| Fewer tokens | Send 5 excellent chunks rather than 20 mediocre ones — cheaper *and* better, since irrelevant context distracts the model |
| Recall insurance | You can retrieve generously (top-50) knowing the reranker will sort it out |

Reranking changes the economics of retrieval. Without it you must be conservative — a large top-k floods the prompt with noise. With it, cast a wide net and let the cross-encoder filter. Retrieve 50, keep 5. Latency cost is typically tens of milliseconds for a hosted reranker.


## RAG architecture

Everything so far assembles into one system. Here it is end to end, with the decisions marked.

### Assembling the prompt

The final step deserves more care than it usually gets. Three things matter:

| Decision | Guidance |
| --- | --- |
| **Ordering** | Models attend most reliably to the beginning and end of context. Place the most relevant chunk first, or first and last — not buried in the middle. |
| **Labelling** | Give each chunk a visible identifier and source so the model can cite it: `[1] SOP-114 §4.2 — …` |
| **Grounding instruction** | Tell it explicitly to answer only from the provided context and to say so when the context is insufficient. |

```
SYSTEM:
Answer using ONLY the numbered context below. Cite the number for every claim,
like [2]. If the context does not contain the answer, say so plainly — do not
use outside knowledge and do not guess.

CONTEXT:
[1] SOP-114 § 4.2 Deviation Handling (effective 2024-03-01)
{chunk_1}

[2] SOP-114 § 4.3 CAPA Closure (effective 2024-03-01)
{chunk_2}

QUESTION: {question}
```

**"Say so when you cannot answer" is the highest-value sentence in a RAG prompt.** A system that answers "the provided documents do not cover this" is far more useful — and in regulated settings far safer — than one that confabulates plausibly. Without the instruction, models default to being helpful, which here means inventing.

### Beyond basic RAG

| Pattern | Idea | Worth it when |
| --- | --- | --- |
| **Agentic RAG** | The model decides whether and what to retrieve, possibly over several rounds | Complex, multi-hop questions |
| **Self-correction** | Grade retrieved chunks for relevance; re-query if they are poor | Recall is unreliable; accuracy is worth extra latency |
| **GraphRAG** | Build an entity/relationship graph; traverse it alongside vector search | Questions requiring connections across many documents |
| **Structured extraction** | Return typed JSON rather than prose | Downstream systems consume the output |

Resist reaching for these early. A carefully built basic pipeline — good extraction, structure-aware chunking, hybrid retrieval, reranking, a disciplined prompt — outperforms an elaborate agentic system built on poor chunks. Add sophistication only where measurement shows a specific failure the simpler system cannot fix.


## Evaluation

Without measurement you are guessing, and RAG systems fail quietly — plausible answers built on wrong sources look fine until someone checks.

### Evaluate the two stages separately

This is the discipline that makes debugging tractable. If the correct chunk was never retrieved, no prompt engineering will save the answer. **Measure retrieval first**, establish the ceiling, then measure generation against it. Teams that evaluate only end-to-end spend weeks tuning the wrong component.

#### Retrieval metrics

| Metric | Question it answers |
| --- | --- |
| **Recall@k** | Is the correct passage anywhere in the top k? **The most important single number** — it sets the ceiling for everything downstream. |
| **Precision@k** | What fraction of retrieved chunks are actually relevant? Low precision wastes tokens and distracts the model. |
| **MRR** | How high up is the first correct result? Rewards putting the right answer at rank 1. |
| **NDCG** | Rank-weighted relevance when results have graded usefulness rather than binary. |

#### Generation metrics

| Metric | Question it answers |
| --- | --- |
| **Faithfulness** | Is every claim supported by the retrieved context? Detects hallucination. |
| **Answer relevance** | Does it actually address the question asked? |
| **Context precision** | Was the useful context ranked highly? |
| **Citation accuracy** | Do the cited sources genuinely contain the claims attributed to them? |

**Faithfulness** is typically measured by an LLM judge: decompose the answer into individual claims, and for each ask whether the retrieved context entails it. The score is the fraction supported. It is imperfect — the judge can err — but it scales to thousands of examples and correlates well enough with human judgement to catch regressions.

### Building the evaluation set

1. Collect 50–200 **real** questions — from users, support tickets, domain experts. Invented questions are systematically easier than real ones.
2. For each, record the correct source passage(s). This is the labour, and it is unavoidable.
3. Write reference answers for the subset where correctness is unambiguous.
4. Include hard cases deliberately: questions with no answer in the corpus, near-duplicate documents, superseded versions, multi-hop questions.

The "no answer in the corpus" cases are the ones teams forget, and they are diagnostic. A system that fabricates an answer when the documents are silent will do the same in production, where nobody is checking. Aim for roughly 10% unanswerable questions and track refusal behaviour explicitly.

### What to do with the numbers

| Symptom | Likely cause | Where to look |
| --- | --- | --- |
| Low recall@k | Chunking or retrieval | Sections 4–9: chunk size, hybrid search, query rewriting |
| Good recall, poor precision | Ranking | Section 10: add or improve reranking |
| Good retrieval, unfaithful answers | Prompt or model | Section 11: grounding instruction, chunk labelling, ordering |
| Correct but unhelpful answers | Answer style | Prompt; consider light fine-tuning for format (Guide 4) |
| Fails only on recent documents | Index staleness | Section 7: re-indexing and version filters |


## Production, and a cheat sheet

### What breaks in production

| Problem | Mitigation |
| --- | --- |
| Stale index after document updates | Hash-based incremental re-indexing; delete removed content; alert on drift |
| Latency spikes from reranking or query expansion | Cache aggressively; make expansion conditional on query type; stream the answer |
| Cost growth | Cache embeddings and frequent queries; rerank so you can send fewer chunks; prefix-cache the system prompt |
| Confident answers from superseded documents | Version and status metadata, enforced as a default filter |
| Silent quality regression | Run the evaluation set in CI on every index or prompt change |
| Users cannot verify answers | Always cite; link to the source location; show the retrieved chunks on request |

### The build order

If you are starting a retrieval system today, do these in this sequence. Each step is measurable, and later steps depend on earlier ones being sound.

1. **Extraction quality.** Verify the text coming out of your documents is actually readable.
2. **Evaluation set.** 50 real questions with known sources. Before any tuning.
3. **Baseline.** Recursive chunking, dense retrieval, simple prompt. Measure recall@k.
4. **Structure-aware chunking** with metadata. Re-measure.
5. **Hybrid search.** Usually the largest single gain. Re-measure.
6. **Reranking.** Retrieve wide, keep few. Re-measure.
7. **Prompt discipline.** Grounding, citations, ordering.
8. **Then** consider parent-document retrieval, contextual enrichment, query transforms — guided by where your metrics say you are losing.

### Quick reference

| Term | Meaning |
| --- | --- |
| **BPE** | Subword tokenization by iterative merging of frequent pairs |
| **Bi-encoder** | Embeds query and document separately; fast, used for retrieval |
| **Cross-encoder** | Reads query and document together; accurate, used for reranking |
| **BM25** | Classic keyword relevance scoring; the sparse half of hybrid search |
| **RRF** | Fuses ranked lists using ranks rather than incomparable scores |
| **HNSW** | Graph-based approximate nearest-neighbour index |
| **HyDE** | Embed a hypothetical answer instead of the question |
| **Recall@k** | Was the right passage in the top k — the ceiling on answer quality |
| **Faithfulness** | Fraction of answer claims supported by retrieved context |

### Three things to carry forward

**One.** Chunking is the highest-leverage decision, and the best strategies avoid the small-versus-large tradeoff entirely by embedding something precise while returning something complete. **Two.** Retrieval sets the ceiling — measure it separately, first, always. **Three.** Hybrid search plus reranking is the cheapest large improvement available to most systems, and neither requires touching the model.

### The series, complete

| Guide | Covers |
| --- | --- |
| 1 · Machine Learning ✓ | Models, loss, gradient descent, the algorithm zoo, evaluation |
| 2 · Deep Learning ✓ | Neurons, backprop, optimizers, CNNs, RNNs, embeddings |
| 3 · Transformers ✓ | Attention, multi-head, positional encoding, the block, encoder/decoder |
| 4 · Advanced Transformers ✓ | BERT/GPT, scaling, alignment, LoRA, quantization, MoE, inference |
| 5 · NLP in Depth ✓ (this one) | Tokenization, embeddings, chunking, retrieval, reranking, RAG, evaluation |

From a straight line fitted through data points to a production retrieval system that cites its sources. Every layer built on the one before it — the gradient descent in Guide 1 is still the engine training the reranker in Guide 5.
