# Notation Reference

Notation is kept consistent across the course. Vectors are bold lowercase ($\mathbf{x}$), matrices are uppercase ($X$), and tensor shapes are written in code font, for example `(B, T, C)`.

## Course-Wide Shape Conventions

| Symbol | Code | Meaning | GPT-2 (124M) value |
| --- | --- | --- | --- |
| $B$ | `B` | Batch size: sequences processed together | varies |
| $T$ | `T` | Sequence length (time steps / tokens) | up to 1024 (`block_size`) |
| $C$ | `C`, `n_embd` | Embedding width | 768 |
| $d_k$ | `hs`, `head_size` | Query/key size of one attention head | 64 |
| $V$ | `vocab_size` | Number of tokens in the vocabulary | 50,257 |

## The GPT-2 Course Map

Every chapter refers to the course map introduced in {ref}`course-map`. Components keep the same number everywhere: ① tokenizer, ② token embedding, ③ position embedding, ④ Transformer block, ⑤ LayerNorm, ⑥ causal self-attention (parts ⑥a–⑥h), ⑦ MLP (parts ⑦a–⑦c), ⑧ residual stream, ⑨ LM head, ⑩ softmax, ⑪ next-token objective, ⑫ training loop. Blue boxes have learned weights, white boxes are fixed operations, yellow boxes are LayerNorm, and the green line is the residual stream.

:::{figure} figures/gpt2_map/gpt2_map.svg
:class: dark-light
:width: 100%

The GPT-2 course map.
:::

(notation-l01)=
## L01: From Shannon to GPT-2: What Is a Language Model?

| Notation | Definition |
| --- | --- |
| $x_1, \dots, x_T$ | A sequence of $T$ tokens; $x_t$ is the token at position $t$ |
| $x_{<t}$ | The context before position $t$: $x_1, \dots, x_{t-1}$ |
| $V$ | Vocabulary size: 7 in the Watchtower Net, 50,257 in GPT-2 |
| $P(x_1, \dots, x_T)$ | Probability the language model gives the whole sequence |
| $P(x_t \mid x_{<t})$ | Next-token distribution: one probability per vocabulary token, summing to 1 |
| $\prod_{t=1}^{T} P(x_t \mid x_{<t})$ | Chain rule: the sequence probability as a product of next-token probabilities |
| $P(x_t \mid x_{t-k}, \dots, x_{t-1})$ | Markov ($k$-token) approximation; $k = 1$ is a bigram model |
| $u \sim \mathcal{U}(0, 1)$ | Uniform random draw used to sample a token by the inverse CDF |
| `<eot>` | End-of-transmission token, the Watchtower Net's `<|endoftext|>` |

(notation-l02)=
## L02: Linear Algebra I: Vectors, Dot Products, and Similarity

| Notation | Definition |
| --- | --- |
| $\mathbf{a} = [a_1, \dots, a_C]$ | A vector with $C$ entries (bold lower case); $a_i$ is entry $i$ |
| $C$ | Embedding width: 2 in WT-GPT, 768 in GPT-2 |
| $\mathbf{e}_w$ | The embedding of token $w$, a row of the embedding table |
| $\mathbf{a} + \mathbf{b}$, $c\,\mathbf{a}$ | Vector sum (entry by entry) and scalar multiple |
| $\lVert \mathbf{a} \rVert$ | Norm (length): $\sqrt{\sum_i a_i^2}$ |
| $\mathbf{a} \cdot \mathbf{b}$ | Dot product: $\sum_i a_i b_i = \lVert \mathbf{a} \rVert \lVert \mathbf{b} \rVert \cos\theta$ |
| $\theta$ | The angle between two vectors |
| $\cos(\mathbf{a}, \mathbf{b})$ | Cosine similarity: $\mathbf{a} \cdot \mathbf{b} / (\lVert \mathbf{a} \rVert \lVert \mathbf{b} \rVert)$ |
| $\operatorname{proj}_{\mathbf{u}} \mathbf{a}$ | Projection of $\mathbf{a}$ onto $\mathbf{u}$: $(\mathbf{a} \cdot \mathbf{u} / \mathbf{u} \cdot \mathbf{u})\, \mathbf{u}$ |
| `wte`, `wpe` | GPT-2's token embedding ② $(50{,}257 \times 768)$ and position embedding ③ $(1024 \times 768)$ |
| `a @ b` | Dot product of two vectors in NumPy and PyTorch |

(notation-l03)=
## L03: Linear Algebra II: Matrices, Tensors, and Shapes

| Notation | Definition |
| --- | --- |
| $A \in \mathbb{R}^{m \times n}$ | A matrix with $m$ rows and $n$ columns (upper case); $A_{ij}$ is the entry in row $i$, column $j$ |
| $A\mathbf{x}$ | Matrix–vector product: entry $i$ is row $i$ of $A$ dotted with $\mathbf{x}$; $(m \times n)(n) \to (m)$ |
| $AB$ | Matrix product: $(AB)_{ij} = \sum_k A_{ik} B_{kj}$; $(m \times n)(n \times p) \to (m \times p)$ |
| $A^\top$ | Transpose: $(A^\top)_{ij} = A_{ji}$; $(AB)^\top = B^\top A^\top$ |
| $X \in \mathbb{R}^{T \times C}$ | A sequence as a matrix: one row per token |
| `(B, T, C)` | Shape of a batch: $B$ sequences, $T$ tokens each, $C$ numbers per token |
| $R$, $D$, $W$ | The Watchtower quarter turn, stretch, and head 1's $2 \times 3$ query–key–value matrix (Examples 3.1–3.2) |
| $\mathbf{x}W + \mathbf{b}$ | A linear layer with weight matrix $W$ and bias $\mathbf{b}$ |
| `A @ B`, `A.T` | Matrix (or batched) product and transpose in NumPy and PyTorch |
| `"btc,cd->btd"` | Einsum string: the letter missing from the output (`c`) is summed |

(notation-l22)=
## L22: Self-Attention and Causal Masking

| Notation | Definition |
| --- | --- |
| $X \in \mathbb{R}^{T \times C}$ | Input sequence; row $\mathbf{x}_t$ is the embedding of token $t$ |
| $W_Q, W_K \in \mathbb{R}^{C \times d_k}$, $W_V \in \mathbb{R}^{C \times d_v}$ | Learned query, key, and value projection matrices |
| $Q = XW_Q,\; K = XW_K,\; V = XW_V$ | Queries, keys, and values, all computed from the same $X$ (self-attention) |
| $\mathbf{q}_t, \mathbf{k}_s, \mathbf{v}_s$ | Query of position $t$; key and value of position $s$ |
| $S = QK^\top / \sqrt{d_k}$ | Scaled score matrix, $T \times T$ |
| $M$ | Causal mask: $M_{ts} = 0$ if $s \le t$, $-\infty$ if $s > t$ |
| $A = \operatorname{softmax}(S + M)$ | Attention matrix; entry $\alpha_{ts}$ is how much position $t$ attends to $s$ |
| $Y = AV$ | Output; $\mathbf{y}_t = \sum_{s \le t} \alpha_{ts}\mathbf{v}_s$ |
| $T(T+1)/2$ | Number of unmasked entries in a causal attention matrix |
