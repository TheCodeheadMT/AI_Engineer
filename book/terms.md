# AI Engineering Terminology

This glossary defines the terms introduced across the lessons. Each entry notes the lesson that introduces it.

```{glossary}
Attention Matrix
    (L22) The $T \times T$ matrix of attention weights $\alpha_{ts}$ produced by the softmax in an attention layer. Row $t$ is a probability distribution over the positions that token $t$ draws information from.

Autoregressive Model
    (L01) A model that factors the probability of a sequence into a product of next-token conditionals, $P(x_1,\dots,x_T)=\prod_t P(x_t \mid x_{<t})$, and generates one token at a time by feeding each output back in as input. GPT-2 is autoregressive.

Causal Mask
    (L22) A lower-triangular mask that adds $-\infty$ to the attention scores of future positions ($s > t$) before the softmax. This gives those positions zero weight, so each output depends only on the current and earlier tokens.

Chain Rule of Probability
    (L01) The identity $P(x_1,\dots,x_T)=\prod_t P(x_t \mid x_{<t})$, which writes the probability of a whole sequence as a product of next-token probabilities.

Context
    (L01) The tokens a language model has already seen when it predicts the next one. GPT-2's context holds up to 1,024 tokens.

Corpus
    (L01) The body of text a language model learns from. The Watchtower log is the course's six-transmission corpus; GPT-2's was WebText, about 40 GB of web pages.

Decoder-Only Transformer
    (L22) A Transformer built from a stack of causal self-attention blocks with no separate encoder. It is trained as a language model to predict the next token. GPT-1, GPT-2, and most modern LLMs use this design.

Greedy Decoding
    (L01) Generating text by always choosing the most probable next token. It gives the same output every time for the same context.

Information Leakage
    (L22) A training bug in which a model can see the very data it is supposed to predict, for example a language model attending to future tokens. It produces unrealistically low training or validation loss and a model that fails at generation time.

Language Model
    (L01) A model that assigns a probability to every sequence of tokens. In practice it does this by predicting a probability distribution over the next token given the tokens so far.

Markov Assumption
    (L01) The approximation that the next token depends only on the last $k$ tokens, $P(x_t \mid x_{<t}) \approx P(x_t \mid x_{t-k},\dots,x_{t-1})$. With $k=1$ it gives a bigram model.

Next-Token Prediction
    (L01) The task of giving a probability to every token in the vocabulary as the continuation of a context. It is the whole training objective of GPT-2.

Sampling
    (L01) Generating text by drawing each next token at random with the probabilities the model gives it, so the output can differ from run to run.

Self-Attention
    (L22) Attention in which the queries, keys, and values are all computed from the same sequence, so every token gathers information from the other tokens of that sequence.

Teacher Forcing
    (L22) Training a sequence model by feeding it the true previous tokens, rather than its own predictions, as input when predicting each next token. With a causal mask, a Transformer applies teacher forcing to every position of a sequence in one parallel pass.

Token
    (L01) One unit of text from a fixed vocabulary, identified by an integer id. GPT-2 has 50,257 tokens, mostly words and pieces of words; the Watchtower Net has seven.
```
