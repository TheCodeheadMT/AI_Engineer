(watchtower-net)=
# The Watchtower Net

Every hand calculation in this course uses one small world, the **Watchtower Net**. You will meet the same seven words, the same seven vectors, and the same weights in the chapters, the lecture slides, the worksheets, and the quizzes. When a new idea arrives, you already know the numbers it acts on, so you can focus on the idea.

The course map tells you *where* a piece sits in GPT-2. The Watchtower Net lets you *compute* that piece by hand.

:::{admonition} The scenario
:class: note

Observation Post WATCHTOWER sends short radio spot reports to the Tactical Operations Center (TOC). The radio traffic is our language. **WT-GPT** is a GPT-2 small enough to run with a pencil, and its job is the same as GPT-2's: read the transmission so far and predict the next word.
:::

The numbers live in code, in [`gpt2_from_scratch/toy.py`](https://github.com/TheCodeheadMT/AI_Engineer/blob/main/gpt2_from_scratch/toy.py), and `tests/test_toy.py` checks every value quoted in the course materials.

## ① The Vocabulary

| id | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| word | `contact` | `clear` | `north` | `south` | `armor` | `over` | `<eot>` |

`<eot>` (end of transmission) has the last id, just as GPT-2's `<|endoftext|>` is its last id, 50256. Our tokenizer splits on spaces. Lesson 17 replaces it with GPT-2's byte-pair encoding.

## The Watchtower Log

The training corpus is six transmissions. In the token stream, each one is preceded by `<eot>`, which is how GPT-2 separates documents.

```text
1  contact north armor over
2  contact south armor over
3  contact north armor over
4  clear north over
5  clear south over
6  contact north armor over
```

The log hides one rule: **after a sector word, the next word depends on how the report began.** A report that starts with `contact` continues with `armor`, and one that starts with `clear` ends with `over`. Count pairs of neighbouring words (a bigram model, Lesson 11) and you get

$$
P(\texttt{armor} \mid \texttt{north}) = \tfrac{3}{4}, \qquad P(\texttt{over} \mid \texttt{north}) = \tfrac{1}{4},
$$

whatever came before `north`. A model that only looks one word back is unsure every time. A model that can look back to the *first* word is never unsure. Closing that gap is the story of Modules 2 and 3.

## WT-GPT Next to GPT-2

| Setting | Symbol | WT-GPT | GPT-2 (124M) |
|---|---|---|---|
| Vocabulary size | $V$ | 7 | 50,257 |
| Context length | $T$ (`block_size`) | 4 | 1,024 |
| Embedding width | $C$ (`n_embd`) | 2 | 768 |
| Attention heads | `n_head` | 2 | 12 |
| Head size, $C$ ÷ `n_head` | $d_k$ (`hs`) | 1 | 64 |
| Layers | `n_layer` | 1 | 12 |

The ratios that matter carry over: heads tile the embedding width ($2 \times 1 = 2$, $12 \times 64 = 768$), and every component on the course map exists in WT-GPT, only smaller.

## ② The Embedding Table

Dimension 1 roughly means *threat* and dimension 2 roughly means *place*. Every vector has length $\sqrt{5}$, so the cosine similarity of two words is just their dot product divided by 5 (Lesson 2).

:::{figure} figures/toy/embeddings.svg
:width: 55%

The WT-GPT embedding table. `north` and `south` point in similar directions ($\cos = 3/5$), and `contact` and `clear` point in opposite threat directions ($\cos = -3/5$).
:::

| word | `contact` | `clear` | `north` | `south` | `armor` | `over` | `<eot>` |
|---|---|---|---|---|---|---|---|
| $\mathbf{e}$ | $[2, 1]$ | $[-2, 1]$ | $[1, 2]$ | $[-1, 2]$ | $[2, -1]$ | $[1, -2]$ | $[-1, -2]$ |

## ⑥ Attention Head 1

WT-GPT's first attention head has head size 1, so each query, key, and value is a single number, and the scale $\sqrt{d_k}$ is 1.

$$
q_t = \mathbf{x}_t \cdot [0, \tfrac12], \qquad k_s = \mathbf{x}_s \cdot [1, 0], \qquad v_s = \mathbf{x}_s \cdot [1, 0].
$$

In words, a word asks a question in proportion to its *place* coordinate ("was there a threat before me?"), and every word advertises and passes on its *threat* coordinate. Lesson 22 runs this head on `contact north armor` and on `clear north over`. The output at `north` is $1.731$ in the first case and $0.858$ in the second, so the head has carried the first word forward to exactly the place where the bigram model was unsure. Head 2 arrives in Lesson 23.

## Where Each Lesson Uses It

| Lesson | What the Watchtower Net is used for |
|---|---|
| L01 | Counting next-word distributions from the log, the chain rule, and sampling reports (full context vs. one word back) |
| L02 | Lengths, dot products, cosine similarity and projection on the embedding table |
| L03 | The quarter-turn map, head 1's weights as one $2 \times 3$ matrix, $XX^\top$ and $\mathbf{q}\mathbf{k}^\top$, and a batch of transmissions as a `(B, T, C)` tensor |
| L05 | Entropy and cross-entropy of the next-word distribution |
| L11 | Bigram counts from the log, and the `north → ?` ambiguity |
| L12 | The bigram model as a learned $7 \times 7$ table |
| L22 | Head 1: causal self-attention resolves the `north → ?` ambiguity |
| L23 | Head 2, and concatenating 2 heads of size 1 back to $C = 2$ |

Lessons not listed here add their part of WT-GPT as they are written. Each one records its use in this table and in `TOY_LESSONS` in `toy.py`.
