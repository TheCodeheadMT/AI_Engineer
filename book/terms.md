# AI Engineering Terminology

This glossary defines the terms introduced across the lessons. Each entry notes the lesson that introduces it.

```{glossary}
Attention Matrix
    (L22) The $T \times T$ matrix of attention weights $\alpha_{ts}$ produced by the softmax in an attention layer. Row $t$ is a probability distribution over the positions that token $t$ draws information from.

Autoregressive Model
    (L01) A model that factors the probability of a sequence into a product of next-token conditionals, $P(x_1,\dots,x_T)=\prod_t P(x_t \mid x_{<t})$, and generates one token at a time by feeding each output back in as input. GPT-2 is autoregressive.

Broadcasting
    (L03) The rule NumPy and PyTorch use to combine tensors of different shapes entry by entry. Shapes are compared from the right; two sizes fit if they are equal or one is 1, and a size of 1 is repeated to match.

Causal Mask
    (L22) A lower-triangular mask that adds $-\infty$ to the attention scores of future positions ($s > t$) before the softmax. This gives those positions zero weight, so each output depends only on the current and earlier tokens.

Chain Rule of Probability
    (L01) The identity $P(x_1,\dots,x_T)=\prod_t P(x_t \mid x_{<t})$, which writes the probability of a whole sequence as a product of next-token probabilities.

Context
    (L01) The tokens a language model has already seen when it predicts the next one. GPT-2's context holds up to 1,024 tokens.

Corpus
    (L01) The body of text a language model learns from. The Watchtower log is the course's six-transmission corpus; GPT-2's was WebText, about 40 GB of web pages.

Cosine Similarity
    (L02) The dot product of two vectors divided by both of their lengths, $\mathbf{a}\cdot\mathbf{b} / (\lVert\mathbf{a}\rVert\,\lVert\mathbf{b}\rVert)$. It is the cosine of the angle between them: 1 for the same direction, 0 for a right angle, $-1$ for opposite directions.

Decoder-Only Transformer
    (L22) A Transformer built from a stack of causal self-attention blocks with no separate encoder. It is trained as a language model to predict the next token. GPT-1, GPT-2, and most modern LLMs use this design.

Dot Product
    (L02) The sum of the products of matching entries of two vectors, $\mathbf{a}\cdot\mathbf{b} = \sum_i a_i b_i$, equal to $\lVert\mathbf{a}\rVert\,\lVert\mathbf{b}\rVert\cos\theta$. Every attention score and every next-token logit in GPT-2 is a dot product.

Einsum
    (L03) A notation, and a NumPy and PyTorch function, that names every axis of a product with a letter, as in `"btc,cd->btd"`. A letter that appears in the inputs but not in the output is summed over.

Embedding
    (L02) The vector a model uses in place of a token, read from a learned table with one row per token. GPT-2's token embedding `wte` has 50,257 rows of 768 numbers; WT-GPT's has 7 rows of 2.

Greedy Decoding
    (L01) Generating text by always choosing the most probable next token. It gives the same output every time for the same context.

Information Leakage
    (L22) A training bug in which a model can see the very data it is supposed to predict, for example a language model attending to future tokens. It produces unrealistically low training or validation loss and a model that fails at generation time.

Language Model
    (L01) A model that assigns a probability to every sequence of tokens. In practice it does this by predicting a probability distribution over the next token given the tokens so far.

Linear Layer
    (L03) A layer that maps each token's vector $\mathbf{x}$ to $\mathbf{x}W + \mathbf{b}$ with a learned weight matrix $W$ and bias $\mathbf{b}$. GPT-2's Q, K, V projection, attention output projection, the MLP's expand and project layers, and the LM head are linear layers.

Linear Map
    (L03) A function that sends sums to sums and multiples to multiples, $f(\mathbf{x} + \mathbf{y}) = f(\mathbf{x}) + f(\mathbf{y})$ and $f(c\,\mathbf{x}) = c\,f(\mathbf{x})$. Every matrix defines one, $\mathbf{x} \mapsto A\mathbf{x}$.

Markov Assumption
    (L01) The approximation that the next token depends only on the last $k$ tokens, $P(x_t \mid x_{<t}) \approx P(x_t \mid x_{t-k},\dots,x_{t-1})$. With $k=1$ it gives a bigram model.

Matrix
    (L03) A rectangular table of numbers with $m$ rows and $n$ columns, shape $m \times n$. GPT-2's weights and its embedding table are matrices.

Matrix Multiplication
    (L03) The product $AB$ of an $m \times n$ and an $n \times p$ matrix: the $m \times p$ matrix whose entry $(i, j)$ is row $i$ of $A$ dotted with column $j$ of $B$. The inner sizes must match, and the order matters.

Next-Token Prediction
    (L01) The task of giving a probability to every token in the vocabulary as the continuation of a context. It is the whole training objective of GPT-2.

Norm
    (L02) The length of a vector, $\lVert\mathbf{a}\rVert = \sqrt{\sum_i a_i^2}$. Every Watchtower embedding has norm $\sqrt5$.

Orthogonal
    (L02) At right angles. Two vectors are orthogonal when their dot product is zero, as `contact` and `south` are in the Watchtower table.

Projection
    (L02) The part of a vector $\mathbf{a}$ that points along another vector $\mathbf{u}$, $(\mathbf{a}\cdot\mathbf{u} / \mathbf{u}\cdot\mathbf{u})\,\mathbf{u}$. What remains of $\mathbf{a}$ is orthogonal to $\mathbf{u}$.

Sampling
    (L01) Generating text by drawing each next token at random with the probabilities the model gives it, so the output can differ from run to run.

Self-Attention
    (L22) Attention in which the queries, keys, and values are all computed from the same sequence, so every token gathers information from the other tokens of that sequence.

Shape
    (L03) The list of a tensor's axis sizes, such as `(B, T, C)`. The number of entries in the shape is the tensor's rank.

Teacher Forcing
    (L22) Training a sequence model by feeding it the true previous tokens, rather than its own predictions, as input when predicting each next token. With a causal mask, a Transformer applies teacher forcing to every position of a sequence in one parallel pass.

Tensor
    (L03) An array of numbers with any number of axes: a number (rank 0), a vector (rank 1), a matrix (rank 2), or more, such as GPT-2's `(B, T, C)` activations.

Token
    (L01) One unit of text from a fixed vocabulary, identified by an integer id. GPT-2 has 50,257 tokens, mostly words and pieces of words; the Watchtower Net has seven.

Transpose
    (L03) The matrix $A^\top$ obtained by turning rows into columns, $(A^\top)_{ij} = A_{ji}$. For a product, $(AB)^\top = B^\top A^\top$.

Unit Vector
    (L02) A vector of length 1. Dividing a nonzero vector by its norm gives the unit vector in the same direction.

Vector
    (L02) An ordered list of numbers, $\mathbf{a} = [a_1, \dots, a_C]$, which can be drawn as an arrow from the origin in $C$-dimensional space.
```
