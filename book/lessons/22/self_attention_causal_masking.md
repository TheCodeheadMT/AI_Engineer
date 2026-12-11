(lesson-22)=
# ☑️ L22: Self-Attention and Causal Masking

In Lesson 21 we built attention as a *soft lookup*: a query compares itself against a set of keys and returns a weighted average of their values. In that setting the queries came from one sequence and the keys and values from another, as when a translation model looks back at the source sentence. In this lesson we point attention at a single sequence so that every token can gather information from the other tokens in that same sequence. This is {term}`Self-Attention`. Then we add one constraint that turns it into the engine of GPT-2: a token may look only at itself and the tokens *before* it. That constraint is the {term}`Causal Mask`. It is what allows a model to be trained on every position of a sequence at once and still generate text one token at a time without ever having "seen the answer."

:::{admonition} Lesson Objectives
:class: note

* Distinguish self-attention from the encoder–decoder (cross) attention of Lesson 21.
* Express "average over the past" as a matrix product with a lower-triangular weight matrix.
* Construct a causal mask and explain why it must be applied to the scores *before* the softmax.
* Compute the output of single-head causal self-attention by hand for a short sequence.
* Implement a causal self-attention head in PyTorch and trace its tensor shapes in GPT-2.
:::

<br>

<hr width="100%" size="4" color="black">

## Why This Matters

:::{admonition} Background: Where Self-Attention Came From
:class: seealso

In 2015, attention was something a translation model did to a *different* sentence. The decoder of Bahdanau, Cho, and Bengio learned which words of the English source to look at while it wrote each word of the French translation {footcite:p}`bahdanau2015neural`. Within a year several groups had turned attention back on the sentence being read. Cheng, Dong, and Lapata at Edinburgh gave an LSTM reader "intra-attention" over its own earlier words {footcite:p}`cheng2016long`. Parikh and colleagues at Google built a model for natural-language inference with no recurrence at all {footcite:p}`parikh2016decomposable`, and Lin and colleagues at IBM and Montréal used self-attention to compress a sentence into one embedding {footcite:p}`lin2017structured`.

In June 2017 Ashish Vaswani and seven co-authors, most of them at Google, went the rest of the way. Their Transformer translated with no recurrence, using only attention layers. Its decoder already masked future positions, so the prediction at position $t$ could use only positions before $t$ {footcite:p}`vaswani2017attention`.

The mask was older than the Transformer. In 2015 MADE cut connections inside an autoencoder so that each output saw only earlier inputs, which made its outputs a valid left-to-right probability distribution {footcite:p}`germain2015made`. A year later PixelCNN masked its convolutions so that each pixel of an image was predicted only from the pixels above it and to its left {footcite:p}`vandenoord2016pixel`.

The last step came in 2018. Liu and colleagues at Google Brain, trying to generate Wikipedia articles, dropped the Transformer's encoder and kept only a stack of masked self-attention layers {footcite:p}`liu2018generating`. OpenAI's GPT-1 used the same decoder-only design that June {footcite:p}`radford2018improving`, and GPT-2 followed in February 2019 {footcite:p}`radford2019language`. Every attention layer in GPT-2 is the causal self-attention you build in this lesson.
:::

:::{admonition} Applications
:class: tip

- **Large language models.** GPT-2 and nearly every modern generative chat model are decoder-only Transformers built from causal self-attention.
- **Protein design.** ProtGPT2 treats amino-acid sequences as text and generates novel protein sequences with a GPT-2-style causal model {footcite:p}`ferruz2022protgpt2`.
- **Music generation.** The Music Transformer generates long musical performances with masked self-attention {footcite:p}`huang2019music`.
- **Open-weight models at scale.** Meta's Llama 3 models, released in 2024, keep GPT-2's decoder-only design. The largest has 126 layers of causal self-attention with 128 heads each, and was trained with a context of up to 128K tokens {footcite:p}`llama2024herd`.
- **Chat assistants on a military network.** In June 2024 the Department of the Air Force opened NIPRGPT, an experimental generative-AI chatbot on its unclassified network, to Airmen, Guardians, and civilian staff {footcite:p}`daf2024niprgpt`. A chatbot of this kind writes its reply the way GPT-2 does: one token at a time, with each new token attending only to the tokens before it.
- **Operational logs.** A watch officer reviewing a stream of time-stamped reports can use only the reports received *so far*. Causal attention builds that rule into a model, so a model trained on historical logs cannot quietly learn from reports that would not yet exist at decision time.
:::

<br>

<hr width="100%" size="4" color="black">

## From Attention to Self-Attention

### The Intelligence Cell Analogy

Picture an intelligence cell where each analyst holds one report from a sequence of reports. Every analyst does three things.

1. **Asks a question (query).** "I hold a report about a convoy. Who has information about routes?"
2. **Advertises what they hold (key).** "My report is about bridge conditions on Route 7."
3. **Shares content if asked (value).** The useful details of the report.

Each analyst compares their question against everyone's advertisement, decides how much to listen to each colleague, and writes a summary that blends what they heard. Nobody is told in advance who is relevant; the relevance is computed from the content. When the queries, keys, and values all come from the *same* set of reports, this is self-attention.

### The Math

Let the input sequence be the matrix $X \in \mathbb{R}^{T \times C}$, one row $\mathbf{x}_t \in \mathbb{R}^{C}$ per token, where $T$ is the sequence length and $C$ is the embedding width. Self-attention computes queries, keys, and values from the same $X$ using three learned matrices {footcite:p}`vaswani2017attention`:

$$
Q = X W_Q, \qquad K = X W_K, \qquad V = X W_V, \qquad W_Q, W_K \in \mathbb{R}^{C \times d_k},\; W_V \in \mathbb{R}^{C \times d_v}.
$$

Row $t$ of $Q$ is the query $\mathbf{q}_t$ for token $t$, and likewise for $\mathbf{k}_t$ and $\mathbf{v}_t$. The attention output is the same scaled dot-product attention from Lesson 21:

$$
Y = \operatorname{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}\right) V, \qquad Y \in \mathbb{R}^{T \times d_v}.
$$

Written one row at a time, output $\mathbf{y}_t$ is a weighted average of value vectors:

$$
\mathbf{y}_t = \sum_{s=1}^{T} \alpha_{ts}\, \mathbf{v}_s,
\qquad
\alpha_{ts} = \frac{\exp\!\left(\mathbf{q}_t \cdot \mathbf{k}_s / \sqrt{d_k}\right)}{\sum_{j=1}^{T} \exp\!\left(\mathbf{q}_t \cdot \mathbf{k}_j / \sqrt{d_k}\right)}.
$$

The $T \times T$ matrix $A = [\alpha_{ts}]$ is the {term}`Attention Matrix`. Each row is non-negative and sums to 1, so each row is a probability distribution over the positions that token $t$ listens to.

:::{admonition} A Property to Remember: Self-Attention Ignores Order
:class: important

If you shuffle the rows of $X$, self-attention shuffles the rows of $Y$ the same way and changes nothing else. In other words, it is *permutation equivariant* {footcite:p}`lee2019set`. On its own, self-attention treats a sentence as a bag of tokens. Two things put order back in. The causal mask in this lesson fixes *who may look at whom*, and positional embeddings (Lesson 24) tell the model *where* each token sits.
:::

<br>

<hr width="100%" size="4" color="black">

## The Averaging Trick: Attention as Matrix Multiplication

### Communicating With the Past

Before we learn any weights, let us ask the simplest possible version of the question: *how can token $t$ collect information from tokens $1, \dots, t$?* The crudest answer is to average them:

$$
\mathbf{y}_t = \frac{1}{t} \sum_{s=1}^{t} \mathbf{x}_s.
$$

A loop over $t$ computes this, but GPUs are built for matrix multiplication. Notice that the average is a weighted sum with weights $1/t$ on the past and $0$ on the future. Collect those weights into a lower-triangular matrix $A$ and the whole computation becomes a single product, $Y = AX$:

$$
A = \begin{bmatrix}
1 & 0 & 0 & 0\\
\tfrac{1}{2} & \tfrac{1}{2} & 0 & 0\\
\tfrac{1}{3} & \tfrac{1}{3} & \tfrac{1}{3} & 0\\
\tfrac{1}{4} & \tfrac{1}{4} & \tfrac{1}{4} & \tfrac{1}{4}
\end{bmatrix}
\quad (T = 4).
$$

> **Example 22.1 - The Running Average as a Matrix Product**
>
> The transmission "contact north armor" from the {ref}`Watchtower Net <watchtower-net>` is embedded with the course embedding table ②:
> $\mathbf{x}_1 = [2, 1]$ (`contact`), $\mathbf{x}_2 = [1, 2]$ (`north`), $\mathbf{x}_3 = [2, -1]$ (`armor`). Dimension 1 is roughly *threat* and dimension 2 is roughly *place*.
>
> 1. Build $A$ for $T=3$: rows $[1, 0, 0]$, $[\tfrac12, \tfrac12, 0]$, $[\tfrac13, \tfrac13, \tfrac13]$.
> 2. Row 1: $\mathbf{y}_1 = 1\cdot[2,1] = [2, 1]$.
> 3. Row 2: $\mathbf{y}_2 = \tfrac12[2,1] + \tfrac12[1,2] = [1.5, 1.5]$.
> 4. Row 3: $\mathbf{y}_3 = \tfrac13([2,1] + [1,2] + [2,-1]) = \tfrac13[5, 2] = [1.667, 0.667]$.
>
> **Result:** $Y = AX = \begin{bmatrix} 2 & 1 \\ 1.5 & 1.5 \\ 1.667 & 0.667 \end{bmatrix}$. Each output row summarizes only the words received so far. At `north`, the average still carries half of `contact`'s threat, which is the information `north` needs to predict `armor`. But a fixed average gives every past word the same say, however relevant it is.

### From Fixed Weights to Learned Weights

Uniform averaging treats every past token as equally important, which is rarely true. The same matrix $A$ also comes out of a softmax:

1. Start with a score matrix $S$ of all zeros.
2. Set every *future* entry ($s > t$) to $-\infty$.
3. Apply softmax to each row. Since $e^{0} = 1$ and $e^{-\infty} = 0$, row $t$ becomes $t$ ones divided by $t$, which is the uniform average.

Self-attention simply replaces the zero scores with *data-dependent* scores $S = QK^\top/\sqrt{d_k}$. The mask and the softmax stay the same. The weights become learned, content-dependent affinities instead of a fixed $1/t$. This "masked softmax of scores, then multiply by values" pattern is the whole of causal self-attention.

<br>

<hr width="100%" size="4" color="black">

## Causal Masking

### Why a Language Model Must Not See the Future

GPT-2 is an {term}`Autoregressive Model`: it factors the probability of a text into next-token predictions using the chain rule of probability {footcite:p}`radford2019language`.

$$
P(x_1, \dots, x_T) = \prod_{t=1}^{T} P(x_t \mid x_1, \dots, x_{t-1}).
$$

During training we want to learn all $T$ of these conditionals from one sequence in one parallel pass. The output at position $t$ is trained to predict token $x_{t+1}$. If that output were allowed to attend to position $t+1$, the model could simply copy the answer. Training loss would collapse toward zero, and the model would be useless at generation time, when the future does not exist yet. This failure is called {term}`Information Leakage`.

The causal mask prevents it. Define the mask matrix

$$
M_{ts} =
\begin{cases}
0 & \text{if } s \le t \quad \text{(past or present: allowed)}\\
-\infty & \text{if } s > t \quad \text{(future: blocked)}
\end{cases}
$$

and compute

$$
\boxed{\;Y = \operatorname{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}} + M\right) V\;}
$$

This is the masked attention used in the Transformer decoder {footcite:p}`vaswani2017attention` and in every layer of GPT-2.

Training on all positions at once while feeding the *true* previous tokens as input is a parallel form of {term}`Teacher Forcing`, an idea that dates back to recurrent networks {footcite:p}`williams1989learning`. A recurrent network, however, still has to step through time. With a causal mask, one matrix multiplication produces all $T$ predictions together, and this parallelism is a major reason Transformers replaced RNNs.

### Why Mask *Before* the Softmax?

There are three tempting ways to block the future, and only one is correct.

| Approach | What happens | Correct? |
|---|---|---|
| Set future **scores** to $0$ | $e^{0} = 1$, so future tokens still get weight | ✗ Leaks |
| Set future **weights** to $0$ *after* softmax | Rows no longer sum to 1; outputs shrink | ✗ Wrong scale |
| Set future **scores** to $-\infty$ *before* softmax | $e^{-\infty}=0$, and the softmax renormalizes over the allowed positions | ✓ |

Because the diagonal ($s = t$) is never masked, every row has at least one finite score. A row therefore can never be all $-\infty$, which would produce $0/0 = \texttt{NaN}$.

### Proof That the Output Is Causal

**Claim.** In a causal self-attention layer, $\mathbf{y}_t$ depends only on $\mathbf{x}_1, \dots, \mathbf{x}_t$.

**Proof.** The vectors $\mathbf{q}_t$, $\mathbf{k}_s$, and $\mathbf{v}_s$ are each computed from a single row ($\mathbf{x}_t$ or $\mathbf{x}_s$). For $s > t$ the mask makes $\alpha_{ts} = e^{-\infty}/Z = 0$, so the future terms vanish from $\mathbf{y}_t = \sum_s \alpha_{ts}\mathbf{v}_s$. The remaining terms, and the normalizer $Z = \sum_{j \le t} \exp(\mathbf{q}_t\cdot\mathbf{k}_j/\sqrt{d_k})$, involve only $\mathbf{x}_1, \dots, \mathbf{x}_t$. $\blacksquare$

GPT-2 stacks 12 such layers. Every other operation in a block (LayerNorm, the MLP, and the residual addition) acts on each position separately. By induction on the layer index, the final output at position $t$ still depends only on tokens $1..t$. One leaky layer anywhere in the stack would break this guarantee for the whole model.

> **Example 22.2 - Causal Self-Attention by Hand**
>
> We run **head 1** of WT-GPT, the toy GPT-2 of the {ref}`Watchtower Net <watchtower-net>`, on "contact north armor". Head 1 has head size $d_k = 1$, so every query, key, and value is a single number and the scale is $\sqrt{1} = 1$. Its projections are
>
> $$W_Q = \begin{bmatrix} 0 \\ \tfrac12 \end{bmatrix}, \qquad W_K = W_V = \begin{bmatrix} 1 \\ 0 \end{bmatrix}.$$
>
> The query is half the *place* coordinate ("I am a sector word: was there a threat?"), and the key and value are the *threat* coordinate ("this is my threat level, and I will pass it on").
>
> **Step 1 - Project** (⑥a) each embedding from Example 22.1:
>
> | $t$ | word | $\mathbf{x}_t$ | $q_t$ | $k_t$ | $v_t$ |
> |---|---|---|---|---|---|
> | 1 | `contact` | $[2, 1]$ | $0.5$ | $2$ | $2$ |
> | 2 | `north` | $[1, 2]$ | $1$ | $1$ | $1$ |
> | 3 | `armor` | $[2, -1]$ | $-0.5$ | $2$ | $2$ |
>
> **Step 2 - Scores** (⑥c) $S_{ts} = q_t k_s$:
>
> $$S = \begin{bmatrix} 1 & 0.5 & 1 \\ 2 & 1 & 2 \\ -1 & -0.5 & -1 \end{bmatrix}$$
>
> Row 2 is `north` asking. Both `contact` and `armor` answer with a score of 2, but `armor` has not been said yet.
>
> **Step 3 - Mask** (⑥d): the upper triangle becomes $-\infty$.
>
> $$S + M = \begin{bmatrix} 1 & -\infty & -\infty \\ 2 & 1 & -\infty \\ -1 & -0.5 & -1 \end{bmatrix}$$
>
> **Step 4 - Row-wise softmax** (⑥e).
> * Row 1: one allowed entry, so $[1, 0, 0]$.
> * Row 2: $e^2, e^1 = 7.389, 2.718$, sum $10.107$, giving $[0.731, 0.269, 0]$.
> * Row 3: $e^{-1}, e^{-0.5}, e^{-1} = 0.368, 0.607, 0.368$, sum $1.343$, giving $[0.274, 0.452, 0.274]$.
>
> **Step 5 - Weighted sum of values** (⑥f).
> * $y_1 = 1 \cdot 2 = 2$
> * $y_2 = 0.731 \cdot 2 + 0.269 \cdot 1 = 1.731$
> * $y_3 = 0.274 \cdot 2 + 0.452 \cdot 1 + 0.274 \cdot 2 = 1.548$
>
> **Result:** $\mathbf{y} = [2,\ 1.731,\ 1.548]$. Unlike the uniform average of Example 22.1, `north` gives `contact` 73% of its attention, because the query–key match decided it was relevant.
>
> **Now change the first word.** Run the same head on "clear north over". `clear` $= [-2, 1]$ has key $-2$, so row 2 of the scores is $[-2, 1]$. The softmax gives $[0.047, 0.953]$, and
> $y_2 = 0.047 \cdot (-2) + 0.953 \cdot 1 = 0.858$.
>
> The same word, `north`, now has two different outputs, 1.731 after `contact` and 0.858 after `clear`. The bigram model of Lesson 11 gave $P(\texttt{armor} \mid \texttt{north}) = \tfrac34$ both times. Attention has looked back at how the report began, and the Watchtower log says that is what decides the next word.

> **Example 22.3 - What Leakage Looks Like**
>
> Repeat Example 22.2 on "contact north armor" but *forget the mask*. Row 2 of the scores is now $[2, 1, 2]$ with nothing blocked.
>
> * $e^2, e^1, e^2 = 7.389, 2.718, 7.389$, sum $17.496$
> * Weights: $[0.422, 0.155, 0.422]$
> * $y_2 = 0.422 \cdot 2 + 0.155 \cdot 1 + 0.422 \cdot 2 = 1.845$
>
> `north` now puts **42%** of its attention on `armor`, the very word it is being trained to predict. To see that the output really depends on the future, change the third word. On "contact north over" (`over` has key and value $1$), the unmasked row 2 becomes $[2, 1, 1]$, the weights $[0.576, 0.212, 0.212]$, and $y_2 = 1.576$. With the mask, $y_2 = 1.731$ for both transmissions, because the third word is never seen.
>
> **Result:** Without the mask, the output at position 2 changes when the word at position 3 changes. During training, position 2 is graded on predicting position 3, so the model has been handed the answer. In practice, a validation loss that is "too good to be true" is often the first sign of a missing or transposed mask.

<br>

<hr width="100%" size="4" color="black">

## Tensor Shapes and Cost

In code we process a batch of $B$ sequences at once, so $X$ becomes a tensor of shape `(B, T, C)`. One head with head size `hs` $= d_k = d_v$ flows as follows.

| Step | Operation | Shape |
|---|---|---|
| Input | `x` | `(B, T, C)` |
| Projections | `q, k, v = query(x), key(x), value(x)` | `(B, T, hs)` each |
| Scores | `q @ k.transpose(-2, -1) / sqrt(hs)` | `(B, T, T)` |
| Mask | `masked_fill(mask[:T, :T] == 0, -inf)` | `(B, T, T)` |
| Weights | `softmax(scores, dim=-1)` | `(B, T, T)` |
| Output | `weights @ v` | `(B, T, hs)` |

The softmax runs over the **last** dimension (`dim=-1`), the keys $s$, so that each query's row sums to 1. Using the wrong dimension is a silent bug: the code runs and the shapes are correct, but the columns sum to 1 instead of the rows, which mixes information from the future back into the past.

The score matrix has $T^2$ entries, so attention costs $O(T^2 d_k)$ time and $O(T^2)$ memory per head. Only $T(T+1)/2$ of those entries survive the mask.

> **Example 22.4 - Sizing the Attention Matrices in GPT-2**
>
> GPT-2 (124M) uses a context of $T = 1024$ tokens, 12 heads per layer, and 12 layers {footcite:p}`radford2019language`.
>
> 1. Entries per head: $T^2 = 1024^2 = 1{,}048{,}576$.
> 2. Unmasked entries: $T(T+1)/2 = 524{,}800$, which is about **50.05%**. Roughly half of the computed scores are thrown away.
> 3. Memory for one head's matrix in 32-bit floats: $1{,}048{,}576 \times 4$ bytes $= 4$ MiB.
> 4. All heads and layers for **one** sequence: $4 \text{ MiB} \times 12 \times 12 = 576$ MiB.
>
> **Result:** Storing every attention matrix for a batch of just 16 sequences would take about 9 GiB, before counting anything else. This cost is the reason for FlashAttention {footcite:p}`dao2022flashattention`, which never materializes the full matrix and skips the masked half. We study it in Lesson 34.

<br>

<hr width="100%" size="4" color="black">

## In Context: The GPT-2 Connection

:::{figure} ../../figures/gpt2_map/L22.svg
:class: dark-light
:name: map-l22
:width: 60%

This lesson on the GPT-2 course map ({ref}`introduced in Lesson 1 <course-map>`): panel C, causal self-attention ⑥. Today's parts are the scores ⑥c, the causal mask ⑥d, the softmax ⑥e, and the weighted sum ⑥f. Lesson 21 supplied the projections ⑥a; Lesson 23 adds the heads ⑥b, ⑥g and the output projection ⑥h.
:::

<!-- explorer:begin (generated by tools/export_explorer.py) -->
:::{admonition} Explore It
:class: tip

Open this lesson's parts in the interactive GPT-2 Explorer (a fork of Transformer Explainer{footcite:p}`cho2026transformer`). *GPT-2* runs the real 124M model on any text; *WT-GPT* runs the course's Watchtower Net model with the same numbers as the examples here.

* Masked Self Attention (⑥c ⑥d ⑥e): [GPT-2](https://thecodeheadmt.github.io/gpt2-explorer/?step=masked-self-attention) · <a href="https://thecodeheadmt.github.io/gpt2-explorer/wt-gpt?step=masked-self-attention&amp;ex=contact+north+armor">WT-GPT</a>
* Attention Output & Concatenation (⑥f ⑥b/⑥g ⑥h): [GPT-2](https://thecodeheadmt.github.io/gpt2-explorer/?step=output-concatenation) · <a href="https://thecodeheadmt.github.io/gpt2-explorer/wt-gpt?step=output-concatenation&amp;ex=contact+north+armor">WT-GPT</a>
:::
<!-- explorer:end -->

:::{admonition} GPT-2 Connection
:class: hint

**Where it lives.** Every one of GPT-2's 12 Transformer blocks ④ contains causal self-attention ⑥, right after its first LayerNorm ⑤. In GPT-2 (124M), $C = 768$, and attention is split into 12 heads of size $64$ (Lesson 23). The head you build today is one of those 144 heads.

**How OpenAI wrote the mask.** The original GPT-2 TensorFlow code builds a lower-triangular matrix `b` and applies it with `w = w*b - 1e10*(1-b)` before the softmax {footcite:p}`openai2019gpt2code`. This replaces future scores with $-10^{10}$, a large finite stand-in for $-\infty$ that has the same effect after exponentiation.

**What you will see when loading weights.** PyTorch ports store this triangle as a *buffer* named `attn.bias` of shape `(1, 1, 1024, 1024)` {footcite:p}`wolf2020transformers,karpathy2022nanogpt`. It is saved with the model but is not a learned parameter. When we load OpenAI's weights into our own model in Lesson 27, we will skip these mask buffers and copy only the learned weights.

**Generation.** At inference time GPT-2 generates one token at a time, and the newest token attends to all previous ones. The causal mask is what makes training (all positions in parallel) consistent with generation (one position at a time). Lesson 28 exploits this with a *KV cache*: past keys and values never change, so they are stored and reused instead of recomputed.
:::

<br>

<hr width="100%" size="4" color="black">

## Code: A Causal Self-Attention Head

The companion notebook {doc}`self_attention_causal_masking_nb` builds the following module step by step: three ways to compute the averaging trick, the worked examples, a leakage experiment, and a causality test. The finished head is added to the course package as `gpt2_from_scratch/attention.py`.

```python
class CausalSelfAttentionHead(nn.Module):
    def __init__(self, n_embd, head_size, block_size):
        super().__init__()
        self.query = nn.Linear(n_embd, head_size, bias=False)
        self.key   = nn.Linear(n_embd, head_size, bias=False)
        self.value = nn.Linear(n_embd, head_size, bias=False)
        # buffer, not parameter: saved with the model, never trained
        self.register_buffer("mask", torch.tril(torch.ones(block_size, block_size, dtype=torch.bool))
                                          .view(1, block_size, block_size))

    def forward(self, x):
        B, T, C = x.shape
        q, k, v = self.query(x), self.key(x), self.value(x)               # (B, T, hs)
        scores = q @ k.transpose(-2, -1) / math.sqrt(k.size(-1))           # (B, T, T)
        scores = scores.masked_fill(~self.mask[:, :T, :T], float("-inf"))  # block the future
        weights = F.softmax(scores, dim=-1)                                 # rows sum to 1
        return weights @ v                                                  # (B, T, hs)
```

:::{admonition} Common Pitfalls
:class: warning

* **Masking after the softmax.** The rows no longer sum to 1. Mask the *scores*, not the weights.
* **Using `triu` instead of `tril`.** This blocks the past and exposes the future, the exact opposite of what you want.
* **Forgetting to slice the mask.** The buffer is `block_size × block_size`. For a shorter input you must use `mask[:T, :T]`.
* **Softmax over the wrong dimension.** It must be `dim=-1` (over keys).
* **Testing only shapes.** A leaky model has correct shapes. Test *behavior*: change a future token and assert that earlier outputs do not change (see the notebook and `tests/test_attention.py`).
:::

<br>

<hr width="100%" size="4" color="black">

## Summary

* **Self-attention** computes queries, keys, and values from the *same* sequence, so every token gathers context from the others.
* Averaging over the past is the matrix product $Y = AX$ with a lower-triangular $A$. Causal self-attention replaces the fixed $1/t$ weights with learned weights $\operatorname{softmax}(QK^\top/\sqrt{d_k} + M)$.
* The **causal mask** adds $-\infty$ to future scores *before* the softmax. This zeroes their weights and renormalizes over the past.
* Masking lets a single forward pass train all $T$ next-token predictions in parallel without **information leakage**. Because every other GPT-2 operation is position-wise, causality holds through all 12 layers.
* Attention costs $O(T^2)$ memory per head. For GPT-2 that is 576 MiB of scores per sequence if stored naively, which motivates FlashAttention.

**Key terms:** {term}`Self-Attention`, {term}`Causal Mask`, {term}`Attention Matrix`, {term}`Autoregressive Model`, {term}`Information Leakage`, {term}`Teacher Forcing`, {term}`Decoder-Only Transformer`

**Practice:** {doc}`../../exercises/L22` · **Notation:** {ref}`notation-l22`

## References

:::{footbibliography}
:::
