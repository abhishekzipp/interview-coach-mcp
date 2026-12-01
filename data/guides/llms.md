## Two branches: BERT and GPT

The 2017 Transformer had an encoder and a decoder. Within two years the field split them apart, and the two halves became two philosophies of what a language model is *for*.

### BERT — the encoder branch

BERT keeps only the encoder stack, so every token sees the full sentence in both directions. But that creates a training problem: with next-token prediction, a bidirectional model would simply read the answer. So BERT changed the objective.

#### Masked Language Modelling

Take a sentence, randomly hide about 15% of its tokens behind a `[MASK]` placeholder, and ask the model to reconstruct them using context from both sides. *"The [MASK] sat on the mat"* → predict "cat". It is a fill-in-the-blanks exercise, and it forces genuine bidirectional understanding: to guess the missing word you must weigh everything around it.

BERT was trained on this plus **next-sentence prediction** (does sentence B plausibly follow sentence A?), later found to add little and dropped by successors like RoBERTa.

**What BERT is good at:** classification, named-entity recognition, sentence similarity, retrieval embeddings. **What it cannot do:** generate fluent text — it was never trained to produce a continuation, only to fill gaps.

### GPT — the decoder branch

GPT keeps only the decoder stack with its causal mask, and trains on plain next-token prediction. Each token sees only the past, which is exactly the condition it will face when generating.

### Why the decoder branch won

| Reason | Explanation |
| --- | --- |
| **Objective efficiency** | MLM trains on only the ~15% masked tokens. Next-token prediction supervises **every** position — far more signal per pass. |
| **Generality** | Generation subsumes understanding. You can phrase classification as "answer with the label", but you cannot make BERT write an essay. |
| **Emergence at scale** | Scaling decoders produced in-context learning: the model performs new tasks from examples in the prompt, with no retraining. |
| **No task-specific heads** | One model, prompted differently, replaces a fleet of fine-tuned classifiers. |

BERT-style encoders are far from dead — they remain the efficient choice for **embeddings and retrieval**. If you are building a RAG system, your retriever is very likely an encoder model producing sentence vectors, while your generator is a decoder LLM. The two branches now work side by side, each doing what it does best.


## Scaling laws

The most consequential empirical finding in modern AI is disarmingly plain: **model performance improves predictably as you scale, and the relationship follows a smooth curve.**

### The three dials

| Dial | Symbol | Meaning |
| --- | --- | --- |
| Parameters | N | How many weights the model has |
| Data | D | How many training tokens it sees |
| Compute | C | Total FLOPs spent, roughly C ≈ 6ND |

Loss falls as a **power law** in each: L ∝ N−α. A power law on a log-log plot is a straight line — so if you train a few small models and plot their losses, you can **extrapolate** what a model ten times larger will achieve before spending the money. This is why labs commit hundreds of millions to a single training run with reasonable confidence in the outcome.

Train several small models, fit the line, extrapolate. Scaling becomes an engineering forecast rather than a gamble.

### The Chinchilla correction

Smaller and better-fed beat larger and under-trained — and the smaller model is cheaper to serve forever after.

Early large models were built on the assumption that parameters mattered most, producing enormous models trained on comparatively little data. A 2022 study found this was badly unbalanced.

**Compute-optimal training** requires scaling parameters and data **together** — roughly 20 training tokens per parameter. A 70B model trained on 1.4T tokens outperformed a 175B model trained on 300B tokens, while being cheaper to run. The lesson reshaped the field: most models had been starved of data, not of size.

Practice has since pushed further. Models like the LLaMA family are deliberately trained *past* the compute-optimal point — accepting higher training cost to get a smaller model with the same quality, because **inference cost is paid forever** while training is paid once.

### Emergence

The jump may be partly an artefact of strict metrics — exact-match scores 0 until every step is right.

Some capabilities do not improve gradually; they appear abruptly past a scale threshold. Multi-step arithmetic, following complex instructions, and chain-of-thought reasoning were near-zero in small models and suddenly workable in larger ones.

**A caveat worth carrying.** There is credible research arguing that "emergence" is partly an artefact of harsh metrics. Exact-match accuracy on a multi-step problem jumps from 0 to something the moment every step is right — but the underlying per-step probability was improving smoothly all along. The capability curve may be gentler than the benchmark curve suggests. Treat dramatic emergence claims with mild scepticism.


## Pretraining

Pretraining is where a model acquires its knowledge of language and the world. It is conceptually simple and operationally brutal.

### What actually happens

Next-token prediction over an enormous corpus — web pages, books, code, papers, filtered and deduplicated. The model sees no labels and no tasks, only text, and learns to continue it.

| Stage | Reality |
| --- | --- |
| Data collection | Trillions of tokens; web crawl plus curated sources |
| Filtering | Quality classifiers, deduplication, removal of toxic and personal data. **This stage matters enormously** — data quality rivals data quantity. |
| Tokenization | Subword vocabulary, typically 32k–128k tokens (Guide 5 covers this properly) |
| Training | Weeks to months on thousands of GPUs, with distributed parallelism |
| Cost | Millions of dollars for frontier-scale runs |

### How training is distributed

Three orthogonal ways to split the work — combined, they let a model far larger than one GPU be trained.

A frontier model does not fit on one GPU, so the work is split three ways — usually all at once:

| Parallelism | What is split |
| --- | --- |
| **Data** | Each GPU gets different examples with a full model copy; gradients are averaged across devices |
| **Tensor** | Individual matrices are sliced across GPUs, which cooperate on one layer |
| **Pipeline** | Different layers live on different GPUs; batches flow through like an assembly line |

### What you get, and what you don't

A pretrained "base" model is a superb **text continuer** and nothing more. Ask it "What is the capital of France?" and it may well reply with more questions — because in its training data, a question is frequently followed by other questions. It has vast knowledge but no notion that it should be *helpful*. Turning a continuer into an assistant is the job of the next two sections.

You will rarely pretrain. It is the domain of well-funded labs. What matters to a practitioner is understanding **what pretraining did and did not give you** — it explains why base models need alignment, why knowledge has a cutoff date, and why the model's behaviour reflects the statistics of its corpus.


## Instruction tuning (SFT)

**Supervised Fine-Tuning** is the first and cheapest step in turning a base model into an assistant. The idea is almost embarrassingly direct: show it thousands of examples of good behaviour.

### The method

Collect (instruction, ideal response) pairs — written by humans, or curated and filtered — and continue training with the same next-token objective, but only computing loss on the **response** tokens. The model learns the shape of a helpful answer.

```
# A single SFT example, in a chat template
<|user|>
Summarise this paragraph in one sentence: {text}
<|assistant|>
{ideal_summary}          <-- loss is computed only on these tokens
```

Masking the loss to the response is the key detail. We do not want the model to get better at *generating instructions* — we want it to get better at *responding* to them. So the prompt tokens are fed in as context but excluded from the loss.

### What it changes

| Before SFT (base model) | After SFT |
| --- | --- |
| Continues text in the style of the corpus | Recognises an instruction and answers it |
| May reply to a question with more questions | Produces a direct, structured response |
| No consistent persona or format | Consistent assistant voice and formatting |

SFT does not teach the model new facts so much as **unlock and direct what pretraining already installed**. This is why a few thousand high-quality examples can transform behaviour dramatically, while the same volume of data would be meaningless during pretraining. Quality beats quantity here by a wide margin — a small, carefully written dataset routinely outperforms a large scraped one.


## RLHF and DPO

SFT teaches the model to imitate good answers. But for many prompts there is no single correct response — there are better and worse ones, and "better" involves judgement about helpfulness, honesty, tone and safety. That is hard to write down, but easy to **compare**.

Ask a person to write the ideal response to a subtle question and they will struggle. Show them two candidate responses and ask which is better, and they will answer instantly and reliably. RLHF is built entirely on this asymmetry: **preferences are far cheaper and more consistent to collect than demonstrations**.

### RLHF, in three stages

#### Stage 1 · Preference data

Sample several responses to the same prompt and have humans rank them. The output is a dataset of (prompt, preferred, rejected) triples.

#### Stage 2 · The reward model

A learned stand-in for human taste, queryable millions of times at no marginal cost.

Train a separate model — usually the LLM with a scalar head — to predict which response a human would prefer. It learns to output a single number representing quality.

The reward model is trained so that the preferred response scores higher than the rejected one: loss = −log σ(r(preferred) − r(rejected)). Here r is the reward score and σ the sigmoid. Minimising this pushes the gap between the two scores to be large and positive. In effect we have **learned an approximation of human taste** that can be queried millions of times for free.

#### Stage 3 · Reinforcement learning

The KL penalty tethers the tuned model to the original: improve, but do not drift into gibberish that games the scorer.

Now optimise the language model to produce responses the reward model scores highly, typically with the **PPO** algorithm. One safeguard is essential:

objective = r(response) − β · KL( πnew ‖ πoriginal )

The first term rewards high-scoring answers. The second is a **KL penalty** — a measure of how far the new model's output distribution has drifted from the original SFT model — scaled by β. Without it the model discovers absurd text that games the reward model while being useless to humans (**reward hacking**). The penalty tethers it: improve, but do not become a different model.

### DPO — the simpler successor

DPO folds the reward model and the RL loop into a single classification-style objective on preference pairs.

RLHF is powerful but fiddly: three models in memory, an unstable RL loop, many hyperparameters. **Direct Preference Optimization** showed the reward model can be skipped entirely.

DPO's insight is that the RLHF objective can be rearranged so the optimal policy is expressible directly in terms of the preference data. That collapses the whole pipeline into a **single classification-style loss** on (preferred, rejected) pairs — no reward model, no RL, no sampling loop. Just fine-tune the model to raise the likelihood of preferred responses and lower that of rejected ones, relative to the reference model.

|  | RLHF (PPO) | DPO |
| --- | --- | --- |
| Models in play | Policy, reward, reference, critic | Policy and frozen reference |
| Stability | Sensitive; needs tuning | Much more stable |
| Compute | High | Comparable to ordinary SFT |
| Where used | Frontier labs with infrastructure | The common choice for open models |

Related variants have followed — **RLAIF** replaces human labels with AI-generated preferences to cut cost, and **Constitutional AI** has the model critique and revise its own outputs against a written set of principles. All share the same goal: encode judgement that is easier to demonstrate by comparison than to specify by rule.


## Fine-tuning versus the alternatives

You have a task and a model that is close but not right. There are four ways forward, and choosing badly wastes months. This decision matters more in practice than any architectural detail.

| Approach | What it does | Cost | Best for |
| --- | --- | --- | --- |
| **Prompting** | Instructions and examples in the context window | Nothing | Almost everything — always try first |
| **RAG** | Retrieve relevant documents, insert into the prompt | Low; a retrieval pipeline | Injecting **knowledge**: private docs, current facts |
| **PEFT / LoRA** | Train a small adapter on top of frozen weights | Moderate; one GPU | Teaching **behaviour**: format, style, domain skill |
| **Full fine-tuning** | Update every parameter | High; multi-GPU | Large domain shifts with substantial data |

### The distinction that decides it

**Fine-tuning teaches behaviour. Retrieval supplies knowledge.** If the model does not *know* your company's policies, fine-tuning is the wrong tool — facts crammed into weights are expensive to update, impossible to cite, and prone to being half-remembered. Put those in a retrieval system. If the model knows plenty but answers in the wrong *format*, *tone*, or misses your domain's reasoning patterns, that is behaviour, and fine-tuning is right.

A common failure sequence: a team fine-tunes a model on their documentation, finds it still hallucinates details and cannot cite sources, then fine-tunes again on more data with the same result. The problem was never the model's behaviour — it was that facts belong in a retrievable store, not smeared across billions of weights. Guide 5 builds that properly.

### Catastrophic forgetting

Full fine-tuning on a narrow dataset can erode general capability — the model gets better at your task and noticeably worse at everything else, because nothing is preserving the original behaviour.

Mitigations: use a low learning rate, mix in some general data, stop early — or sidestep it entirely with adapters, which is the subject of the next section.


## LoRA and PEFT

Full fine-tuning of a 7B model requires storing the weights, their gradients, and optimizer state — comfortably over 100 GB of GPU memory. **Parameter-Efficient Fine-Tuning** asks whether that is necessary. It is not.

### The insight behind LoRA

When you fine-tune, the *change* to each weight matrix (call it ΔW) turns out to be **low rank** — it contains far less independent information than its size suggests. Adapting a model to legal writing does not require an arbitrary 4096×4096 adjustment; it requires a much simpler, structured nudge. So rather than learning the full ΔW, learn a compact factorisation of it.

W′ = Wfrozen + ΔW    where    ΔW = BALoRA: learn only B and A

Suppose W is d×d with d = 4096, so 16.7 million parameters. LoRA freezes it and instead learns two thin matrices: A of shape r×d and B of shape d×r, where the **rank** r is small — typically 8 or 16. Their product BA has the full d×d shape but only 2·r·d ≈ 131,000 trainable parameters at r=16. That is **0.8% of the original**. A is initialised randomly and B to zeros, so training starts as an exact no-op.

### Why this is such a good deal

| Benefit | Detail |
| --- | --- |
| Memory | No optimizer state for frozen weights — fine-tune a 7B model on a single consumer GPU |
| Storage | An adapter is tens of megabytes rather than tens of gigabytes |
| Swappable | Keep one base model in memory and hot-swap adapters per customer or task |
| No forgetting | Base weights are untouched; remove the adapter and the original model returns exactly |
| Mergeable | At deployment, fold BA into W — **zero added inference latency** |

### QLoRA

Combine LoRA with a 4-bit quantized base model and the memory requirement collapses further — fine-tuning a 65B model on a single 48 GB GPU became feasible. The frozen weights sit in 4-bit; the small adapters train in higher precision.

```
from peft import LoraConfig, get_peft_model

config = LoraConfig(
    r=16,                    # rank: 8-16 typical; higher = more capacity, more params
    lora_alpha=32,           # scaling factor, commonly 2x the rank
    target_modules=["q_proj", "v_proj"],   # which matrices get adapters
    lora_dropout=0.05,
    task_type="CAUSAL_LM",
)
model = get_peft_model(base_model, config)
model.print_trainable_parameters()
# trainable params: 8,388,608 || all params: 6,746,804,224 || trainable%: 0.124
```

**Choosing the knobs.** `r` controls adapter capacity — start at 8 or 16 and raise only if the model underfits. `lora_alpha` scales the adapter's contribution by α/r; setting α = 2r is a common default. `target_modules` selects where adapters attach: the attention query and value projections are the classic choice, and adding the feed-forward layers gives more capacity at more cost.

### Other PEFT methods worth knowing

| Method | Idea |
| --- | --- |
| **Prefix / prompt tuning** | Learn a handful of virtual "soft prompt" vectors prepended to the input; the model itself is untouched |
| **Adapter layers** | Insert small bottleneck modules between existing layers |
| **DoRA** | Decomposes weight updates into magnitude and direction; often edges out LoRA at equal rank |

LoRA is the default for practical adaptation. Unless you have both a very large dataset and a genuine distribution shift, a LoRA adapter will get you most of the benefit of full fine-tuning for a small fraction of the cost — and it is trivially reversible when it does not work.


## Quantization

Models are trained in 16- or 32-bit floating point, but they do not need that precision to *run*. Quantization stores weights in fewer bits, trading a little accuracy for large savings in memory and speed.

A photograph stored with 16 million colours can usually be reduced to 256 colours and still look essentially the same. Most of that precision was never carrying visible information. Model weights behave similarly — the difference between 0.4713 and 0.47 rarely changes the output.

### The arithmetic that matters

Often the difference between "runs on a laptop" and "needs a server" — with only small quality loss down to 8-bit.

| Precision | Bytes / parameter | 7B model | 70B model |
| --- | --- | --- | --- |
| FP32 | 4 | 28 GB | 280 GB |
| FP16 / BF16 | 2 | 14 GB | 140 GB |
| INT8 | 1 | 7 GB | 70 GB |
| INT4 | 0.5 | **3.5 GB** | 35 GB |

Memory is roughly parameters × bytes-per-parameter, plus overhead for activations and the KV cache. The practical consequence: a 7B model at 4-bit fits on a laptop GPU, while at FP16 it does not. Quantization is often the difference between "runs locally" and "requires a server".

### How it works, briefly

Map a range of floating-point values onto a small set of integers, storing a scale factor to convert back. Weights within a group share the scale, so the quantization error stays small.

| Type | When applied | Notes |
| --- | --- | --- |
| **Post-training (PTQ)** | After training, no retraining | Fast and easy; GPTQ and AWQ use a small calibration set to minimise error |
| **Quantization-aware (QAT)** | During training | Better quality at low bit widths, but requires the training pipeline |

### What it costs you

Down to 8-bit, quality loss is usually negligible. At 4-bit it is small but measurable, and tends to show up first on the hardest tasks — multi-step reasoning, precise arithmetic, long-context coherence — rather than on casual conversation. Benchmark on **your** task before assuming a quantized model is equivalent; averages on public benchmarks can hide a regression that matters to you.

A pragmatic rule: prefer a **larger model quantized** over a **smaller model at full precision** when memory is the constraint. A 4-bit 13B model typically beats an FP16 7B model at similar memory cost. Test it, but that is the usual direction.


## What changed since 2017

The block from Guide 3 is still recognisable in every modern model, but almost every component has been quietly refined. If you open a current model's code, these are the differences you will see.

| Component | Original (2017) | Modern | Why |
| --- | --- | --- | --- |
| Norm placement | Post-norm (after sub-layer) | **Pre-norm** (before) | Far more stable gradients in deep stacks; removes the need for careful warmup tuning |
| Normalization | LayerNorm | **RMSNorm** | Drops the mean-centering step; nearly identical quality, measurably faster |
| Activation | ReLU | **SwiGLU** / GeGLU | Gated activations consistently improve quality per parameter |
| Position | Sinusoidal absolute | **RoPE** | Encodes relative position; extends to longer contexts far more gracefully |
| Attention | Multi-head | **GQA** / MQA | Query heads share key/value heads, shrinking the KV cache dramatically |
| Bias terms | Present | Often removed | Little quality impact; fewer parameters and slightly faster |
| Attention kernel | Naive | **FlashAttention** | Identical math, memory-aware implementation, several times faster |

### Grouped-Query Attention, since it matters most

Sharing key/value heads shrinks the KV cache several-fold with almost no quality cost.

During generation, the KV cache dominates memory — every layer stores keys and values for every past token, for *every head*. GQA notes that queries need to be diverse but keys and values can be shared. With 32 query heads and 8 key/value groups, four query heads share one set of KVs, cutting the cache by 4× with almost no quality loss. MQA takes it to the extreme with a single shared KV head. This is why modern models can serve long conversations without exhausting memory.

### SwiGLU, briefly

SwiGLU(x) = ( Swish(W1x) ⊙ W2x ) W3

Two parallel projections instead of one: one passes through a smooth activation (Swish), the other stays linear, and they are multiplied element-wise (⊙) before a final projection. The linear branch acts as a **gate**, letting the network modulate how much of each dimension passes through. It costs a third matrix, so implementations shrink the hidden dimension to keep the parameter count comparable — and still come out ahead.

None of these is revolutionary alone. Together they represent a decade of accumulated engineering: the same architecture, tuned relentlessly for stability, speed and memory. Understanding them is what lets you read a model card and know what you are actually getting.


## Mixture of Experts

Scaling laws say bigger is better, but bigger also means slower and more expensive to run. **Mixture of Experts** breaks that link: it lets a model have far more parameters than it uses on any given token.

### The idea

Replace the single feed-forward network in a block with N parallel "expert" FFNs, plus a small **router** that decides which one or two each token should visit.

### Total versus active parameters

This is the key distinction and a frequent source of confusion. A model with 8 experts of 7B each has roughly **56B total parameters**, but if the router selects 2 per token, only about **14B are active** for any given token. Memory must hold all 56B; compute costs resemble a 14B model. You get the knowledge capacity of a large model at the inference speed of a small one — provided you can afford the memory.

Think of a hospital. A general practitioner handles everything and must know a little of all things. A hospital instead employs many specialists and a receptionist who routes each patient to the right two. The institution collectively knows vastly more, but any single patient occupies only two doctors' time.

### The difficulties

| Problem | Why it happens | Mitigation |
| --- | --- | --- |
| **Load imbalance** | The router develops favourites; some experts get most tokens while others idle and never improve | An auxiliary **load-balancing loss** that penalises uneven routing |
| **Memory** | All experts must be resident even though most are unused per token | Expert parallelism across GPUs; offloading |
| **Training instability** | Routing is discrete and non-differentiable at the decision point | Softmax gating with top-k selection, noise during training |

MoE is how several frontier models achieve very large capacity at manageable serving cost. When you see a model described as "8×22B" or with a much larger total than active parameter count, it is a mixture of experts. For your own deployment the practical implication is that **VRAM requirements track total parameters, while latency tracks active parameters**.


## Long context

Context windows have grown from 512 tokens to hundreds of thousands. Guide 3 explained the quadratic obstacle; this section covers how it was overcome and what the remaining limits are.

### What made it possible

| Advance | Contribution |
| --- | --- |
| **FlashAttention** | Removed the n² memory bottleneck by never materialising the score matrix; exact results, far less memory |
| **RoPE scaling** | Interpolating or adjusting rotary frequencies lets a model trained at 4k extend to 32k+ with brief additional training |
| **GQA** | Shrinks the KV cache, which grows linearly with context and becomes the binding constraint |
| **Ring / sequence parallelism** | Splits one long sequence across multiple GPUs during training |

### The honest limitations

**A large window is not the same as reliable use of that window.** Evaluations repeatedly find a "lost in the middle" effect: models retrieve information placed at the very start or very end of a long context far more reliably than material buried in the middle. A 200k window does not guarantee the model will notice a crucial sentence at position 90,000.

Two further costs are easy to forget: the KV cache grows linearly with context, so long conversations consume substantial GPU memory per user; and time-to-first-token grows with the prompt, because the whole prompt must be processed before generation starts.

### Long context versus retrieval

|  | Long context | RAG |
| --- | --- | --- |
| Cost per query | High — you pay for every token, every call | Low — retrieve only what is relevant |
| Freshness | Whatever you paste in | Index updates instantly, no retraining |
| Scale of corpus | Limited by the window | Effectively unlimited |
| Attribution | Hard to trace a claim to a source | Natural — you know which chunk was retrieved |
| Best for | One long document, whole-file reasoning | Large corpora, changing facts, citations required |

These are complements, not rivals. A mature system retrieves the right dozen chunks *and* has a generous window to reason over them together. Long context reduced the pressure to chunk aggressively; it did not remove the need for retrieval, because you cannot paste a company's entire document store into every request — nor would you want to pay for it. Guide 5 builds this pipeline end to end.


## Inference in production

Training is a one-off expense; inference is paid on every request forever. For most teams, this is where the engineering effort and the budget actually go.

### Two phases with very different characteristics

Why generation feels slow, why quantization speeds it up so much, and why batching users together is nearly free.

| Phase | What happens | Bottleneck |
| --- | --- | --- |
| **Prefill** | Process the entire prompt at once, building the KV cache | **Compute**-bound — a big parallel matrix operation |
| **Decode** | Generate tokens one at a time, each attending to the cache | **Memory-bandwidth**-bound — little compute, constant weight reading |

This asymmetry explains a lot. Decoding one token requires reading **every weight in the model** from memory to do a small amount of arithmetic — the GPU's compute units sit mostly idle waiting for data. That is why generation feels slow relative to the hardware's theoretical throughput, why quantization speeds up decoding so effectively (fewer bytes to read), and why batching many users together is nearly free: you read the weights once and serve everyone.

### The techniques that matter

| Technique | What it does |
| --- | --- |
| **KV caching** | Reuse past keys and values instead of recomputing. Non-negotiable. |
| **Continuous batching** | Add and remove requests from the running batch dynamically, rather than waiting for the slowest to finish. Often a several-fold throughput gain. |
| **PagedAttention** | Manage the KV cache in fixed pages like virtual memory, eliminating fragmentation and enabling prefix sharing. |
| **Speculative decoding** | A small draft model proposes several tokens; the large model verifies them in one pass. Accepted tokens come nearly free. |
| **Prefix caching** | Reuse the KV cache for a shared system prompt across requests — a large win when every call begins identically. |

**Why speculative decoding works.** Verifying k proposed tokens costs one forward pass, the same as generating a single token — because verification is parallel while generation is sequential. If the small model's guesses are accepted most of the time, you get several tokens for the price of one. Quality is unchanged: any rejected token is simply regenerated correctly by the large model.

### Metrics to instrument

| Metric | Meaning | Driven by |
| --- | --- | --- |
| **TTFT** | Time to first token — how responsive it feels | Prompt length, prefill speed, queueing |
| **TPOT** | Time per output token — reading speed | Memory bandwidth, model size, quantization |
| **Throughput** | Total tokens/second across all users | Batching strategy, hardware |
| **Cost per 1k tokens** | The number finance cares about | All of the above |

TTFT and throughput pull against each other. Larger batches raise throughput and lower cost per token, but each request waits longer to start. Interactive products optimise TTFT and stream tokens so the user sees progress immediately; batch pipelines optimise throughput and ignore latency. Decide which you are building before tuning anything.


## Choosing, and a cheat sheet

### The decision ladder

Most teams reach for rung four before exhausting rungs one and two — which is where the cheap wins live.

Work down this list and stop at the first rung that solves your problem. Each step costs meaningfully more than the one above it.

| Step | Try when | Effort |
| --- | --- | --- |
| 1 · **Better prompting** | Always first. Clear instructions, few-shot examples, structured output | Minutes |
| 2 · **RAG** | The model lacks knowledge of your documents or current facts | Days |
| 3 · **A better base model** | The task is genuinely hard and your model is small | Hours |
| 4 · **LoRA fine-tuning** | You need a consistent format, tone, or domain behaviour | Days, one GPU |
| 5 · **Full fine-tuning** | Large domain shift, abundant data, LoRA plateaued | Weeks, multi-GPU |
| 6 · **Pretraining** | Almost never | Millions |

### Quick reference

| Term | One-line meaning |
| --- | --- |
| **Base model** | Pretrained text continuer; not yet an assistant |
| **Instruct / chat model** | Base model after SFT and preference tuning |
| **SFT** | Supervised fine-tuning on (instruction, response) pairs |
| **RLHF / DPO** | Aligning to human preferences; DPO does it without a reward model |
| **LoRA** | Low-rank adapters — fine-tune ~1% of parameters |
| **QLoRA** | LoRA on a 4-bit quantized base |
| **MoE** | Many experts, a router picks a few per token; total ≫ active parameters |
| **GQA** | Query heads share KV heads; smaller cache |
| **RoPE** | Rotary position encoding; the modern standard |
| **TTFT / TPOT** | Latency to first token / per subsequent token |

### Reading a model card

- **Parameters** — and for MoE, both total and active
- **Context length** — plus whether long-context quality was actually evaluated
- **Base or instruct** — a base model will disappoint you in a chat interface
- **Licence** — open weights are not always commercially usable
- **Training cutoff** — determines what it cannot know
- **Quantized variants** — what fits your hardware

### Three things to carry forward

**One.** Capability comes from pretraining; usefulness comes from alignment. A base model knows a great deal and helps with nothing until SFT and preference tuning shape it. **Two.** Fine-tuning teaches behaviour, retrieval supplies knowledge — confusing the two is the most common and most expensive mistake in applied LLM work. **Three.** Nearly every advance since 2017 is an efficiency advance: same architecture, less memory, fewer bits, fewer active parameters, better kernels.

### The series

| Guide | Covers |
| --- | --- |
| 1 · Machine Learning ✓ | Models, loss, gradient descent, evaluation |
| 2 · Deep Learning ✓ | Neurons, backprop, optimizers, CNNs, RNNs, embeddings |
| 3 · Transformers ✓ | Attention, multi-head, positional encoding, the block |
| 4 · Advanced Transformers ✓ (this one) | BERT/GPT, scaling, alignment, LoRA, quantization, MoE, inference |
| **5 · NLP in depth** | Tokenization, embeddings in practice, **chunking strategies and their trade-offs**, retrieval, reranking, RAG architecture, evaluation |

Guide 5 is the applied finale, and the one closest to your daily work — it goes deep on the decisions that actually determine whether a retrieval system answers correctly.
