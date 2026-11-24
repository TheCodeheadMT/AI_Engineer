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
