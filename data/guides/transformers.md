## The problem with sequences

At the end of Guide 2 we had LSTMs: networks that read a sentence one word at a time, carrying a memory forward. They worked — they powered translation and speech recognition for years — but they had two structural flaws that no amount of tuning could fix.

### Flaw one: the information bottleneck

An RNN compresses everything it has read into a single fixed-size hidden state. Reading a forty-word sentence, the model must squeeze all forty words of meaning into one vector before producing an answer.

Imagine translating a paragraph, but you are only allowed to read it once, may not take notes, and must hold every detail in your head before you begin writing. Details from the beginning inevitably blur. That is the RNN bottleneck.

Worse, the influence of early words decays as the state is repeatedly overwritten. Gates in an LSTM slow this decay but do not stop it.

### Flaw two: sequential computation

To compute the hidden state at step t, you need step t−1. That dependency is unbreakable, so a thousand-token sequence takes a thousand sequential operations. GPUs are built to do thousands of things **at once**; recurrence forces them to wait in line.

### The resolution

In 2017 a paper titled *Attention Is All You Need* made a radical proposal: **remove recurrence entirely**. Do not pass memory along a chain. Instead, let every position look directly at every other position, all at once, and decide for itself what is relevant. Long-range dependency becomes a single hop rather than forty. The whole sequence processes in parallel. That mechanism is **attention**, and the architecture built from it is the **Transformer**.

Everything that followed — BERT, GPT, the model you are reading this from — is a variation on that one architecture. The rest of this guide builds it from nothing.


## Attention, intuitively

Before any mathematics, understand what attention is *for*. Consider this sentence:

"The animal didn't cross the street because **it** was too tired."

What does **it** refer to — the animal or the street? You know instantly: the animal, because streets do not get tired. To represent the word "it" properly, a model must pull in meaning from "animal" — a word five positions back.

Attention is a mechanism for building each word's representation as a **weighted blend of all the other words**, where the model learns the weights. When processing "it", the model might place 0.6 of its attention on "animal", 0.1 on "street", and small amounts elsewhere. The resulting vector for "it" is then mostly animal-flavoured. Each word gets to ask the whole sentence: *who here is relevant to me?*

### Three properties worth noticing

Darker means more attention. Read a row as: "when building this word, how much do I take from each other word?"

| Property | Why it matters |
| --- | --- |
| **Content-based** | Relevance is decided by *meaning*, not by distance. A word ten positions away can matter more than its neighbour. |
| **Learned** | Nobody writes rules about pronouns. The weights emerge from training on text. |
| **Parallel** | Every word computes its blend simultaneously — it is one big matrix multiplication, exactly what GPUs want. |

The term **self-attention** means the sequence attends to *itself*: queries, keys and values all come from the same set of words. (Cross-attention, where one sequence attends to another, appears in Section 8.)

The word "attention" is apt but slightly grand. Mechanically it is a **soft lookup**: a differentiable way of retrieving a weighted mixture of information, where the weights depend on how well things match. The next section makes that lookup precise.


## Query, Key, Value

Attention is built on three vectors derived from every token. Their names come from database retrieval, and that analogy is the clearest way in.

You search a library catalogue. You type a **query**: "books about deep learning". Every book on the shelf has a **key** — its title and subject tags — which the system matches against your query. The books whose keys match best are retrieved, and what you actually receive is the **value**: the book's contents. Query = what I am looking for. Key = what I advertise about myself. Value = what I actually offer.

### The same three roles, per token

Each token's embedding is projected through three learned weight matrices to produce three different vectors:

q = WQx     k = WKx     v = WVxthree views of the same token

x is the token's input vector (its embedding, plus position — Section 6). WQ, WK, WV are three separate matrices of **learned parameters**, shared across all positions. Multiplying by each one produces a different projection of the same token: q represents "what I am looking for", k represents "what I can offer", v represents "the content I will contribute if selected". These matrices are the only things attention actually learns.

### Why three, and not one?

You might ask why we cannot just compare token vectors directly. The separation gives the model freedom. What makes a word a good **match** for a query is not the same as what makes it **useful content**. The word "it" seeking an antecedent should match on grammatical properties (a singular noun, nearby, subject-like), but what it wants to *absorb* is the semantic content of "animal". Keys handle matching, values handle content, and keeping them separate lets the model optimise each independently.

### The procedure in words

1. Every token emits a query, a key and a value.
2. For one token, compare **its query** against **every token's key** — this yields a relevance score per token.
3. Convert those scores into weights that sum to 1 (softmax).
4. Take the weighted sum of **all the values** using those weights. That is the token's new representation.

Repeat for every token — simultaneously, as matrices. The next section writes exactly that.


## Scaled dot-product attention

Here is the equation at the centre of modern AI. It looks compact because it is — and every piece corresponds to a step you just read in words.

Attention(Q, K, V) = softmax( QKT√dk ) Vthe whole mechanism

### Taking it apart, one operation at a time

#### Step 1 · QKT — score every pair

The n x n output is why attention costs n squared — every token is compared with every other.

Q is a matrix holding every token's query as a row; K holds every token's key. The superscript T is **transpose** — flipping rows and columns so the multiplication lines up. The product QKT computes the **dot product of every query with every key**, producing an n×n matrix of scores for a sequence of n tokens. Entry (i, j) answers: how relevant is token j to token i?

Why a dot product? From Guide 1: the dot product of two vectors is large when they point in a similar direction. It is a natural similarity score, and it is a single fast matrix multiply.

#### Step 2 · ÷ √dk — the scaling

Large dot products push softmax into a corner where it stops producing useful gradients. Dividing by the square root of d keeps it in range.

dk is the dimension of the key vectors (commonly 64). Here is the problem being fixed: a dot product sums dk products, so with larger dimensions the scores grow larger in magnitude. Feed very large numbers into softmax and it saturates — one weight becomes ≈1, the rest ≈0, and the gradients through it become vanishingly small. Dividing by √dk keeps the variance of the scores around 1 regardless of dimension, so softmax stays in a responsive range. This single square root is the "scaled" in the name.

#### Step 3 · softmax — turn scores into weights

Applied to each row, softmax (from Guide 2) exponentiates the scores and normalises them so each row sums to 1. Each token now holds a probability distribution over all tokens: *how much of my new representation should come from each position?*

#### Step 4 · × V — blend the values

Multiply the weight matrix by V. Each output row is the weighted average of all value vectors, using that token's attention weights. A token attending 0.6 to "animal" absorbs 60% of the animal value vector.

### A worked example, small enough to follow

Three tokens, key dimension 4. Focus on the query from token 1.

```
q₁ · k₁ = 12.0      # token 1 vs itself
q₁ · k₂ = 28.0      # token 1 vs token 2  -> strong match
q₁ · k₃ =  4.0      # token 1 vs token 3

scale by √dₖ = √4 = 2:
    [6.0, 14.0, 2.0]

softmax → weights that sum to 1:
    [0.0003, 0.9994, 0.0003]      # almost all attention on token 2

output₁ = 0.0003·v₁ + 0.9994·v₂ + 0.0003·v₃  ≈  v₂
```

Token 1's new representation is essentially token 2's content. In a real model the distributions are usually softer, spreading attention across several relevant tokens.

### In code

```
import torch, torch.nn.functional as F

def attention(Q, K, V, mask=None):
    d_k = Q.size(-1)
    scores = Q @ K.transpose(-2, -1) / d_k ** 0.5    # (n, n) pairwise scores
    if mask is not None:
        scores = scores.masked_fill(mask == 0, float('-inf'))   # see Section 8
    weights = F.softmax(scores, dim=-1)              # rows sum to 1
    return weights @ V, weights                      # blended values, and the weights
```

Notice what is **not** in this equation: no recurrence, no loop over time, no notion of order at all. Every pairwise interaction is computed in one matrix multiplication. That is the source of the Transformer's speed — and, as Section 6 shows, the source of a problem we must fix.


## Multi-head attention

One attention operation produces one set of weights — one opinion about what relates to what. But words relate along many dimensions at once.

In "The tired animal didn't cross the street", the word "animal" participates in several relationships simultaneously: it is the **subject** of "cross" (a syntactic link), it is described by "tired" (a modifier link), and it contrasts with "street" (a semantic link). A single attention distribution must average all of these into one blurred set of weights. **Multi-head attention runs several attention operations in parallel**, each free to specialise in a different kind of relationship.

### How it works

Rather than one attention over the full dmodel dimensions, split into h heads, each working in a smaller subspace:

MultiHead(Q,K,V) = Concat(head1, …, headh) WO     where headi = Attention(QWiQ, KWiK, VWiV)

Each head i has its **own** projection matrices WiQ, WiK, WiV, so each sees a different learned view of the tokens and computes its own attention pattern. "Concat" stitches the heads' outputs back together side by side, and WO is a final output projection that mixes the heads' findings into one vector.

Crucially, the dimensions divide: with dmodel = 512 and h = 8 heads, each head works in 512/8 = 64 dimensions. Concatenating 8 × 64 returns to 512. **Multi-head attention therefore costs roughly the same as single-head attention** — you are partitioning the same budget, not multiplying it.

Heads run in parallel on smaller subspaces, then their findings are concatenated and mixed.

The head labels above are illustrative. Nobody assigns roles — heads specialise on their own during training. Interpretability research has found heads that reliably track syntactic dependencies, others that link pronouns to antecedents, and many that resist tidy description. Typical configurations use 8–16 heads for base models and up to 96 in very large ones.


## Positional encoding

Attention has a hidden defect. Look again at the formula: it is a weighted sum over all tokens. Sums do not care about order. Shuffle the input words and attention produces exactly the same outputs, merely rearranged.

To attention as defined so far, **"dog bites man" and "man bites dog" are identical inputs.** The mechanism is permutation-equivariant. Recurrence gave order for free by processing sequentially; discarding recurrence means we must put order back deliberately.

### The fix: add position to the embedding

Before the first block, add a **positional encoding** vector to each token's embedding. The token vector then carries both *what* the word is and *where* it sits.

input = TokenEmbedding(w) + PositionalEncoding(pos)

#### The sinusoidal scheme

Like the hands of a clock at different speeds — read together, every position gets a unique signature.

The original Transformer generated these vectors with sine and cosine waves of varying frequency:

PE(pos, 2i) = sin(pos100002i/d)    
PE(pos, 2i+1) = cos(pos100002i/d)

pos is the token's index in the sequence; i indexes the dimension within the vector; d is the model dimension. Even dimensions get a sine, odd ones a cosine. The 100002i/d term makes the **wavelength grow** across dimensions: early dimensions oscillate rapidly (distinguishing neighbouring positions), later ones oscillate slowly (distinguishing distant regions). Each position therefore receives a unique multi-scale signature.

A clock face. The second hand moves fast and separates nearby moments; the hour hand moves slowly and separates broad periods. Read together, the hands pin down a unique time. Positional encoding stacks many such "hands" at different speeds so that every position gets a distinct pattern, and — because sine and cosine have smooth shift properties — the model can also learn relative offsets like "three tokens back".

#### Learned and rotary alternatives

RoPE rotates queries and keys by a position-dependent angle, so relative position falls out of the dot product for free.

| Scheme | How | Notes |
| --- | --- | --- |
| **Sinusoidal** | Fixed formula, no parameters | Original design; extrapolates to unseen lengths in principle |
| **Learned absolute** | A trainable vector per position | Used by BERT and GPT-2; cannot exceed the trained maximum length |
| **RoPE** (rotary) | Rotates Q and K by a position-dependent angle | Encodes *relative* position naturally; the modern standard in LLaMA and most current LLMs |
| **ALiBi** | Adds a distance-based penalty to attention scores | Simple, extrapolates well to longer contexts |

Positional encoding is the small, easily-overlooked component that makes a Transformer able to read. Remove it and the model becomes a sophisticated bag-of-words. Much of the recent progress in long-context models (128k tokens and beyond) comes from better position schemes, not from changing attention itself.


## Anatomy of a block

Attention is one component. A Transformer **block** wraps it with three more, and this exact arrangement repeats dozens of times to form a full model.

One block, read bottom to top. Two sub-layers, each wrapped in a residual connection and preceded by layer norm.

### The four components

#### 1 · Multi-head attention — mixing across tokens

This is the only place where information moves **between positions**. Everything else operates on each token independently.

#### 2 · The feed-forward network — thinking per token

Two thirds of a Transformer\u2019s parameters live in these wide inner layers.

FFN(x) = W2 · GELU(W1x + b1) + b2

A two-layer MLP applied to **each position separately and identically**. Its inner dimension is conventionally 4× the model dimension — expand 512 → 2048, apply a non-linearity, project back to 512. Attention gathers relevant information; the FFN is where the model then *processes* what it gathered. It also holds most of the parameters: roughly two-thirds of a Transformer's weights live in these layers, which is why they are believed to store much of the model's factual knowledge.

A useful division of labour: **attention decides what to look at, the feed-forward network decides what to make of it.** Alternating these two operations — communicate, then compute, then communicate again — is the essential rhythm of the architecture.

#### 3 · Residual connections

Each sub-layer's output is added to its input: x + Sublayer(x). The same trick that let CNNs go deep in Guide 2. Gradients get an unobstructed path backward through dozens of blocks, and each layer needs only learn a *refinement* rather than a whole transformation.

#### 4 · Layer normalization

Normalises each token's vector across its features to keep activations stable. Placing it **before** each sub-layer ("pre-norm", as drawn) rather than after makes deep Transformers substantially easier to train, and is standard in modern implementations.

### The block in code

```
class Block(nn.Module):
    def __init__(self, d_model, n_heads, d_ff, dropout=0.1):
        super().__init__()
        self.norm1 = nn.LayerNorm(d_model)
        self.attn  = nn.MultiheadAttention(d_model, n_heads, dropout=dropout, batch_first=True)
        self.norm2 = nn.LayerNorm(d_model)
        self.ff    = nn.Sequential(
            nn.Linear(d_model, d_ff), nn.GELU(),      # expand, usually 4x
            nn.Linear(d_ff, d_model), nn.Dropout(dropout),
        )

    def forward(self, x, mask=None):
        h = self.norm1(x)
        x = x + self.attn(h, h, h, attn_mask=mask)[0]   # residual around attention
        x = x + self.ff(self.norm2(x))                   # residual around feed-forward
        return x
```

Note `self.attn(h, h, h, ...)` — the same tensor supplies queries, keys and values. That is precisely what makes it **self**-attention.


## Encoder, decoder, and masks

The original Transformer was built for translation, so it had two stacks: an **encoder** to read the source sentence and a **decoder** to write the target. Most models today use only one of the two, and understanding why explains the entire modern landscape.

### The encoder — bidirectional understanding

A stack of the blocks from Section 7. Every token attends to **every other token, in both directions**. When encoding "bank" in "I sat on the river bank", the model can see "river" to its left and use it — full context, no restrictions.

### The decoder — one token at a time

Generation is different. Producing text left to right, at the moment of predicting word five the model must not see words six onward — they do not exist yet. Allowing it to peek would mean training on answers it will not have at inference.

#### Causal masking

The fix is elegant. Before the softmax, set the score for every "future" position to −∞. Exponentiating −∞ gives 0, so those positions receive **exactly zero attention weight**. The model physically cannot see ahead — yet the whole sequence still processes in parallel during training, because every position's mask is applied simultaneously.

#### Cross-attention

Same attention machinery, but the queries and the keys come from different sequences.

The decoder contains a third sub-layer. Its **queries come from the decoder** (what am I trying to write?) while its **keys and values come from the encoder** (what does the source say?). This is how a translation model consults the original sentence while generating — the same attention machinery, pointed at a different sequence.

### Three families, one architecture

The same block, stacked differently. Only the masking and the wiring change.

| Family | Uses | Sees | Good at | Examples |
| --- | --- | --- | --- | --- |
| **Encoder-only** | Encoder stack | Full bidirectional context | Understanding: classification, retrieval, embeddings | BERT, sentence encoders |
| **Decoder-only** | Decoder stack, causal mask | Only the past | Generation: chat, completion, reasoning | GPT, LLaMA, Claude |
| **Encoder–decoder** | Both, joined by cross-attention | Full source, causal target | Sequence-to-sequence: translation, summarisation | T5, original Transformer |

Nearly every large language model today is **decoder-only**. The reason is scale and simplicity: predicting the next token is a training objective that works on any raw text, needs no labels, and turns out to teach translation, summarisation and reasoning as by-products. Guide 4 examines this in depth.


## The full forward pass

Every piece is now on the table. Here is the complete journey from raw text to a predicted next word.

### Step by step, with shapes

| Stage | What happens | Shape |
| --- | --- | --- |
| 1 · Tokenize | Text split into subword units, mapped to integer ids | (batch, seq) |
| 2 · Embed | Each id looks up a learned vector | (batch, seq, d) |
| 3 · Add position | Positional encoding added elementwise | (batch, seq, d) |
| 4 · N blocks | Attention then feed-forward, repeated; shape never changes | (batch, seq, d) |
| 5 · Final norm | Layer norm on the last hidden states | (batch, seq, d) |
| 6 · Output projection | Project to vocabulary size — one score per possible token | (batch, seq, vocab) |
| 7 · Softmax | Scores become probabilities; sample or take the argmax | (batch, seq, vocab) |

Notice that the shape is **constant through every block**. This is what makes Transformers so easy to scale — want a bigger model? Stack more identical blocks. GPT-3 is essentially the same block repeated 96 times with wider dimensions.

### A minimal complete model

```
class MiniTransformer(nn.Module):
    def __init__(self, vocab, d=512, n_heads=8, n_layers=6, max_len=1024):
        super().__init__()
        self.tok = nn.Embedding(vocab, d)
        self.pos = nn.Embedding(max_len, d)          # learned positional encoding
        self.blocks = nn.ModuleList([Block(d, n_heads, 4*d) for _ in range(n_layers)])
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab, bias=False)  # project to vocabulary

    def forward(self, ids):
        B, T = ids.shape
        pos = torch.arange(T, device=ids.device)
        x = self.tok(ids) + self.pos(pos)             # token meaning + position
        mask = torch.triu(torch.ones(T, T, device=ids.device), diagonal=1).bool()  # causal
        for block in self.blocks:
            x = block(x, mask)                        # shape stays (B, T, d)
        return self.head(self.norm(x))                # (B, T, vocab) logits
```

That is a working decoder-only language model in roughly twenty lines, given the `Block` from Section 7. Production models differ mainly in scale, position scheme, and engineering optimisations — not in structure.

### Generating text

Autoregressive generation. The KV cache is what stops this from re-doing all the earlier work every step.

Inference is a loop: run the model, take the logits at the **last** position, choose a token, append it, repeat. How you choose matters:

| Strategy | Behaviour |
| --- | --- |
| **Greedy** | Always take the highest-probability token. Deterministic, often repetitive. |
| **Temperature** | Divide logits by T before softmax. T < 1 sharpens (safer), T > 1 flattens (more creative). |
| **Top-k** | Sample only from the k most likely tokens. |
| **Top-p (nucleus)** | Sample from the smallest set whose probabilities exceed p. Adapts to how confident the model is — the common default. |

**The KV cache.** Generating token 500 would naively recompute attention for all 499 previous tokens. But their keys and values never change — so we cache them and compute only the new token's query against the stored keys. This single optimisation is what makes interactive generation fast, and it is why memory usage grows with context length.


## Training a Transformer

The architecture is only half the story. What makes these models remarkable is the training objective — and how astonishingly simple it is.

### Next-token prediction

Give the model a sequence and ask it to predict the following token at **every position simultaneously**. The loss is ordinary cross-entropy from Guide 2.

L = − 1T ∑t=1T log P( xt+1 | x1..t )predict the next token, everywhere at once

P(xt+1 | x1..t) is the probability the model assigned to the token that actually came next, given everything before it. Take the log, average across all T positions, negate. Assign high probability to the correct next token and the loss is small. Because the causal mask prevents peeking, one forward pass over a 1,000-token sequence yields **1,000 training signals** — an extraordinarily efficient use of computation.

The profound part is that this trivial objective produces general capability. To predict the next token well across the internet, a model must implicitly learn grammar, facts, arithmetic, translation, code syntax, and rudimentary reasoning — because all of those are required to guess what comes next in text that contains them. Nobody labelled anything. **The supervision was hiding inside raw text all along**, which is why this is called self-supervised learning.

### The training recipe

| Element | Typical choice | Why |
| --- | --- | --- |
| Optimizer | AdamW | Adaptive steps plus correct weight decay (Guide 2) |
| Schedule | Linear warmup, then cosine decay | Warmup is essential — early large steps destabilise attention |
| Batch size | Very large, often via gradient accumulation | Large batches stabilise the noisy gradients of language data |
| Precision | bf16 / fp16 mixed precision | Roughly halves memory and doubles throughput |
| Gradient clipping | Norm clipped to ~1.0 | Guards against rare exploding batches |
| Dropout | 0.1, or 0 for very large models | Huge models trained on huge data barely overfit |

**Warmup is not optional.** At initialization the attention weights are effectively random, so early gradients are large and erratic. Stepping aggressively then can wreck the model in the first few hundred iterations. Ramp the learning rate from near zero over the first ~1–4% of training.

### Scale

Parameter counts follow directly from the architecture: nlayers, dmodel, and vocabulary size. Widening or deepening multiplies out quickly.

| Model class | Layers | dmodel | Parameters |
| --- | --- | --- | --- |
| Original Transformer (base) | 6 + 6 | 512 | ~65M |
| BERT-base | 12 | 768 | 110M |
| GPT-2 (large) | 36 | 1280 | 774M |
| GPT-3 | 96 | 12288 | 175B |

The structure is unchanged across that entire range. Only the numbers grow — which is precisely why the architecture mattered so much.


## Cost, limits, variants

### The quadratic problem

Doubling the context quadruples attention cost — the constraint that shaped a decade of optimisation work.

Attention compares every token with every other token. For a sequence of length n, that is n² comparisons.

time and memory ∝ n2 · d

Double the context and you quadruple the cost. Going from 1,000 to 100,000 tokens is a 100× length increase but a **10,000×** increase in attention cost. The attention score matrix alone holds n² numbers per head per layer — for long sequences this dwarfs the model weights themselves. This is *the* central engineering constraint of Transformers.

### How the field responded

| Approach | Idea | Trade-off |
| --- | --- | --- |
| **FlashAttention** | Never materialise the full n² matrix; compute it in tiles that fit in fast GPU memory | **Exact** attention, just far faster and lighter. Now standard everywhere. |
| **Sparse / sliding window** | Each token attends only to a local window plus a few global tokens | Linear cost; may miss some long-range links |
| **Grouped-query attention** | Multiple query heads share one set of key/value heads | Shrinks the KV cache substantially with minimal quality loss |
| **Linear attention / SSMs** | Reformulate to avoid pairwise comparison entirely (e.g. Mamba) | Linear scaling; an active research frontier |

FlashAttention deserves emphasis because it changed practice without changing mathematics. It produces **identical** results to standard attention — the gain comes purely from respecting the GPU memory hierarchy, avoiding slow round-trips to high-bandwidth memory. A reminder that in deep learning, hardware-aware implementation can matter as much as algorithmic novelty.

### Honest limitations

- **Fixed context window.** The model sees only what fits. Beyond that, information must be retrieved and inserted — which is exactly what RAG does, covered in Guide 5.
- **No inherent memory between calls.** Each request is independent; conversation history must be re-sent every time.
- **Compute is uniform per token.** A trivial token and a hard reasoning step receive identical computation — one reason chain-of-thought prompting helps, as it spends more tokens on hard problems.
- **Data-hungry.** Strong performance requires enormous corpora; Transformers underperform on small datasets where CNNs or classical models do fine.
- **Position handling is imperfect.** Models often degrade on content in the middle of very long contexts, even within the window.

### Beyond text

The architecture turned out to be modality-agnostic. Anything convertible into a sequence of vectors can be fed to it: **Vision Transformers** cut an image into patches and treat each as a token; audio models tokenize spectrogram slices; multimodal models place image and text tokens in one shared sequence so attention can link a phrase to a region of a picture.

This generality is why the Transformer displaced specialised architectures. A CNN encodes an assumption about spatial locality; an RNN encodes an assumption about sequential order. Attention encodes almost no assumption — it simply lets everything look at everything and **learns** the structure from data. Weaker priors need more data, but given enough, they win.


## Cheat sheet

### The one formula

Attention(Q,K,V) = softmax(QKT√dk)V

**Q** what I seek · **K** what I offer · **V** what I contribute · **QKᵀ** pairwise relevance · **÷√dk** keep softmax responsive · **softmax** weights summing to 1 · **×V** blend the content.

### Component reference

| Component | Purpose | Remove it and… |
| --- | --- | --- |
| Self-attention | Move information between positions | Tokens cannot see each other at all |
| Multi-head | Capture several relation types at once | Only one relationship pattern per layer |
| Positional encoding | Inject word order | Becomes a bag of words |
| Feed-forward | Per-token processing and knowledge | Loses most capacity and non-linear depth |
| Residual connections | Gradient highway through depth | Deep stacks stop training |
| Layer norm | Keep activations stable | Training becomes fragile |
| Causal mask | Prevent seeing the future | The model cheats and cannot generate |

### Terms you will meet constantly

| Term | Meaning |
| --- | --- |
| **dmodel** | Width of the token vectors flowing through the network |
| **Context window** | Maximum tokens the model can attend over at once |
| **Logits** | Raw output scores before softmax |
| **KV cache** | Stored keys/values from earlier tokens, reused during generation |
| **Temperature** | Sampling dial; lower is more deterministic |
| **Autoregressive** | Generating one token at a time, each conditioned on the last |

### If you remember three things

**One.** Attention is a learned, differentiable lookup: every token asks every other token how relevant it is, then blends their content accordingly. **Two.** The block alternates *communication* (attention) with *computation* (feed-forward), wrapped in residuals and normalization so depth is trainable. **Three.** The training objective is merely next-token prediction — and at sufficient scale, that alone produces language, knowledge and reasoning.

### The series

| Guide | Covers |
| --- | --- |
| 1 · Machine Learning ✓ | Models, loss, gradient descent, evaluation |
| 2 · Deep Learning ✓ | Neurons, backprop, optimizers, CNNs, RNNs, embeddings |
| 3 · Transformers ✓ (this one) | Attention, multi-head, positional encoding, the block, encoder/decoder |
| **4 · Advanced Transformers** | BERT and GPT lineages, scaling laws, pretraining and fine-tuning, LoRA/PEFT, RLHF, quantization, current architectures |
| 5 · NLP in depth | Tokenization, embeddings in practice, chunking strategies and their trade-offs, retrieval, RAG, evaluation |

You can now read the architecture diagram of any modern model and know what each box does. Guide 4 takes this same block and asks what happens when you scale it, pretrain it on the internet, and teach it to follow instructions.
