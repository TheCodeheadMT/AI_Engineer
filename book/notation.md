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
