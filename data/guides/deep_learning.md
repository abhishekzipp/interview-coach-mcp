## Why deep learning?

In Guide 1, you built models where **you** chose the features. To predict house prices, you handed the model "size", "bedrooms", "age". That works beautifully for tabular data. But now consider a photograph of a cat.

What are the features? "Number of whiskers"? "Ear pointiness"? You could spend years hand-engineering them and still fail — the concept "cat" is a hierarchy of patterns too subtle to write down. This is where classical ML hits a wall.

Deep learning's central promise is **automatic feature learning**. Instead of you designing features, the network discovers them — layer by layer, simple to complex. Give it raw pixels and it will invent the notion of "edge", then "texture", then "ear", then "cat", entirely on its own.

### The hierarchy of learned features

### What changed: why now?

The core mathematics of neural networks dates to the 1950s–80s. Three things arrived later and made them practical:

| Ingredient | Why it mattered |
| --- | --- |
| **Data** | Deep networks have millions of parameters; they need vast examples. The internet supplied them. |
| **Compute** | GPUs perform the matrix multiplications at the heart of networks thousands of times faster than CPUs. |
| **Algorithms** | Better activations (ReLU), initialization, normalization and optimizers made deep networks trainable at all. |

### When to use deep learning — and when not to

| Use deep learning | Stay with classical ML |
| --- | --- |
| Images, audio, text, video — unstructured data | Tabular / spreadsheet data (boosting usually wins) |
| You have lots of data (tens of thousands+) | Small datasets (hundreds to a few thousand rows) |
| Features are hard to hand-design | You need interpretability and simple explanations |
| You have GPU access and time to train | You need fast iteration on modest hardware |

**An honest caveat.** Deep learning is not automatically better. On a 5,000-row spreadsheet, a tuned gradient-boosting model will usually beat a neural network, train in seconds, and be easier to explain. Choose the tool for the data.

**What carries over from Guide 1.** Everything. A neuron is logistic regression. Training is gradient descent. The loss is still MSE or cross-entropy. Overfitting and regularization remain the central struggle. You are not starting over — you are scaling up.


## The neuron

Everything in deep learning is built from one small unit. The good news: you already know it. A neuron is **logistic regression with a different name**.

### What a neuron does

It receives several inputs, weighs each by importance, adds them up with a bias, and passes the result through a squashing function:

z = w1x1 + w2x2 + … + wnxn + b   →   a = f(z)weighted sum, then activation

xj — the inputs (either raw features, or outputs from the previous layer). wj — the **weights**, one per input, learned during training; each says how much that input matters and in which direction. b — the **bias**, a learned offset that lets the neuron shift its threshold. z — the **pre-activation** or logit: the raw weighted sum. f — the **activation function**, which bends the output (Section 4). a — the neuron's final **activation**, what it passes onward.

A neuron is a small committee member casting a weighted vote. Each input is an opinion; the weights say whose opinion counts and how much; the bias is the member's own predisposition; and the activation is how strongly they finally speak up. Stack thousands of such members into layers and the committee can reason about remarkably complex questions.

### Why the bias matters

Without a bias the neuron must output zero when its inputs are zero. The bias buys it a threshold of its own.

Without b, the neuron's output is forced through the origin — when all inputs are zero, the output must be zero. The bias frees it to shift left or right, so the neuron can fire at whatever threshold the data demands. It is the same intercept term you saw in linear regression.

**The connection.** A single neuron with a sigmoid activation *is* logistic regression: weighted sum, then sigmoid, then a probability. Deep learning's power does not come from the unit — it comes from **composing** thousands of them in layers, so each layer transforms the representation the previous one produced.


## Networks & layers

Arrange neurons in columns and connect every neuron in one column to every neuron in the next. That is a **fully connected** (dense) neural network, also called a multilayer perceptron.

| Layer | Role | Size determined by |
| --- | --- | --- |
| **Input** | Holds the raw features; performs no computation | Number of features (e.g. 784 for a 28×28 image) |
| **Hidden** | Learns intermediate representations — the actual "thinking" | Your choice (a hyperparameter) |
| **Output** | Produces the final answer | The task: 1 neuron for regression or binary, k for k classes |

### Writing a layer with matrices

Computing each neuron separately would be slow. Instead we compute an entire layer in one matrix operation — which is exactly what GPUs excel at:

a[l] = f( W[l] a[l−1] + b[l] )one layer, vectorised

The superscript [l] means "layer l". a[l−1] is the vector of activations coming from the previous layer. W[l] is the **weight matrix** for this layer: it has one row per neuron in this layer and one column per input, so a layer with 4 neurons receiving 3 inputs has a 4×3 matrix. Multiplying Wa computes every neuron's weighted sum at once. b[l] is the bias vector (one per neuron), and f applies the activation element-wise.

### How many layers and neurons?

These are design choices, not learned. Practical guidance:

- **Start small.** One or two hidden layers of 32–128 neurons solves a surprising number of tabular problems.
- **Depth over width.** Two layers of 64 usually beat one layer of 128, because depth builds hierarchy.
- **Grow until you overfit, then regularize.** If the model cannot even fit the training data, it is too small. Once it overfits, you have enough capacity and can apply the tools in Section 10.

**Universal approximation.** A theorem states that a network with a single sufficiently wide hidden layer can approximate essentially any continuous function. In practice this is reassuring but not a recipe: *deep* networks reach the same accuracy with far fewer neurons, because composing layers is a much more efficient way to express complexity.


## Activation functions

The activation is the small non-linear bend applied after each weighted sum. It is easy to overlook and absolutely essential.

### Why non-linearity is non-negotiable

The XOR problem. Stacked linear layers can only ever draw a straight boundary, no matter how many you use.

Suppose you remove activations entirely, so each layer just computes Wa + b. Stack two such layers and you get W2(W1x + b1) + b2, which simplifies to a single matrix times x plus a constant — **another linear model**. A hundred layers would collapse into one. Without a non-linear activation, depth buys you nothing at all.

### The main choices

#### Sigmoid

σ(z) = 11 + e−z   →   output in (0, 1)

The classic S-curve from Guide 1. Still ideal for a **binary output layer**, where you want a probability. But it is a poor choice for hidden layers, for one important reason.

**The vanishing gradient problem.** Look at the sigmoid's shape: at large positive or negative z, the curve is nearly flat, so its slope is almost zero. During backpropagation (Section 7), gradients are multiplied layer by layer. Multiply many numbers below 1 and the result collapses toward zero — so early layers receive essentially no learning signal and stop improving. This is precisely why deep networks were difficult to train before ReLU.

#### Tanh

tanh(z) = ez − e−zez + e−z   →   output in (−1, 1)

A rescaled sigmoid centred at zero. Zero-centred outputs help optimisation, so tanh is better than sigmoid for hidden layers — but it still saturates at the extremes and still suffers vanishing gradients. It survives mainly inside LSTMs.

#### ReLU — the default

ReLU(z) = max(0, z)keep positives, zero out negatives

Almost absurdly simple: if the input is positive, pass it through unchanged; if negative, output 0. Its slope is exactly 1 for all positive inputs — so gradients flow backward **without shrinking**, which is what makes very deep networks trainable. It is also trivially fast to compute.

Sigmoid and tanh flatten at the edges — gradients die there. ReLU keeps a constant slope of 1 on the right.

#### Leaky ReLU and friends

ReLU has one flaw: a neuron whose input is always negative outputs 0 forever, its gradient is 0, and it never recovers — a **dead neuron**. Leaky ReLU fixes this by letting a small trickle through:

LeakyReLU(z) = max(0.01z, z)

Negative inputs now produce a small negative output with a small but non-zero slope, so the neuron can come back to life. **GELU** — a smooth, probabilistic relative of ReLU — has become the standard inside Transformers, which you will meet in Guide 3.

#### Softmax — for multi-class outputs

softmax(zi) = ezi∑j ezj

Used only in the **output layer** for multi-class problems. Take each class's raw score zi, exponentiate it (making everything positive and amplifying differences), then divide by the total so the numbers sum to 1. The result is a proper probability distribution across classes: scores [2.0, 1.0, 0.1] become roughly [0.66, 0.24, 0.10].

### Choosing quickly

| Position | Use | Why |
| --- | --- | --- |
| Hidden layers | **ReLU** (or GELU) | No vanishing gradient, fast, well-tested default |
| Output — regression | **None** (linear) | The prediction may be any real number |
| Output — binary | **Sigmoid** | Gives one probability in (0, 1) |
| Output — multi-class | **Softmax** | Gives probabilities across classes that sum to 1 |


## Forward propagation

Forward propagation is simply the act of making a prediction: push the input through every layer in turn until a number comes out the other end.

a[0] = x  →  a[1] = f(W[1]a[0] + b[1])  →  …  →  ŷ = a[L]
input flows to output

Start by calling the input itself "layer 0". Each subsequent layer takes the previous layer's activations, applies its weights and bias, and squashes the result. L is the final layer, and its activation a[L] is the network's prediction ŷ. Nothing is learned here — the weights are simply used.

An assembly line. The raw material (input) enters at one end; each station (layer) transforms it a little; a finished product (prediction) emerges. Forward propagation is one pass down the line.

### Doing it by hand, once

A tiny network: 2 inputs, one hidden layer of 2 ReLU neurons, one linear output. Suppose the weights are already set.

```
x  = [1.0, 2.0]

# hidden layer
W1 = [[0.5, -0.2],      # neuron 1 weights
      [0.3,  0.8]]      # neuron 2 weights
b1 = [0.1, -0.5]

z1 = [0.5(1.0) + (-0.2)(2.0) + 0.1,   0.3(1.0) + 0.8(2.0) + (-0.5)]
   = [0.5 - 0.4 + 0.1,                 0.3 + 1.6 - 0.5]
   = [0.2, 1.4]
a1 = ReLU(z1) = [0.2, 1.4]            # both positive, pass through

# output layer
W2 = [1.5, -1.0];  b2 = 0.2
z2 = 1.5(0.2) + (-1.0)(1.4) + 0.2 = 0.3 - 1.4 + 0.2 = -0.9
ŷ  = -0.9                              # linear output, no activation
```

That is the whole of inference. A trained network with a billion parameters does exactly this, only with much larger matrices.

**Store the intermediates.** During training we keep every z and a computed on the way forward. Backpropagation needs them to work out the gradients — which is why training uses far more memory than inference.


## Loss functions

The loss answers one question: **how wrong was that prediction?** It converts the gap between ŷ and y into a single number that training will try to minimise. Choose it to match your task.

### Regression — Mean Squared Error

L = 1m ∑i=1m ( y(i) − ŷ(i) )2

Exactly as in Guide 1: square the errors so they cannot cancel, and so that large mistakes are punished disproportionately. Use **MAE** (mean absolute error) instead when your data has outliers you do not want dominating the loss, or **Huber loss**, which behaves like MSE for small errors and like MAE for large ones.

### Binary classification — Binary Cross-Entropy

L = − 1m ∑ [ y log(ŷ) + (1 − y) log(1 − ŷ) ]

The same log loss from Guide 1. Because y is either 0 or 1, only one term survives per example. If y = 1 the loss is −log(ŷ): predicting 0.99 costs almost nothing, predicting 0.01 costs a great deal. It punishes **confident and wrong** far more than **uncertain and wrong**, which is exactly the behaviour we want to train into a classifier.

### Multi-class — Categorical Cross-Entropy

L = − ∑k=1K yk log(ŷk)

K is the number of classes. The true label is **one-hot encoded**: a vector that is 1 at the correct class and 0 everywhere else. So all terms vanish except the correct class, and the loss reduces to −log(probability assigned to the correct class). Predict 0.9 for the right class and loss is small; predict 0.05 and it is large. Pair this with a softmax output layer.

### Picking the right pair

| Task | Output layer | Loss |
| --- | --- | --- |
| Regression | 1 neuron, no activation | MSE (or MAE / Huber) |
| Binary classification | 1 neuron, sigmoid | Binary cross-entropy |
| Multi-class (one label) | K neurons, softmax | Categorical cross-entropy |
| Multi-label (many at once) | K neurons, sigmoid each | Binary cross-entropy per label |

**A frequent bug.** Pairing a softmax output with a binary cross-entropy loss, or applying softmax twice (once in the model and again inside the loss function). Most frameworks offer a fused version — in PyTorch, `CrossEntropyLoss` expects **raw logits** and applies the softmax internally. Read the documentation before adding your own.


## Backpropagation

Here is the idea that makes deep learning possible. We know the network is wrong by some amount. The question is: **how much did each individual weight contribute to that error?** Answer that, and gradient descent can fix every weight at once.

A restaurant receives a complaint that the dish was too salty. The head chef traces backward: how much did the sauce station contribute? The seasoning step? The stock prepared that morning? Blame is assigned proportionally down the chain, and each station adjusts. Backpropagation assigns blame to weights in exactly this way.

### The chain rule, stated plainly

Influence multiplies along a path. Backpropagation is this rule applied down a long chain of layers.

Backpropagation is one calculus rule applied repeatedly. If a affects b, and b affects c, then the effect of a on c is the product of the two effects:

∂c∂a = ∂c∂b · ∂b∂athe chain rule

Read ∂c∂a as "how much c changes when I nudge a slightly". The rule says influence **multiplies along a path**. If turning a dial doubles a pressure, and doubling that pressure triples a temperature, then turning the dial multiplies the temperature by six. A neural network is a long chain of such dependencies from each weight to the final loss — so we multiply the local effects back along the chain.

### The four steps of one training iteration

### What flows backward

Two passes, two directions. The same edges carry activations one way and blame the other.

Start at the output, where the error is directly measurable, then walk backward layer by layer. For the final layer the signal is beautifully simple:

δ[L] = ŷ − ythe error at the output

Then propagate that signal to the previous layer, and read off the gradients for each layer's weights:

δ[l] = ( W[l+1]T δ[l+1] ) ⊙ f′(z[l])      ∂L∂W[l] = δ[l] a[l−1]T

Do not memorise this — read its shape. δ[l] ("delta") is the **error signal at layer l**. To get it, take the next layer's error and push it back through that layer's weights (the transpose T simply reverses the direction of the matrix multiplication), then multiply element-wise (⊙) by f′, the **slope of the activation** at that layer — because if a neuron was in a flat region, it barely influenced anything and deserves little blame. The weight gradient is then **error × the input that weight saw**, the very same "error × input" pattern from linear and logistic regression in Guide 1.

Two passes, two directions. Forward, **activations** flow left to right and become a prediction. Backward, **blame** flows right to left and becomes gradients. Each weight ends up knowing precisely how it should change, and the optimizer applies that change.

### Two failure modes worth naming

Repeated multiplication is the culprit either way — below 1 the signal dies, above 1 it detonates.

| Problem | What happens | Remedies |
| --- | --- | --- |
| **Vanishing gradients** | Repeated multiplication by small numbers shrinks the signal to nothing; early layers stop learning | ReLU activations, careful initialization, batch norm, residual (skip) connections |
| **Exploding gradients** | Repeated multiplication by large numbers blows the signal up; weights become NaN | Gradient clipping, lower learning rate, better initialization |

**In practice you never write this.** PyTorch and TensorFlow build a computation graph as you run the forward pass and derive all gradients automatically — `loss.backward()` is the entire implementation. Understanding backpropagation still matters, because when training silently fails, the cause is almost always a gradient that vanished, exploded, or never flowed at all.


## Optimizers

Backpropagation tells you which direction each weight should move. The **optimizer** decides how far to step and how to smooth the journey. Plain gradient descent is the starting point; everything else improves on it.

### The baseline: SGD

θ ← θ − α · ∇L

Take the gradient, scale it by the learning rate, subtract. Simple and effective, but it has two annoyances: it moves slowly through long shallow valleys, and it oscillates across steep narrow ones.

### Momentum

Side-to-side oscillations cancel in the running average, while the consistent downhill component accumulates.

v ← βv + (1−β)∇L     θ ← θ − αv

v is a running average of recent gradients — a "velocity". β (typically 0.9) controls how much history to keep: each step, 90% of the old velocity is retained and 10% of the new gradient is mixed in. Instead of reacting to one noisy gradient, the parameter builds up speed in directions that are **consistently** downhill, and oscillations in conflicting directions cancel out.

A ball rolling downhill rather than a hiker taking discrete steps. The ball accumulates speed on long slopes and rolls straight through small bumps that would trap a cautious walker.

### RMSProp — per-parameter step sizes

Some weights need big adjustments, others tiny ones. A single global learning rate serves both badly. RMSProp keeps a running average of each gradient's *squared* magnitude and divides by its square root — so parameters with consistently large gradients take smaller steps, and rarely-updated ones take larger steps.

### Adam — the default

**Adam** (Adaptive Moment Estimation) combines both ideas: momentum's smoothed direction and RMSProp's per-parameter scaling.

m ← β1m + (1−β1)∇L    
v ← β2v + (1−β2)(∇L)2    
θ ← θ − α m√v + ε

m is the smoothed gradient (the direction to go, from momentum) and v is the smoothed squared gradient (how large this parameter's gradients typically are). Dividing m by √v gives each parameter its own effective step size. ε is a tiny constant (like 10−8) purely to avoid dividing by zero. Defaults β1=0.9, β2=0.999 work almost everywhere.

| Optimizer | Character | When to use |
| --- | --- | --- |
| **SGD** | Slow, noisy, but often generalises well | Vision models with a tuned schedule; when you want peak accuracy |
| **SGD + Momentum** | Faster, smoother | A strong classical choice for CNNs |
| **Adam** | Fast convergence, little tuning | **The default.** Start here for almost anything |
| **AdamW** | Adam with correct weight decay | Transformers and modern large models |

### Learning rate schedules

Warmup protects the first few hundred steps; the decay that follows lets the model settle precisely.

A fixed learning rate is a compromise: large enough to move quickly early, small enough to settle precisely later — you cannot have both. So change it during training.

- **Step decay** — cut the rate by 10× at fixed epochs.
- **Cosine annealing** — glide smoothly down following a cosine curve. Very common today.
- **Warmup** — start very small for the first few hundred steps, then rise. Essential for Transformers, where early large steps destabilise training.

**The single most important hyperparameter is the learning rate.** If a model refuses to learn, or the loss becomes NaN, adjust this before anything else. A reasonable starting point is 3×10−4 for Adam.


## Initialization & normalization

Two unglamorous details that decide whether a deep network trains at all.

### Why initialization matters

Weights must start somewhere. The choice is not arbitrary:

| Start with… | Consequence |
| --- | --- |
| All zeros | **Fatal.** Every neuron in a layer computes the same thing and receives the same gradient, so they remain identical forever. The layer behaves as a single neuron — this is the *symmetry problem*. |
| Large random values | Activations saturate or explode; gradients blow up |
| Tiny random values | Signal shrinks layer by layer until it vanishes |
| **Scaled random values** | Signal variance stays stable across layers — what we want |

**He initialization** (for ReLU) draws weights from a distribution with variance 2/nin, where nin is the number of inputs to that neuron. **Xavier/Glorot** (for tanh/sigmoid) uses 1/nin. The reasoning: a neuron summing many inputs produces a larger value the more inputs it has, so we shrink the weights in proportion to keep each layer's output variance roughly equal to its input variance. Frameworks apply sensible defaults automatically — but if a deep network will not train, check this.

### Batch normalization

As training proceeds, weights change, so the distribution of inputs arriving at each layer keeps shifting — every layer is chasing a moving target. Batch norm stabilises this by **standardising activations inside the network**.

x̂ = x − μbatch√(σ2batch + ε)      y = γx̂ + β

For each mini-batch, subtract that batch's mean and divide by its standard deviation, so activations are centred at 0 with spread 1 — the same standardisation from Guide 1, applied mid-network. But forcing every layer to have mean 0 might destroy useful information, so we add two **learnable** parameters: γ (scale) and β (shift). The network can learn to undo the normalization if that turns out to be better. Benefits: faster training, tolerance of higher learning rates, and a mild regularizing effect.

**Layer normalization** is the variant used in Transformers. Rather than normalising across the batch, it normalises across the features of each individual example — which makes it independent of batch size and well suited to sequences of varying length.


## Regularization

Deep networks have enormous capacity — millions of parameters can memorise a training set completely. Regularization is how we force generalisation instead of memorisation. The concepts from Guide 1 return, plus two techniques unique to neural networks.

### Dropout

Dropout forces every neuron to learn a feature that is useful on its own.

During training, randomly switch off a fraction of neurons in a layer on every forward pass — typically 20–50%.

Why deliberately damage the network? Because it prevents **co-adaptation**. If a neuron can always rely on one particular partner being present, the pair develops a fragile joint trick that fits the training data. When any neuron may vanish at random, each must learn a feature that is useful *on its own*. The effect resembles training a huge ensemble of thinned networks and averaging them — and ensembles, as Guide 1 showed, generalise well.

**Training versus inference.** Dropout is active only while training. At prediction time every neuron participates, with outputs scaled appropriately so the expected value matches. This is exactly what `model.eval()` in PyTorch switches off — forgetting to call it is a classic source of erratic evaluation numbers.

### Weight decay (L2)

The same L2 penalty from Guide 1: add the sum of squared weights to the loss, discouraging large weights and therefore overly sharp decision boundaries. In modern code this is the `weight_decay` argument on the optimizer; **AdamW** implements it in the mathematically correct way.

### Early stopping

Watch validation loss each epoch. It falls, flattens, then begins to rise as the model starts memorising. Stop at the minimum and keep those weights.

Training loss keeps falling; validation loss turns upward. The turning point is where generalisation is best.

### Data augmentation

The most effective regularizer is more data — and you can often manufacture it. Rotate, flip, crop, or recolour images; the label is unchanged but the network sees fresh examples and learns that a cat rotated ten degrees is still a cat. Text can be augmented with synonym substitution or back-translation; audio with pitch and speed shifts.

### Choosing a remedy

| Symptom | Diagnosis | Try |
| --- | --- | --- |
| Both training and validation loss are high | Underfitting | Bigger model, train longer, raise learning rate, better features |
| Training loss low, validation loss high | Overfitting | Dropout, weight decay, augmentation, early stopping, more data |
| Loss is NaN | Exploding gradients | Lower learning rate, gradient clipping, check initialization |
| Loss barely moves | Dead network or vanishing gradients | Check learning rate, switch to ReLU, verify data scaling |


## Training in practice

Enough theory — here is a complete, honest training loop in PyTorch, with the vocabulary you need to read any codebase.

### Three words to keep straight

| Term | Meaning |
| --- | --- |
| **Batch** | A group of examples processed together before one weight update. Typical: 32, 64, 128. |
| **Iteration / step** | One batch processed → one weight update. |
| **Epoch** | One complete pass over the entire training set. 10,000 examples with batch size 100 = 100 iterations per epoch. |

### A complete training script

```
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

# ---- 1. the model: layers stacked in sequence ----
model = nn.Sequential(
    nn.Linear(n_features, 128),   # weighted sum: n_features -> 128 neurons
    nn.ReLU(),                    # non-linearity
    nn.Dropout(0.3),              # regularization: drop 30% while training
    nn.Linear(128, 64),
    nn.ReLU(),
    nn.Dropout(0.3),
    nn.Linear(64, n_classes),     # output layer: raw logits, NO softmax here
)

# ---- 2. loss and optimizer ----
criterion = nn.CrossEntropyLoss()                  # applies softmax internally
optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=1e-2)
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS)

train_loader = DataLoader(TensorDataset(X_train, y_train), batch_size=64, shuffle=True)
val_loader   = DataLoader(TensorDataset(X_val,   y_val),   batch_size=64)

# ---- 3. the loop ----
best_val, patience, wait = float('inf'), 5, 0

for epoch in range(EPOCHS):
    model.train()                          # dropout ON
    for xb, yb in train_loader:
        optimizer.zero_grad()              # clear old gradients (they accumulate!)
        preds = model(xb)                  # forward pass
        loss  = criterion(preds, yb)       # how wrong?
        loss.backward()                    # backprop: fills .grad on every parameter
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)   # guard against explosions
        optimizer.step()                   # update the weights

    # ---- 4. validation ----
    model.eval()                           # dropout OFF
    val_loss = 0.0
    with torch.no_grad():                  # no gradient tracking = faster, less memory
        for xb, yb in val_loader:
            val_loss += criterion(model(xb), yb).item()
    val_loss /= len(val_loader)
    scheduler.step()

    # ---- 5. early stopping ----
    if val_loss < best_val:
        best_val, wait = val_loss, 0
        torch.save(model.state_dict(), "best.pt")     # keep the best weights
    else:
        wait += 1
        if wait >= patience:
            print(f"early stop at epoch {epoch}")
            break
```

**The four bugs everyone hits.** Forgetting `optimizer.zero_grad()` — gradients silently accumulate across batches and training goes haywire. Forgetting `model.eval()` — dropout stays on during validation and your metrics look randomly bad. Applying softmax before `CrossEntropyLoss` — it is applied twice. Forgetting `torch.no_grad()` in the validation loop — it still works but wastes memory and time.

### Reading the loss curves

Plot training and validation loss every epoch. It is the single most informative diagnostic you have, and it tells you exactly which section of this guide to revisit:

| Curve shape | What it means | Action |
| --- | --- | --- |
| Both fall and converge together | Healthy training | Continue; consider a larger model for more headroom |
| Training falls, validation rises | Overfitting | Section 10 — dropout, decay, augmentation, early stop |
| Both plateau while still high | Underfitting | Bigger model, longer training, higher learning rate |
| Loss spikes or becomes NaN | Learning rate too high / exploding gradients | Lower the rate, clip gradients |
| Loss is completely flat from step 1 | Nothing is learning | Check data scaling, learning rate, and that labels line up with inputs |

**Always overfit a tiny sample first.** Take 20 examples and train until the model reaches almost zero loss on them. If it cannot memorise 20 examples, there is a bug in your pipeline — not a modelling problem. This ten-minute check saves hours.


## Convolutional Neural Networks

Dense layers treat an image as a flat list of pixels, which throws away the single most useful fact about images: **nearby pixels are related**. CNNs are built around that fact.

### Why dense layers fail on images

A modest 224×224 colour image has 150,528 values. Connect that to a hidden layer of 1,000 neurons and you need 150 million weights — in the first layer alone. Worse, a cat in the top-left corner and the same cat in the bottom-right would activate entirely different weights; the network would have to learn "cat" separately for every position.

### The convolution operation

Instead of one weight per pixel, learn a small **filter** — say 3×3 — and slide it across the whole image, computing a weighted sum at each position. The same nine weights are reused everywhere. A filter that learns to detect a vertical edge detects it anywhere in the image. This is **parameter sharing**, and it delivers two enormous wins: far fewer parameters, and **translation invariance** — position no longer matters.

**The vocabulary.** **Kernel/filter size** — the window's dimensions, usually 3×3. **Stride** — how far the window jumps each move; stride 2 halves the output size. **Padding** — adding a border of zeros so the output keeps the input's dimensions ("same" padding). **Channels** — a colour image has 3 input channels (R, G, B); a conv layer with 64 filters produces 64 output channels, each a different learned feature map.

### Pooling

Max pooling keeps the strongest response in each window — smaller maps, and tolerance to small shifts.

After convolution, **max pooling** takes the largest value in each small window (usually 2×2), halving the width and height. This shrinks computation and adds tolerance to small shifts — an edge detected one pixel over still produces the same pooled result.

### The classic architecture

[ Conv → ReLU → Pool ] × N  →  Flatten  →  Dense → Output

Early blocks capture edges and textures; later blocks, working on smaller but deeper feature maps, capture shapes and object parts. Finally the maps are flattened into a vector and dense layers make the classification.

```
cnn = nn.Sequential(
    nn.Conv2d(3, 32, kernel_size=3, padding=1),   # 3 input channels (RGB) -> 32 feature maps
    nn.ReLU(),
    nn.MaxPool2d(2),                              # halve height and width

    nn.Conv2d(32, 64, kernel_size=3, padding=1),  # deeper: 32 -> 64 feature maps
    nn.ReLU(),
    nn.MaxPool2d(2),

    nn.Flatten(),
    nn.Linear(64 * 8 * 8, 128), nn.ReLU(), nn.Dropout(0.5),
    nn.Linear(128, n_classes),
)
```

### Residual connections

Beyond roughly twenty layers, plain CNNs get *worse* — gradients degrade on the long path back. **ResNet** solved this with a shortcut that adds a layer's input to its output:

output = F(x) + x

The block learns only the **residual** F(x) — the change to apply — rather than the full transformation. If no change helps, it can simply learn F(x) = 0 and pass the input through untouched. Crucially, the **+ x** gives gradients a direct highway backward that bypasses the layer entirely, so they never vanish. This one trick enabled networks hundreds of layers deep, and reappears in every Transformer block in Guide 3.

**Transfer learning is how CNNs are actually used.** Rather than training from scratch, take a model pretrained on millions of images (ResNet, EfficientNet), freeze the early layers that already know edges and textures, and retrain only the final layers on your data. You get strong results from a few thousand examples instead of millions.


## RNNs & LSTMs

CNNs assume neighbouring pixels relate. Sequences — sentences, time series, audio — carry a different structure: **order matters, and context accumulates**. "The movie was not good" and "the movie was good, not bad" share words but not meaning.

### The recurrent idea

Process one element at a time, and carry a **hidden state** forward as a running memory of everything seen so far:

ht = tanh( Whht−1 + Wxxt + b )new memory from old memory + new input

xt is the input at step t (say, the current word). ht−1 is the hidden state from the previous step — the summary of everything before now. The network mixes the two, squashes with tanh, and produces ht, the updated memory passed to the next step. Note that Wh and Wx are the **same at every timestep** — parameter sharing again, which is what lets an RNN handle sequences of any length.

### The long-range problem

Consider: *"I grew up in France… [forty words] … so I speak fluent **French**."* To predict the last word, the network must recall "France" from far back. But backpropagating through forty timesteps multiplies forty small numbers together — the gradient vanishes long before it arrives. A plain RNN reliably remembers roughly 5–10 steps and forgets beyond that.

### LSTM: memory with gates

Information can travel far along the cell state because the gates decide, per step, whether to disturb it.

The **Long Short-Term Memory** cell adds a separate **cell state** — a conveyor belt running straight through time with only minor linear interactions, so information can travel far without decaying. Three learned **gates** regulate it:

| Gate | Question it answers | Mechanism |
| --- | --- | --- |
| **Forget** | What should I discard from memory? | Sigmoid → multiply the cell state (0 erases, 1 keeps) |
| **Input** | What new information is worth storing? | Sigmoid picks what to write; tanh proposes the values |
| **Output** | What part of memory is relevant right now? | Sigmoid filters the cell state into the hidden state |

Each gate is a small neural layer ending in a sigmoid, producing numbers between 0 and 1 — a soft, **learnable** dial rather than a hard switch. "France" can be written into the cell state, kept through forty steps because the forget gate learns to output ≈1 for it, and released when "speak fluent \_\_\_" makes it relevant. **GRU** is a lighter variant with two gates that often performs comparably and trains faster.

### Why sequences moved on

LSTMs powered translation and speech for years, but two limits remained. They are **inherently sequential** — step t needs step t−1, so training cannot be parallelised across time, which is punishing on GPUs. And even gated memory strains over very long contexts.

**This is the doorway to Guide 3.** The Transformer discards recurrence entirely. Instead of passing memory step by step, **attention** lets every position look directly at every other position in one parallel operation. Long-range links become a single hop instead of forty, and the whole sequence trains at once. Everything you have learned — layers, activations, residual connections, layer norm, backpropagation — carries straight into it.


## Embeddings

A network consumes numbers, but language is made of words. How you make that conversion determines how much meaning survives.

### Why one-hot encoding fails for language

With a 50,000-word vocabulary, one-hot gives each word a 50,000-long vector of zeros with a single 1. Two problems: the vectors are enormous and wasteful, and — more importantly — **every pair of words is equally distant**. "King" is exactly as unrelated to "queen" as it is to "bicycle". All semantic structure is discarded.

### Dense vectors that carry meaning

Meaning becomes geometry: consistent relationships become consistent directions in the space.

An embedding maps each word to a short dense vector — perhaps 300 numbers — that is **learned from data**. Words appearing in similar contexts are pushed toward similar vectors. Nobody defines the dimensions; the model discovers that some directions in this space correspond to gender, some to tense, some to formality. Meaning becomes geometry: similar words become nearby points.

king − man + woman ≈ queensemantic arithmetic in vector space

This famous result says the **direction** from "man" to "woman" encodes something like gender, and adding that same direction to "king" lands you near "queen". It works because embeddings are trained on the **distributional hypothesis**: words that occur in similar contexts have similar meanings. "King" and "queen" share contexts (throne, royal, crown) except for gendered words — so their vectors differ mainly along one consistent axis.

### How they are learned

| Method | Training signal |
| --- | --- |
| **Word2Vec (skip-gram)** | Given a word, predict its neighbours. Words with similar neighbours converge to similar vectors. |
| **GloVe** | Factorise a global word co-occurrence matrix — how often each pair appears together across the corpus. |
| **Learned in-task** | An `nn.Embedding` layer trained jointly with your model, tuned to your specific task. |

```
embed = nn.Embedding(num_embeddings=vocab_size, embedding_dim=300)
# a lookup table: word id -> 300-dim vector. Its weights are learned like any other layer.
vecs = embed(token_ids)     # (batch, seq_len) -> (batch, seq_len, 300)
```

**The limitation that motivated everything after.** Word2Vec and GloVe give each word **one fixed vector**. But "bank" in *river bank* and *bank account* are different concepts sharing a spelling — a single vector must blur them together. The fix is **contextual embeddings**, where a word's vector depends on the sentence around it. That is precisely what BERT and GPT produce, and it is where Guides 3 and 4 are headed.

Embeddings are not only for words. The same principle powers recommendation systems (users and items in a shared space), and the vector search behind retrieval systems — where a sentence embedding lets you find semantically similar passages rather than keyword matches.


## Cheat sheet

### Architecture by data type

| Data | Architecture | Why |
| --- | --- | --- |
| Tabular | Gradient boosting first; a small MLP if you must | Trees usually win on structured data |
| Images | CNN, or a pretrained ResNet / EfficientNet | Exploits spatial locality; transfer learning is cheap |
| Sequences / time series | LSTM or GRU; increasingly Transformers | Order and context matter |
| Text | Transformers (Guide 3) | Long-range context, parallel training |

### Sensible defaults to start from

| Choice | Default |
| --- | --- |
| Hidden activation | ReLU (GELU for Transformers) |
| Optimizer | AdamW, learning rate 3×10−4 |
| Batch size | 32–128 (largest that fits comfortably in memory) |
| Dropout | 0.1–0.5 in dense layers |
| Weight init | He for ReLU (framework default is usually right) |
| Schedule | Cosine annealing, with warmup for Transformers |

### Debugging in order

- Can the model overfit 20 examples? If not, the bug is in the pipeline, not the model
- Are inputs scaled and free of NaNs?
- Do labels line up with inputs? (a shuffled-label bug is invisible but fatal)
- Is the learning rate sane? Sweep it before touching anything else
- Is the loss appropriate for the task, and not double-applying softmax?
- Is `zero_grad()` called, and `model.eval()` used for validation?
- Plot the loss curves — they name the problem for you

### Everything is one loop

Predict → measure the error → assign blame backward → step downhill → repeat. That is the entirety of deep learning. CNNs change *how* the weighted sums are arranged; RNNs add memory across time; Transformers replace memory with attention. The learning machinery underneath never changes — it is the gradient descent you learned in Guide 1.

### The series ahead

| Guide | Covers |
| --- | --- |
| 1 · Machine Learning ✓ | Models, loss, gradient descent, the algorithm zoo, evaluation |
| 2 · Deep Learning ✓ (this one) | Neurons to networks, backprop, optimizers, CNNs, RNNs, embeddings |
| **3 · Transformers** | Attention and self-attention, multi-head attention, positional encoding, the full architecture |
| 4 · Advanced Transformers | BERT, GPT, scaling laws, fine-tuning, LoRA/PEFT, RLHF, current architectures |
| 5 · NLP in depth | Tokenization, chunking strategies and their tradeoffs, retrieval, RAG, evaluation |

You now hold the foundations that every modern model is built on. Guide 3 takes the single idea that replaced recurrence — attention — and builds the Transformer from first principles.
