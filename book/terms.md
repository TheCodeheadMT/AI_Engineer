# AI Engineering Terminology

This glossary defines the terms introduced across the lessons. Each entry notes the lesson that introduces it.

```{glossary}
Attention Matrix
    (L22) The $T \times T$ matrix of attention weights $\alpha_{ts}$ produced by the softmax in an attention layer. Row $t$ is a probability distribution over the positions that token $t$ draws information from.

Autoregressive Model
    (L22) A model that factors the probability of a sequence into a product of next-token conditionals, $P(x_1,\dots,x_T)=\prod_t P(x_t \mid x_{<t})$, and generates one token at a time by feeding each output back in as input. GPT-2 is autoregressive.

Causal Mask
    (L22) A lower-triangular mask that adds $-\infty$ to the attention scores of future positions ($s > t$) before the softmax. This gives those positions zero weight, so each output depends only on the current and earlier tokens.

Decoder-Only Transformer
    (L22) A Transformer built from a stack of causal self-attention blocks with no separate encoder. It is trained as a language model to predict the next token. GPT-1, GPT-2, and most modern LLMs use this design.

Information Leakage
    (L22) A training bug in which a model can see the very data it is supposed to predict, for example a language model attending to future tokens. It produces unrealistically low training or validation loss and a model that fails at generation time.

Self-Attention
    (L22) Attention in which the queries, keys, and values are all computed from the same sequence, so every token gathers information from the other tokens of that sequence.

Teacher Forcing
    (L22) Training a sequence model by feeding it the true previous tokens, rather than its own predictions, as input when predicting each next token. With a causal mask, a Transformer applies teacher forcing to every position of a sequence in one parallel pass.
```
