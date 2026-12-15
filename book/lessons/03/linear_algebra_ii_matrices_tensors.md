(lesson-03)=
# ☑️ L03: Linear Algebra II: Matrices, Tensors, and Shapes

Lesson 2 took one dot product at a time. GPT-2 never does that. It stacks the vectors of a whole batch of text into one block of numbers and multiplies the block by a weight matrix in a single step, and it does this several times in every layer. Most of the arithmetic in the model, and most of the 124 million numbers it learns, sit in those weight matrices. This lesson covers the matrix product, the transpose, tensors with three axes, and the shape rules that say which products are allowed. We use the {ref}`Watchtower Net <watchtower-net>` to compute every product by hand, then trace the shape `(B, T, C)` through all of GPT-2.

:::{admonition} Lesson Objectives
:class: note

* Compute matrix–vector and matrix–matrix products by hand, check that the shapes fit, and read a matrix as a linear map.
* Transpose a matrix, and use the transpose to write a whole table of dot products, such as $XX^\top$ or $QK^\top$, as one product.
* Give the rank and shape of a tensor, stack a batch of transmissions into a `(B, T, C)` tensor, and predict the shapes produced by batched products and broadcasting.
* Write matrix products in einsum notation and count the multiply–adds a product costs.
* Locate the linear layers ⑥a, ⑥h, ⑦a, ⑦c and ⑨ on the course map, trace `(B, T, C)` through GPT-2 from token ids to logits, and count the parameters of a linear layer.
:::

<br>

<hr width="100%" size="4" color="black">

## Why This Matters

:::{admonition} Background: From Cayley's Memoir to GPT-2's Weights, 1858 to 2019
:class: seealso

On 14 January 1858 the Royal Society in London heard a paper by Arthur Cayley, "A Memoir on the Theory of Matrices". Cayley started from notation. A set of linear equations such as $X = ax + by + cz$ repeats the letters $x, y, z$ in every line, so he wrote only the square of coefficients and treated that square, the matrix, as a single quantity. He then asked what happens when one set of linear functions is fed into another, and wrote down "the rule for the multiplication or composition of two matrices". He also noticed that the order matters: "the operation is not a commutative one" {footcite:p}`cayley1858memoir`.

The rule costs a lot of arithmetic. Multiplying two $n \times n$ matrices the usual way takes $n^3$ multiplications. In 1969 Volker Strassen, a German mathematician, published a three-page paper showing that this is not the best possible. He multiplied two $2 \times 2$ matrices with 7 multiplications instead of 8, applied the trick to blocks of blocks, and brought the cost for large matrices down to fewer than $4.7\,n^{\log_2 7} \approx 4.7\,n^{2.81}$ operations {footcite:p}`strassen1969gaussian`.

In 2012 Alex Krizhevsky, Ilya Sutskever and Geoffrey Hinton at the University of Toronto trained a neural network to label photographs. It took between five and six days on two GTX 580 graphics processors (GPUs), and they wrote that the size of the network was limited mainly by the memory on the GPUs {footcite:p}`krizhevsky2012imagenet`. The entries of a matrix product do not depend on each other, so a processor with many arithmetic units can compute many of them at the same time.

GPT-2, released in February 2019, is built almost entirely from such products. OpenAI's code stores each linear layer's weights as a matrix and applies the layer by multiplying the whole batch of token vectors by it {footcite:p}`openai2019gpt2code,radford2019language`. Libraries such as NumPy and PyTorch let a programmer write that product as one line on arrays of any number of axes {footcite:p}`harris2020array,paszke2019pytorch`.
:::

:::{admonition} Applications
:class: tip

- **Cheaper products.** On 14 May 2025 Google DeepMind reported that its AlphaEvolve system had found a way to multiply two $4 \times 4$ complex-valued matrices with 48 scalar multiplications, one fewer than Strassen's 1969 method gives. The same system found a better way to split a large matrix product into smaller pieces inside Gemini, which sped up that kernel by 23% and cut Gemini's training time by 1% {footcite:p}`deepmind2025alphaevolve`. The first result counts multiplications, as Strassen did; Example 3.5 counts the same kind of work.
- **The fastest computer, as of November 2024.** On 18 November 2024 the National Nuclear Security Administration and Lawrence Livermore National Laboratory announced a record for El Capitan. It ran the High Performance Linpack benchmark at 1.742 exaFLOPS, about $1.7 \times 10^{18}$ floating-point operations per second. That benchmark solves a large random system of linear equations, and Strassen's 1969 paper showed that solving such a system costs no more, up to a constant factor, than multiplying matrices {footcite:p}`strassen1969gaussian`. A FLOP is one floating-point operation, and a multiply–add of Example 3.5 is two of them. The machine supports the stockpile stewardship mission: checking the safety and reliability of U.S. nuclear weapons without explosive testing {footcite:p}`nnsa2024elcapitan`.
:::

<br>

<hr width="100%" size="4" color="black">

## Matrices and Matrix–Vector Products

A {term}`Matrix` is a rectangular table of numbers. A matrix with $m$ rows and $n$ columns has shape $m \times n$, and $A_{ij}$ is the entry in row $i$, column $j$ {footcite:p}`strang2023introduction`. Lesson 2's embedding table is a matrix: $E$ has one row per word, so its shape is $7 \times 2$.

A matrix times a vector gives a vector. Each entry of the result is the dot product of one row of the matrix with the vector {footcite:p}`strang2023introduction`:

$$
A\mathbf{x} = \begin{bmatrix} \text{row}_1 \cdot \mathbf{x} \\ \vdots \\ \text{row}_m \cdot \mathbf{x} \end{bmatrix}, \qquad (m \times n)\,(n) \to (m).
$$

The vector needs as many entries as the matrix has columns. Read by columns instead, $A\mathbf{x} = x_1\,(\text{column } 1) + \cdots + x_n\,(\text{column } n)$: the result is a mix of the columns, weighted by the entries of $\mathbf{x}$. Both readings give the same numbers.

A matrix is a {term}`Linear Map`: it sends sums to sums and multiples to multiples, $A(\mathbf{x} + \mathbf{y}) = A\mathbf{x} + A\mathbf{y}$ and $A(c\,\mathbf{x}) = c\,A\mathbf{x}$ {footcite:p}`deisenroth2020mathematics`. In two dimensions you can watch it act on the plane.

> **Example 3.1 - A Quarter Turn of the Watchtower Table**
>
> Let
>
> $$R = \begin{bmatrix} 0 & -1 \\ 1 & 0 \end{bmatrix}.$$
>
> 1. **Row view.** $R\,\mathbf{e}_{\texttt{contact}} = [\,0 \cdot 2 + (-1) \cdot 1,\; 1 \cdot 2 + 0 \cdot 1\,] = [-1, 2]$, which is $\mathbf{e}_{\texttt{south}}$.
> 2. **Column view.** The same product is $2\,[0, 1] + 1\,[-1, 0] = [-1, 2]$.
> 3. **The whole table.** $R$ sends `north` to `clear`, `armor` to `north`, `over` to `contact`, `clear` to `<eot>` and `<eot>` to `armor`. It turns every arrow a quarter turn counter-clockwise and keeps every length at $\sqrt5$. Only `south` lands on a point no word owns, $[-2, -1]$.
> 4. **A tall matrix.** $E\,\mathbf{e}_{\texttt{contact}}$ has shape $(7 \times 2)(2) \to (7)$, and its entries are $[5, -3, 4, 0, 3, 0, -4]$: the seven dot products of Example 2.2, in one product.
>
> **Result:** A matrix–vector product is a stack of dot products. A $2 \times 2$ matrix maps the plane to itself, here by turning it; a $7 \times 2$ matrix maps one 2-number vector to seven numbers.

<br>

<hr width="100%" size="4" color="black">

## Matrix Multiplication

{term}`Matrix Multiplication` extends the same rule to many vectors at once. If $A$ is $m \times n$ and $B$ is $n \times p$, then $AB$ is $m \times p$, and its entry in row $i$, column $j$ is row $i$ of $A$ dotted with column $j$ of $B$ {footcite:p}`strang2023introduction`:

$$
(AB)_{ij} = \sum_{k=1}^{n} A_{ik} B_{kj}, \qquad (m \times n)(n \times p) \to (m \times p).
$$

The two inner sizes must match, and they disappear from the result. The outer sizes become the shape of the answer. As Cayley noticed, the order matters: $AB$ and $BA$ are usually different, and often only one of them is defined at all. The product is associative, $(AB)C = A(BC)$, so a chain of products can be grouped either way {footcite:p}`cayley1858memoir`.

Applying $B$ and then $A$ to a vector is the same as applying the single matrix $AB$: $A(B\mathbf{x}) = (AB)\mathbf{x}$. This is Cayley's composition, and it is why a product of matrices is still a linear map.

> **Example 3.2 - Head 1's Three Weights in One Matrix**
>
> Write the transmission `contact north armor` as a matrix $X$ with one row per word, shape $T \times C = 3 \times 2$. In Lesson 2, head 1 had a query weight $[0, \tfrac12]$ and a key weight $[1, 0]$. Lesson 22 adds a value weight, also $[1, 0]$. Stand the three side by side as the columns of one $2 \times 3$ matrix.
>
> $$X = \begin{bmatrix} 2 & 1 \\ 1 & 2 \\ 2 & -1 \end{bmatrix}, \qquad W = \begin{bmatrix} 0 & 1 & 1 \\ \tfrac12 & 0 & 0 \end{bmatrix}.$$
>
> 1. **Shapes.** $(3 \times 2)(2 \times 3) \to (3 \times 3)$. The inner 2s match.
> 2. **One entry.** Row 1 of $X$ dotted with column 1 of $W$: $2 \cdot 0 + 1 \cdot \tfrac12 = 0.5$, the query of `contact`.
> 3. **All nine.**
>
> $$XW = \begin{bmatrix} 0.5 & 2 & 2 \\ 1 & 1 & 1 \\ -0.5 & 2 & 2 \end{bmatrix}.$$
>
> Column 1 holds the three queries, column 2 the keys, column 3 the values.
> 4. **Order matters.** With the stretch $D = \begin{bmatrix} 2 & 0 \\ 0 & 1 \end{bmatrix}$, which doubles the threat coordinate, $RD = \begin{bmatrix} 0 & -1 \\ 2 & 0 \end{bmatrix}$ but $DR = \begin{bmatrix} 0 & -2 \\ 1 & 0 \end{bmatrix}$. Applied to `contact`, stretch-then-turn gives $RD\,[2, 1] = [-1, 4]$ and turn-then-stretch gives $DR\,[2, 1] = [-2, 2]$.
> 5. **A product that does not fit.** $XX$ is $(3 \times 2)(3 \times 2)$: the inner sizes are 2 and 3, so it is not defined.
>
> **Result:** One product computes all nine numbers of step 3, which head 1 needs for every word. GPT-2 does the same: one weight matrix, `c_attn`, produces the queries, keys and values of every head at once (Example 3.6).

<br>

<hr width="100%" size="4" color="black">

## The Transpose

The {term}`Transpose` $A^\top$ turns rows into columns: $(A^\top)_{ij} = A_{ji}$, so an $m \times n$ matrix becomes $n \times m$ {footcite:p}`strang2023introduction`. Transposing a product reverses the order:

$$
(AB)^\top = B^\top A^\top .
$$

The transpose is how you line up rows against rows. In $XY^\top$ the columns of $Y^\top$ are the rows of $Y$, so entry $(i, j)$ is row $i$ of $X$ dotted with row $j$ of $Y$. One product gives the dot product of every pair of rows. When $Y = X$, the result $XX^\top$ is symmetric, because $\mathbf{a} \cdot \mathbf{b} = \mathbf{b} \cdot \mathbf{a}$.

> **Example 3.3 - Every Dot Product, and Head 1's Scores**
>
> Use $X$ from Example 3.2 (`contact north armor`).
>
> 1. **Transpose.** $X^\top = \begin{bmatrix} 2 & 1 & 2 \\ 1 & 2 & -1 \end{bmatrix}$, shape $2 \times 3$.
> 2. **Every pair.** $(3 \times 2)(2 \times 3) \to (3 \times 3)$:
>
> $$XX^\top = \begin{bmatrix} 5 & 4 & 3 \\ 4 & 5 & 0 \\ 3 & 0 & 5 \end{bmatrix}.$$
>
> The diagonal is each word's squared length, 5. The $0$ says `north` and `armor` are orthogonal, as Lesson 2's section on orthogonality noted.
> 3. **Scores.** Take the query column $\mathbf{q} = [0.5, 1, -0.5]^\top$ and the key column $\mathbf{k} = [2, 1, 2]^\top$ from Example 3.2. Each is $3 \times 1$. Then $\mathbf{q}\mathbf{k}^\top$ is $(3 \times 1)(1 \times 3) \to (3 \times 3)$:
>
> $$S = \mathbf{q}\mathbf{k}^\top = \begin{bmatrix} 1 & 0.5 & 1 \\ 2 & 1 & 2 \\ -1 & -0.5 & -1 \end{bmatrix}.$$
>
> Row 2 is `north` asking about each word: it scores `contact` 2, as in Example 2.5. This is the score matrix of Lesson 22.
> 4. **Reversed order.** $(XW)^\top$ and $W^\top X^\top$ are the same $3 \times 3$ matrix. Writing $X^\top W^\top$ instead is $(2 \times 3)(3 \times 2)$, which fits but gives a $2 \times 2$ matrix that means something else.
>
> **Result:** $XX^\top$ and $\mathbf{q}\mathbf{k}^\top$ are tables of dot products. Attention computes $QK^\top$ for every head in every layer.

<br>

<hr width="100%" size="4" color="black">

## Tensors, Batches and Broadcasting

A {term}`Tensor` is an array of numbers with any number of axes. Its rank is the number of axes, and its {term}`Shape` lists the size of each axis {footcite:p}`harris2020array,paszke2019pytorch`. A single number has rank 0, a vector rank 1, a matrix rank 2. (This "rank" counts axes. It is not the rank of a matrix that a linear algebra book defines.)

GPT-2 reads a batch of $B$ sequences of $T$ tokens each, and every token is a vector of $C$ numbers. Stacking them gives a rank-3 tensor of shape `(B, T, C)`. The `@` operator in NumPy and PyTorch multiplies the last two axes like matrices and treats every earlier axis as a batch {footcite:p}`numpy2026matmul`. So `(B, T, C) @ (C, D)` gives `(B, T, D)`: the same weight matrix is applied to every token of every sequence.

When two tensors of different shapes are combined entry by entry, NumPy and PyTorch use {term}`Broadcasting`. The shapes are compared from the right. Two sizes fit if they are equal or one of them is 1, and a size of 1 (or a missing axis) is repeated to match the other {footcite:p}`harris2020array`. So `(B, T, C) - (B, T, 1)` subtracts one number from every entry of a token's vector, and `(B, T, C) + (T, C)` adds the same table to every sequence in the batch.

> **Example 3.4 - Two Transmissions in One Tensor**
>
> Stack `contact north armor` and `clear north over`.
>
> 1. **Shape.** $B = 2$ sequences, $T = 3$ words, $C = 2$ numbers per word: shape `(2, 3, 2)`, rank 3, $2 \cdot 3 \cdot 2 = 12$ numbers.
> 2. **Batched product.** `(2, 3, 2) @ (2, 3)` gives `(2, 3, 3)`. Sequence 1 is $XW$ from Example 3.2. Sequence 2 is
>
> $$\begin{bmatrix} -2 & 1 \\ 1 & 2 \\ 1 & -2 \end{bmatrix} W = \begin{bmatrix} 0.5 & -2 & -2 \\ 1 & 1 & 1 \\ -1 & 1 & 1 \end{bmatrix}.$$
>
> The key of `clear` is $-2$, and `north` gets the same row in both sequences.
> 3. **A mean per token.** Averaging each word's two numbers over the last axis, kept as an axis of size 1, gives shape `(2, 3, 1)`: $1.5, 1.5, 0.5$ for the first sequence and $-0.5, 1.5, -0.5$ for the second.
> 4. **Broadcast.** `(2, 3, 2) - (2, 3, 1)` stretches the size-1 axis to 2. For `contact`, $[2, 1] - 1.5 = [0.5, -0.5]$; for `armor`, $[2, -1] - 0.5 = [1.5, -1.5]$; for `clear`, $[-2, 1] - (-0.5) = [-1.5, 1.5]$.
> 5. **A broadcast that fails.** `(2, 3, 2) + (2, 2)`: from the right, $2$ against $2$ fits, then $3$ against $2$ does not. NumPy raises an error.
>
> **Result:** One `@` applies $W$ to all six words at once. Subtracting each token's own mean, as in step 4, is the first step of LayerNorm ⑤ (Lesson 15).

<br>

<hr width="100%" size="4" color="black">

## Einsum and the Cost of a Product

As tensors get more axes, `@` and `.T` hide which axis is summed. {term}`Einsum` notation names every axis with a letter. NumPy's `einsum` "evaluates the Einstein summation convention on the operands" {footcite:p}`numpy2025einsum`: a letter that appears in the inputs but not in the output is multiplied across and summed over. The matrix product $(AB)_{ij} = \sum_k A_{ik}B_{kj}$ becomes `"ik,kj->ij"`, and the sum over `k` is implied.

Each output entry of a product with inner size $n$ takes $n$ multiplications and $n - 1$ additions. Counting a multiplication and the addition that follows it as one *multiply–add*, `(B, T, C) @ (C, D)` costs $B \cdot T \cdot C \cdot D$ multiply–adds: the product of the sizes of every letter in the einsum string {footcite:p}`strang2023introduction`. A multiply–add is two floating-point operations (FLOPs).

> **Example 3.5 - Products as Einsum Strings, and What They Cost**
>
> 1. **Example 3.4's product.** `"btc,cd->btd"`: `c` is summed, and `b`, `t`, `d` are kept. Cost $B \cdot T \cdot C \cdot D = 2 \cdot 3 \cdot 2 \cdot 3 = 36$ multiply–adds.
> 2. **Every dot product.** $XX^\top$ is `"tc,sc->ts"`: both rows share `c`, which is summed, and the output is indexed by two positions $t$ and $s$. No transpose is written; the letters say which axes meet.
> 3. **Head 1's scores.** $\mathbf{q}\mathbf{k}^\top$ is `"ti,si->ts"` with head size $i = 1$. Cost $3 \cdot 3 \cdot 1 = 9$ multiply–adds, one per score.
> 4. **At GPT-2 size.** GPT-2's `c_attn` is `"tc,cd->td"` with $T = 1024$, $C = 768$ and $D = 2304$: $1024 \cdot 768 \cdot 2304 = 1{,}811{,}939{,}328$ multiply–adds for one sequence in one layer.
>
> **Result:** The einsum string names the summed axis and the cost at the same time. Example 3.4's product takes 36 multiply–adds; one GPT-2 layer's `c_attn` on one full sequence takes about 1.8 billion.

<br>

<hr width="100%" size="4" color="black">

## In Context: The GPT-2 Connection

Most of GPT-2's learned numbers sit in linear layers. A {term}`Linear Layer` maps each token's vector $\mathbf{x}$ to $\mathbf{x}W + \mathbf{b}$, for a weight matrix $W$ and a bias vector $\mathbf{b}$. It is applied to the whole `(B, T, C)` tensor with one product {footcite:p}`openai2019gpt2code,pytorch2025linear`. On the course map, the Q, K, V projection ⑥a, the attention output projection ⑥h, the MLP's expand ⑦a and project ⑦c, and the LM head ⑨ are all linear layers.

:::{figure} ../../figures/gpt2_map/L03.svg
:class: dark-light
:name: map-l03
:width: 100%

Where this lesson sits on the GPT-2 course map ({ref}`introduced in Lesson 1 <course-map>`). The blue boxes are the weight matrices. The linear layers ⑥a, ⑥h, ⑦a, ⑦c and ⑨ apply theirs with a matrix product; the embeddings ② and ③ look up rows. The shapes are written beside the arrows.
:::

> **Example 3.6 - Tracing `(B, T, C)` Through GPT-2**
>
> The notebook feeds GPT-2 a batch of $B = 2$ sequences of $T = 4$ tokens and records the shape after each step. Here $C = 768$.
>
> | Step | Weight shape | Output shape |
> |---|---|---|
> | token ids | | `(2, 4)` |
> | token embedding ② | $50{,}257 \times 768$ | `(2, 4, 768)` |
> | position embedding ③ | $1024 \times 768$ | `(1, 4, 768)`, broadcast and added |
> | Q, K, V projection ⑥a, `c_attn` | $768 \times 2304$ | `(2, 4, 2304)` |
> | output projection ⑥h, `attn.c_proj` | $768 \times 768$ | `(2, 4, 768)` |
> | MLP expand ⑦a, `c_fc` | $768 \times 3072$ | `(2, 4, 3072)` |
> | MLP project ⑦c, `mlp.c_proj` | $3072 \times 768$ | `(2, 4, 768)` |
> | after all 12 blocks | | `(2, 4, 768)` |
> | LM head ⑨ | $768 \times 50{,}257$ (the transpose of ②) | `(2, 4, 50257)` |
>
> 1. **Parameters of one linear layer.** `c_attn` has $768 \cdot 2304 = 1{,}769{,}472$ weights and $2304$ biases, $1{,}771{,}776$ in all.
> 2. **One block.** The four weight matrices with their biases hold $1{,}771{,}776 + 590{,}592 + 2{,}362{,}368 + 2{,}360{,}064 = 7{,}084{,}800$ parameters.
> 3. **Twelve blocks.** $12 \cdot 7{,}084{,}800 = 85{,}017{,}600$. With the token embedding's $50{,}257 \cdot 768 = 38{,}597{,}376$, which the LM head reuses, that is most of the 124 million.
>
> **Result:** Every block takes `(B, T, 768)` in and gives `(B, T, 768)` out. Each linear layer keeps `B` and `T` and changes only the last axis. Inside attention the tensor is also split into heads and positions are mixed, which Lessons 22 and 23 cover. The LM head turns each position's 768 numbers into 50,257 scores.

:::{admonition} GPT-2 Connection
:class: hint

**One matrix for Q, K and V.** `c_attn` is $768 \times 2304$ because $2304 = 3 \times 768$: the queries, keys and values of all 12 heads, side by side, as head 1's three weights were in Example 3.2. Lesson 23 splits the `2304` axis into three, and each third into 12 heads of 64.

**Stored the other way round.** OpenAI's code and the Hugging Face port store each weight as (in, out) and compute $\mathbf{x}W + \mathbf{b}$ {footcite:p}`openai2019gpt2code,wolf2020transformers`. PyTorch's `nn.Linear` stores (out, in) and computes $\mathbf{x}W^\top + \mathbf{b}$ {footcite:p}`pytorch2025linear`. The notebook prints `(768, 2304)` for `c_attn.weight` and `(2304, 768)` for `nn.Linear(768, 2304).weight`. When we load OpenAI's weights into our own model in Lesson 27, these four matrices in every block have to be transposed {footcite:p}`karpathy2022nanogpt`.

**The LM head is a transpose.** The last layer ⑨ multiplies each final vector by $W_{te}^\top$, the token embedding table turned on its side {footcite:p}`openai2019gpt2code`. So the score of each token is a dot product with that token's row. The notebook checks that `lm_head` and `wte` share the same memory.
:::

<br>

<hr width="100%" size="4" color="black">

## Code: Shapes in NumPy and in GPT-2

The companion notebook {doc}`linear_algebra_ii_matrices_tensors_nb` rebuilds Examples 3.1 to 3.5 with NumPy, then opens GPT-2, lists the shape of every weight in a block and traces the batch through the model with forward hooks. Three operators do almost all the work: `@` for products, `.T` for the transpose, and `keepdims=True` to keep an axis of size 1 for broadcasting.

```python
import numpy as np

X = np.array([[2, 1], [1, 2], [2, -1]], dtype=float)     # contact north armor, (T, C) = (3, 2)
W = np.array([[0, 1, 1], [0.5, 0, 0]])                   # head 1's q, k, v weights, (C, 3)

print(X @ W)                                             # (3, 3): queries, keys, values  (Example 3.2)
print(X @ X.T)                                           # (3, 3): every dot product      (Example 3.3)

batch = np.stack([X, np.array([[-2, 1], [1, 2], [1, -2]])])   # (B, T, C) = (2, 3, 2)
print((batch @ W).shape)                                 # (2, 3, 3)                      (Example 3.4)
print(batch - batch.mean(axis=-1, keepdims=True))        # broadcast (2, 3, 2) - (2, 3, 1)
print(np.einsum("btc,cd->btd", batch, W).shape)          # (2, 3, 3), same product        (Example 3.5)
```

From Lesson 8 onward the same lines run in PyTorch, where `x.transpose(-2, -1)` swaps the last two axes of a tensor of any rank.

:::{admonition} Common Pitfalls
:class: warning

* **Mismatched inner sizes.** In `A @ B` the last axis of `A` must equal the second-to-last axis of `B`. NumPy's error names the two sizes that differ; PyTorch's prints both shapes. Print `A.shape` and `B.shape` before you go further.
* **Assuming $AB = BA$.** Matrix products depend on order (Example 3.2). So does the transpose of a product: $(AB)^\top = B^\top A^\top$.
* **A product that fits but is wrong.** $X^\top W^\top$ fits and gives a matrix of the wrong shape (Example 3.3). Check the shape of every result against what it should mean.
* **Losing an axis before broadcasting.** `batch.mean(axis=-1)` has shape `(B, T)`, which does not broadcast against `(B, T, C)`. Keep the axis with `keepdims=True`.
* **Silent broadcasting.** Broadcasting can also *succeed* when you did not mean it to. If $T = C$, a `(T,)` vector meant for the position axis lines up with the last axis instead. Print shapes while you build a model.
* **Weights stored as (in, out) or (out, in).** Hugging Face's GPT-2 and `nn.Linear` disagree. Check `weight.shape` before copying weights.
:::

<br>

<hr width="100%" size="4" color="black">

## Summary

* A **matrix** times a vector is a stack of dot products, one per row, and every matrix is a **linear map** (Example 3.1).
* In **matrix multiplication** $(m \times n)(n \times p) \to (m \times p)$, the inner sizes must match, and the order matters (Example 3.2).
* The **transpose** turns rows into columns. $XX^\top$ and $\mathbf{q}\mathbf{k}^\top$ are whole tables of dot products (Example 3.3).
* A **tensor** has a rank and a **shape**. GPT-2's activations are `(B, T, C)`; `@` applies one weight matrix to every token, and **broadcasting** stretches axes of size 1 (Example 3.4).
* **Einsum** names every axis and shows which one is summed; a product costs the product of all the sizes in multiply–adds (Example 3.5).
* GPT-2's **linear layers** ⑥a, ⑥h, ⑦a, ⑦c and ⑨ keep `(B, T)` and change only the last axis, and they hold most of its 124 million parameters (Example 3.6).

**Key terms:** {term}`Matrix`, {term}`Linear Map`, {term}`Matrix Multiplication`, {term}`Transpose`, {term}`Tensor`, {term}`Shape`, {term}`Broadcasting`, {term}`Einsum`, {term}`Linear Layer`

**Practice:** {doc}`../../exercises/L03` · **Notation:** {ref}`notation-l03`

## References

:::{footbibliography}
:::
