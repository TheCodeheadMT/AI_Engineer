(lesson-02)=
# ☑️ L02: Linear Algebra I: Vectors, Dot Products, and Similarity

GPT-2 never sees a word. Before its first layer runs, every token is swapped for a list of 768 numbers, a vector, and everything after that is arithmetic on vectors. Almost every calculation in the model is built from one operation, the {term}`Dot Product`: multiply two vectors entry by entry and add up the results. Attention uses it to decide which earlier tokens matter, and the last layer uses it to score every word in the vocabulary. This lesson works with the seven two-number vectors of the {ref}`Watchtower Net <watchtower-net>`, small enough to draw, and asks what lengths, angles and dot products tell us about the words behind them.

:::{admonition} Lesson Objectives
:class: note

* Represent tokens as vectors, and compute lengths, sums, scalar multiples and averages of vectors.
* Compute a dot product from coordinates and from lengths and an angle, and read its sign.
* Compute cosine similarity, rank words by it, and say when a dot product alone gives the same ranking.
* Project one vector onto another, split a vector into parallel and perpendicular parts, and recognize orthogonal vectors.
* Locate the token embedding ②, the position embedding ③ and the attention scores ⑥c on the course map, and explain why each attention score is a dot product.
:::

<br>

<hr width="100%" size="4" color="black">

## Why This Matters

:::{admonition} Background: From Hamilton's Bridge to GPT-2's Table, 1843 to 2019
:class: seealso

On 16 October 1843, William Rowan Hamilton was walking with his wife along the Royal Canal in Dublin, on his way to chair a meeting of the Royal Irish Academy. Every morning in early October, his sons had asked him at breakfast, "Well, Papa, can you multiply triplets?" He could only add and subtract them. On the walk he saw that multiplying arrows in three dimensions needed four numbers, not three, and he cut the rule $i^2 = j^2 = k^2 = ijk = -1$ into a stone of the bridge they were passing {footcite:p}`hamilton1865letter`. He called the new numbers quaternions.

Between 1881 and 1884, J. Willard Gibbs, a professor of mathematical physics at Yale, had a short pamphlet printed for his physics students and marked it "not published". In it Gibbs worked with vectors alone and defined, among others, two products of a pair of vectors. The *direct product*, written $\alpha . \beta$, is "the product of their magnitudes" times "the cosine of the angle" between them, and he showed that in coordinates it is $xx' + yy' + zz'$ {footcite:p}`gibbs1884elements`. Both forms are the dot product of this lesson.

In November 1975 Gerard Salton and two colleagues at Cornell used the dot product to search a collection of documents. Their problem was to find the documents in a collection that match a request. They wrote every document as a long vector with one weight per index term, and compared two documents by the inner product of their vectors or by the angle between them. They also scaled every vector to length one, so that only the direction counted {footcite:p}`salton1975vector`.

Salton's vectors were built by counting words. In 2013 Tomas Mikolov and his colleagues at Google trained a neural network to *learn* a vector for every word from billions of words of text {footcite:p}`mikolov2013efficient`. The vector for *King*, minus *Man*, plus *Woman*, lands closest to the vector for *Queen* {footcite:p}`mikolov2013efficient`. In February 2019 GPT-2 started from the same kind of learned table: one vector of 768 numbers for each of its 50,257 tokens {footcite:p}`radford2019language`. Its attention layers compare those vectors with dot products, as the Transformer of 2017 did {footcite:p}`vaswani2017attention`.
:::

:::{admonition} Applications
:class: tip

- **Embedding services.** On 25 January 2024 OpenAI released two embedding models, the larger of which turns a text into a vector of up to 3,072 numbers {footcite:p}`openai2024embedding`. Its vectors come back scaled to length 1, so, as OpenAI's documentation notes, cosine similarity can be computed with a dot product alone {footcite:p}`openai2026embeddingsfaq`. That is the shortcut of Example 2.3, where every Watchtower vector has the same length.
- **Answering from your own documents.** GenAI.mil, the Department of War's generative AI platform launched on 9 December 2025, lists retrieval-augmented generation among its features {footcite:p}`dow2025genaimil`. In the method that gave the technique its name, the question and every stored passage become vectors, and the passages with the largest dot product with the question are handed to the language model before it answers {footcite:p}`lewis2020retrieval`.
:::

<br>

<hr width="100%" size="4" color="black">

## Vectors

A {term}`Vector` is an ordered list of numbers. A vector with $C$ entries is a point, or an arrow from the origin, in $C$-dimensional space, written $\mathbf{a} = [a_1, a_2, \dots, a_C]$ {footcite:p}`strang2023introduction`. Vectors of the same size add entry by entry, and multiplying by a number scales every entry:

$$
\mathbf{a} + \mathbf{b} = [a_1 + b_1, \dots, a_C + b_C], \qquad c\,\mathbf{a} = [c\,a_1, \dots, c\,a_C].
$$

The length, or {term}`Norm`, of a vector comes from Pythagoras {footcite:p}`deisenroth2020mathematics`:

$$
\lVert \mathbf{a} \rVert = \sqrt{a_1^2 + a_2^2 + \cdots + a_C^2}.
$$

A vector of length 1 is a {term}`Unit Vector`. Dividing any nonzero vector by its norm gives the unit vector that points the same way.

WT-GPT turns each of its seven tokens into a vector with $C = 2$ entries, read from its {term}`Embedding` table. GPT-2 does the same with $C = 768$. Dimension 1 of the Watchtower table roughly means *threat* and dimension 2 roughly means *place*.

:::{figure} ../../figures/toy/embeddings.svg
:width: 55%
:name: fig-l02-embeddings

The WT-GPT embedding table. Every arrow has length $\sqrt5$, so all seven words sit on one circle.
:::

| word | `contact` | `clear` | `north` | `south` | `armor` | `over` | `<eot>` |
|---|---|---|---|---|---|---|---|
| $\mathbf{e}$ | $[2, 1]$ | $[-2, 1]$ | $[1, 2]$ | $[-1, 2]$ | $[2, -1]$ | $[1, -2]$ | $[-1, -2]$ |

> **Example 2.1 - Lengths, Sums and Averages**
>
> 1. **Length.** $\lVert \mathbf{e}_{\texttt{contact}} \rVert = \sqrt{2^2 + 1^2} = \sqrt5 = 2.236$. Every other row also has two entries of size 2 and 1, so all seven words have length $\sqrt5$.
> 2. **Sum.** $\mathbf{e}_{\texttt{contact}} + \mathbf{e}_{\texttt{north}} = [2 + 1, 1 + 2] = [3, 3]$, with length $\sqrt{18} = 3\sqrt2 = 4.243$. The sum leaves the circle.
> 3. **Scalar multiple.** $2\,\mathbf{e}_{\texttt{contact}} = [4, 2]$: the same direction, twice the length.
> 4. **Average.** $\tfrac12 (\mathbf{e}_{\texttt{contact}} + \mathbf{e}_{\texttt{north}}) = [1.5, 1.5]$.
>
> **Result:** Sums and averages of word vectors are vectors too, but the sum or average of two different words leaves the circle. The average in step 4 comes back in Lesson 22, where the first attempt at self-attention averages the vectors of the words so far.

<br>

<hr width="100%" size="4" color="black">

## The Dot Product

The dot product of two vectors of the same size multiplies matching entries and adds the results {footcite:p}`strang2023introduction`:

$$
\mathbf{a} \cdot \mathbf{b} = a_1 b_1 + a_2 b_2 + \cdots + a_C b_C = \sum_{i=1}^{C} a_i b_i .
$$

The answer is a single number, not a vector. The same number also comes from the lengths and the angle $\theta$ between the two arrows, as in Gibbs's definition {footcite:p}`gibbs1884elements,deisenroth2020mathematics`:

$$
\mathbf{a} \cdot \mathbf{b} = \lVert \mathbf{a} \rVert \, \lVert \mathbf{b} \rVert \cos\theta .
$$

The sign tells you the angle. A positive dot product means the arrows point the same general way ($\theta < 90^\circ$). Zero means they are at right angles. A negative value means they point away from each other ($\theta > 90^\circ$). The dot product of a vector with itself is its squared length, $\mathbf{a} \cdot \mathbf{a} = \lVert \mathbf{a} \rVert^2$.

> **Example 2.2 - `contact` Against Every Word**
>
> Compute $\mathbf{e}_{\texttt{contact}} \cdot \mathbf{e}_w$ for every word $w$, with $\mathbf{e}_{\texttt{contact}} = [2, 1]$.
>
> | $w$ | $\mathbf{e}_w$ | $2 e_{w,1} + 1 \cdot e_{w,2}$ | dot product |
> |---|---|---|---|
> | `contact` | $[2, 1]$ | $4 + 1$ | $5$ |
> | `clear` | $[-2, 1]$ | $-4 + 1$ | $-3$ |
> | `north` | $[1, 2]$ | $2 + 2$ | $4$ |
> | `south` | $[-1, 2]$ | $-2 + 2$ | $0$ |
> | `armor` | $[2, -1]$ | $4 - 1$ | $3$ |
> | `over` | $[1, -2]$ | $2 - 2$ | $0$ |
> | `<eot>` | $[-1, -2]$ | $-2 - 2$ | $-4$ |
>
> **Result:** `contact` with itself gives $5 = (\sqrt5)^2$, its squared length. `north` and `armor` point roughly the same way as `contact`, `south` and `over` are at right angles to it, and `clear` and `<eot>` point away from it.

<br>

<hr width="100%" size="4" color="black">

## Cosine Similarity

A dot product grows with the lengths of the vectors as well as with how well they line up. To compare directions only, divide by both lengths. The result is the {term}`Cosine Similarity` {footcite:p}`jurafsky2025speech`:

$$
\cos(\mathbf{a}, \mathbf{b}) = \frac{\mathbf{a} \cdot \mathbf{b}}{\lVert \mathbf{a} \rVert \, \lVert \mathbf{b} \rVert}.
$$

It always lies between $-1$ and $1$: $1$ for the same direction, $0$ for a right angle, $-1$ for opposite directions. When every vector has the same length, as in the Watchtower table or in Salton's unit-length document vectors, the denominator is the same for every pair, and ranking by dot product gives the same order as ranking by cosine. For the Watchtower Net, $\lVert \mathbf{a} \rVert \, \lVert \mathbf{b} \rVert = \sqrt5 \cdot \sqrt5 = 5$, so the cosine is the dot product divided by 5.

> **Example 2.3 - Which Words Are Closest to `contact`?**
>
> 1. **Rank by cosine.** Divide each dot product of Example 2.2 by 5: `north` $0.8$, `armor` $0.6$, `south` $0$, `over` $0$, `clear` $-0.6$, `<eot>` $-0.8$. The nearest neighbor of `contact` is `north`.
> 2. **An exact opposite.** $\mathbf{e}_{\texttt{north}} \cdot \mathbf{e}_{\texttt{<eot>}} = -1 - 4 = -5$, so $\cos = -5/5 = -1$. The two arrows point in exactly opposite directions.
> 3. **When the shortcut fails.** Compare the sum $\mathbf{s} = [3, 3]$ from Example 2.1 with `armor`. The dot product is $3 \cdot 2 + 3 \cdot (-1) = 3$, so dividing by 5 would give $0.6$. But $\lVert \mathbf{s} \rVert = 3\sqrt2$, and the true cosine is
>
> $$\cos(\mathbf{s}, \mathbf{e}_{\texttt{armor}}) = \frac{3}{3\sqrt2 \cdot \sqrt5} = \frac{1}{\sqrt{10}} = 0.316.$$
>
> **Result:** Dividing by 5 works when both vectors have length $\sqrt5$. As soon as one vector has a different length, divide by the real lengths.

<br>

<hr width="100%" size="4" color="black">

## Projection and Orthogonality

Two vectors are {term}`Orthogonal` when their dot product is zero, which means they meet at a right angle {footcite:p}`strang2023introduction`. In the Watchtower table, `contact` is orthogonal to `south` and to `over`, and `north` is orthogonal to `clear` and to `armor`.

The {term}`Projection` of $\mathbf{a}$ onto $\mathbf{u}$ is the part of $\mathbf{a}$ that points along $\mathbf{u}$, the shadow $\mathbf{a}$ casts on the line through $\mathbf{u}$ {footcite:p}`deisenroth2020mathematics`:

$$
\operatorname{proj}_{\mathbf{u}} \mathbf{a} = \frac{\mathbf{a} \cdot \mathbf{u}}{\mathbf{u} \cdot \mathbf{u}} \, \mathbf{u}.
$$

What is left over, $\mathbf{a} - \operatorname{proj}_{\mathbf{u}} \mathbf{a}$, is orthogonal to $\mathbf{u}$. So every vector splits into a part along $\mathbf{u}$ and a part at right angles to it. When $\mathbf{u}$ is a unit vector the formula shrinks to $(\mathbf{a} \cdot \mathbf{u})\,\mathbf{u}$, and the single number $\mathbf{a} \cdot \mathbf{u}$ says how far $\mathbf{a}$ reaches in that direction.

:::{figure} ../../figures/toy/projection.svg
:width: 55%
:name: fig-l02-projection

Example 2.4: `north` split into its projection onto `contact` and a remainder at right angles to `contact`.
:::

> **Example 2.4 - Splitting `north` Along `contact`**
>
> 1. **Projection.** $\mathbf{e}_{\texttt{north}} \cdot \mathbf{e}_{\texttt{contact}} = 4$ and $\mathbf{e}_{\texttt{contact}} \cdot \mathbf{e}_{\texttt{contact}} = 5$, so
>
> $$\operatorname{proj}_{\texttt{contact}} \mathbf{e}_{\texttt{north}} = \tfrac45 \, [2, 1] = [1.6, 0.8].$$
>
> 2. **Remainder.** $[1, 2] - [1.6, 0.8] = [-0.6, 1.2]$.
> 3. **Check.** $[-0.6, 1.2] \cdot [2, 1] = -1.2 + 1.2 = 0$. The remainder is orthogonal to `contact`.
> 4. **Onto an axis.** Project `north` onto the unit vector $[1, 0]$, the threat axis: $\mathbf{e}_{\texttt{north}} \cdot [1, 0] = 1$, so the projection is $[1, 0]$. Taking a dot product with a unit vector reads off one coordinate.
>
> **Result:** $\mathbf{e}_{\texttt{north}} = [1.6, 0.8] + [-0.6, 1.2]$, a part along `contact` and a part at right angles to it. Step 4 is the key that attention head 1 computes for every word in Lesson 22: its threat coordinate.

<br>

<hr width="100%" size="4" color="black">

## In Context: The GPT-2 Connection

This lesson does not build one box on the course map. It supplies the operation inside several of them. The token embedding ② gives every token its vector. The position embedding ③ gives every position a vector of the same size, and GPT-2 *adds* the two, as in Example 2.1 {footcite:p}`openai2019gpt2code`. Attention ⑥ compares vectors with dot products.

:::{figure} ../../figures/gpt2_map/L02.svg
:class: dark-light
:name: map-l02
:width: 100%

Where this lesson sits on the GPT-2 course map ({ref}`introduced in Lesson 1 <course-map>`). The token embedding ② and the position embedding ③ turn tokens into vectors, and the attention scores ⑥c are dot products of those vectors.
:::

<!-- explorer:begin (generated by tools/export_explorer.py) -->
:::{admonition} Explore It
:class: tip

Open this lesson's parts in the interactive GPT-2 Explorer (a fork of Transformer Explainer{footcite:p}`cho2026transformer`). *GPT-2* runs the real 124M model on any text; *WT-GPT* runs the course's Watchtower Net model with the same numbers as the examples here.

* Embedding (① ② ③): [GPT-2](https://thecodeheadmt.github.io/gpt2-explorer/?step=embedding) · <a href="https://thecodeheadmt.github.io/gpt2-explorer/wt-gpt?step=embedding&amp;ex=contact+north+armor">WT-GPT</a>
* Token Embedding (① ②): [GPT-2](https://thecodeheadmt.github.io/gpt2-explorer/?step=token-embedding) · <a href="https://thecodeheadmt.github.io/gpt2-explorer/wt-gpt?step=token-embedding&amp;ex=contact+north+armor">WT-GPT</a>
* Positional Encoding (③): [GPT-2](https://thecodeheadmt.github.io/gpt2-explorer/?step=positional-encoding)
* Masked Self Attention (⑥c ⑥d ⑥e): [GPT-2](https://thecodeheadmt.github.io/gpt2-explorer/?step=masked-self-attention) · <a href="https://thecodeheadmt.github.io/gpt2-explorer/wt-gpt?step=masked-self-attention&amp;ex=contact+north+armor">WT-GPT</a>
:::
<!-- explorer:end -->

> **Example 2.5 - An Attention Score Is a Dot Product**
>
> WT-GPT's attention head 1 (Lesson 22) gives each token a query and a key, each a dot product of the token's vector with a fixed weight vector: the query uses $[0, \tfrac12]$ and the key uses $[1, 0]$.
>
> 1. **Query of `north`.** $q = [1, 2] \cdot [0, \tfrac12] = 0 + 1 = 1$.
> 2. **Keys.** $k_{\texttt{contact}} = [2, 1] \cdot [1, 0] = 2$ and $k_{\texttt{clear}} = [-2, 1] \cdot [1, 0] = -2$. Each key is the word's threat coordinate, as in Example 2.4, step 4.
> 3. **Scores.** With a head size of 1, the score is the product $q\,k$: $1 \cdot 2 = 2$ after `contact` and $1 \cdot (-2) = -2$ after `clear`.
> 4. **GPT-2's size.** Each GPT-2 head has queries and keys of 64 numbers, so each score is a dot product of two 64-number vectors. With $T = 1024$ tokens, one head computes $1024 \times 1024$ scores, and one layer with 12 heads computes $12 \times 1024^2 = 12{,}582{,}912$ (the causal mask of Lesson 22 then discards a little under half of them).
>
> **Result:** `north` scores the threat word `contact` high and the all-clear `clear` low. Lesson 22 turns these scores into weights and shows that this is how the model tells "contact north" from "clear north".

:::{admonition} GPT-2 Connection
:class: hint

**The table.** GPT-2's token embedding ② is a matrix `wte` of shape $(50{,}257, 768)$, one row per token, and its position embedding ③ is a matrix `wpe` of shape $(1024, 768)$. The model's first step adds the row for each token to the row for its position {footcite:p}`openai2019gpt2code`. That is 38,597,376 numbers in `wte` alone, close to a third of the model's 124 million.

**The geometry is learned.** Nobody told GPT-2 which tokens are related. In the notebook, the cosine similarity of the rows for " north" and " south" is 0.893, and the nearest neighbors of " north" are " south", " east" and " west". Training to predict the next token put words that appear in similar contexts close together.

**Lengths are not equal.** GPT-2's rows have lengths from 2.45 to 6.32 (notebook). Unlike the Watchtower table, a dot product here mixes direction with length, so similarity between rows has to be measured with the cosine.

**Dot products everywhere.** Every attention score in all 144 heads is a dot product of a query and a key, scaled by $1/\sqrt{64}$ {footcite:p}`vaswani2017attention`. GPT-2's last step reuses `wte`: the score for each of the 50,257 possible next tokens is the dot product of the final vector with that token's row {footcite:p}`openai2019gpt2code`. These are the logits that Lesson 1 turned into probabilities.
:::

<br>

<hr width="100%" size="4" color="black">

## Code: Vectors in NumPy and in GPT-2

The companion notebook {doc}`linear_algebra_i_vectors_dot_nb` rebuilds Examples 2.1 to 2.4 with NumPy, then opens GPT-2's own embedding table and measures which tokens it treats as similar. In NumPy, `a @ b` is the dot product of two vectors, and `E @ E.T` computes the dot product of every row of `E` with every other row, all 49 Watchtower pairs at once.

```python
import numpy as np

E = np.array([[2, 1], [-2, 1], [1, 2], [-1, 2], [2, -1], [1, -2], [-1, -2]], dtype=float)  # (7, 2)
contact, north = E[0], E[2]

print(round(np.linalg.norm(contact), 3))            # 2.236 = sqrt(5)
print(E @ contact)                                  # [ 5. -3.  4.  0.  3.  0. -4.]  (Example 2.2)
print((E @ E.T) / 5)                                # every cosine similarity (Example 2.3)
print((north @ contact) / (contact @ contact) * contact)   # [1.6 0.8]  (Example 2.4)
```

From Lesson 8 onward the same lines are written in PyTorch, where `@` means the same thing.

:::{admonition} Common Pitfalls
:class: warning

* **Dot product as similarity.** A dot product rises with length. Rank by cosine unless every vector has the same length.
* **Dividing by 5 outside the Watchtower table.** The shortcut needs both vectors to have length $\sqrt5$. Sums and averages do not (Example 2.3).
* **Projection onto a vector that is not a unit vector.** Divide by $\mathbf{u} \cdot \mathbf{u}$, not by $\lVert \mathbf{u} \rVert$.
* **Mismatched sizes.** A dot product needs two vectors with the same number of entries. In code, a shape error here usually means a transpose is missing (Lesson 3).
:::

<br>

<hr width="100%" size="4" color="black">

## Summary

* A **vector** is a list of numbers. GPT-2 turns every token into a vector of 768 numbers; WT-GPT uses 2.
* Vectors add entry by entry and scale by a number. The **norm** is the length (Example 2.1).
* The **dot product** multiplies matching entries and adds them, and equals the product of the lengths times the cosine of the angle. Its sign says whether two vectors point together, at right angles, or apart (Example 2.2).
* **Cosine similarity** divides the dot product by both lengths. For equal-length vectors it ranks the same way as the dot product (Example 2.3).
* **Projection** splits a vector into a part along another vector and an **orthogonal** remainder (Example 2.4).
* Every attention score, and every next-token logit, in GPT-2 is a dot product (Example 2.5).

**Key terms:** {term}`Vector`, {term}`Norm`, {term}`Unit Vector`, {term}`Embedding`, {term}`Dot Product`, {term}`Cosine Similarity`, {term}`Orthogonal`, {term}`Projection`

**Practice:** {doc}`../../exercises/L02` · **Notation:** {ref}`notation-l02`

## References

:::{footbibliography}
:::
