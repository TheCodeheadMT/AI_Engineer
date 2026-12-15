# Alignment Rules and Matrix

Every lesson's materials must teach and test the same thing with the same numbers. The chapter is the reference. The slides, Examples page, worksheet, homework, quiz items and GR items are built from the chapter and checked against it. If any of them changes, update the chapter first and then the rest.

## Rules

1. **The objectives are the contract.** Each lesson has 3–5 objectives in its chapter. Every worked example, slide, practice problem, worksheet problem, homework task, quiz item and GR item maps to one of them. Nothing is assessed that no objective covers, and every objective is assessed somewhere.
2. **One set of numbers.** Every hand calculation uses the Watchtower Net (`gpt2_from_scratch/toy.py`, `book/toy_environment.md`). Each number quoted in a chapter, a slide, a worksheet or a key is pinned by a test in `tests/test_toy.py`. Practice and assessment problems change the input (a different transmission, head or word) but never invent their own embeddings or weights.
3. **Shared example numbers.** Slides cite chapter examples by number ("Example 22.2"), and they show the same calculation the chapter does. Worksheet problems name the chapter example they mirror.
4. **Shared names.** Notation follows `book/notation.md`. Components follow the course-map numbers ①–⑫. Code names follow `gpt2_from_scratch/`, which is the module the homework extends.
5. **Assessments trace back.** Quiz and GR items carry a `% L22-O3` style tag: lesson and objective number. A GR blueprint is the set of tags it covers.
6. **Check before finishing.** A lesson is done only when its row below has no gaps and `pytest` passes.

## Lesson Matrix

Key: ✅ aligned · ⚠️ exists but not aligned · — not built yet.

### L01: From Shannon to GPT-2: What Is a Language Model?

Built 2026-12-11. All hand calculations count the Watchtower log (`toy.next_word_dist`, `sequence_prob`, `sample`), and every quoted value is pinned in `tests/test_toy.py`. The GPT-2 numbers (" police" 0.068) come from the run notebook.

| Objective | Chapter | Slides | Examples page | Worksheet | HW | Quiz 1 | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O1 Language model as a distribution; next-token prediction | §What Is a Language Model? | "A language model predicts the next token" | P1 | — (definition-level; P1 and quiz) | n/a (HW1 starts at L02) | MC1, MC2, Matching, SA4 | ✅ |
| O2 Next-token distribution by counting, with more or less context | Ex 1.1, Ex 1.5 | "Count the log: what comes next?" | P2, P9 | WS1 | n/a | MC3, SA1, SA3 | ✅ |
| O3 Chain rule; what one token of context costs | Ex 1.2, Ex 1.3 | "The chain rule…", "P = ½", "One word back writes false reports" | P3, P4, P5 | WS2 | n/a | MC4, MC5, Matching, SA1, SA4 | ✅ |
| O4 Generate by sampling; greedy vs. sampling | Ex 1.4 | "Same random numbers, two different reports" | P6, P7 | WS3, WS4 | n/a | MC6, Matching, SA2, SA4 | ✅ |
| O5 Output distribution and objective on the map; run GPT-2 | §GPT-2 Connection, Code, notebook | "One machine, one job", "GPT-2 does the same thing" | P8 | WS5 | n/a | MC7 | ✅ |

Remaining for L01:

- No homework covers L01; HW1 starts at L02. GR1 items for L01 are written when GR1 is built.

### L02: Linear Algebra I: Vectors, Dot Products, and Similarity

Built 2026-12-11. All hand calculations use the Watchtower embedding table (`toy.dot`, `norm`, `cosine`, `project`, `nearest`), and every quoted value is pinned in `tests/test_toy.py`. The GPT-2 numbers (cos(" north", " south") 0.893, row lengths 2.45 to 6.32) come from the run notebook.

| Objective | Chapter | Slides | Examples page | Worksheet | HW | Quiz 1 | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O1 Vectors: length, sum, scalar multiple, average | §Vectors, Ex 2.1 | "Seven words, seven arrows" | P1 | WS1 | — | MC1, Matching | ✅ |
| O2 Dot product, algebraic and geometric; its sign | §The Dot Product, Ex 2.2 | "The dot product…", "contact against every word" | P2, P3 | WS2 | — | MC2, MC3, Matching | ✅ |
| O3 Cosine similarity, nearest neighbors, when dot = cosine | §Cosine Similarity, Ex 2.3 | "Cosine similarity: divide by both lengths" | P4, P5 | WS3 | — | MC4, MC5, Matching, SA2 | ✅ |
| O4 Projection and orthogonality | §Projection and Orthogonality, Ex 2.4 | "Projection: the part that points along" | P6, P7 | WS4 | — | MC6, Matching, SA1 | ✅ |
| O5 ② ③ ⑥c on the map; attention scores as dot products; GPT-2 embeddings | §GPT-2 Connection, Ex 2.5, notebook | "Every token becomes a vector", "An attention score is a dot product", "GPT-2's table" | P8, P9 | WS5 | — | MC7, SA3 | ✅ |

Remaining for L02:

- HW1 and GR1 items for L02 are written when HW1 and GR1 are built.

### L03: Linear Algebra II: Matrices, Tensors, and Shapes

Built 2026-12-14. All hand calculations use the Watchtower table and the matrices `toy.ROT90`, `toy.STRETCH` and `toy.W_QKV1` (head 1's query, key and value weights as one $2 \times 3$ matrix), with `toy.matvec`, `matmul`, `transpose`, `batch`, `center` and `matmul_cost`; every quoted value is pinned in `tests/test_toy.py`. The GPT-2 shapes and parameter counts (c_attn `(768, 2304)`, 7,084,800 per block, the `(2, 4, ·)` trace) come from the run notebook; the parameter counts are also pinned as arithmetic.

| Objective | Chapter | Slides | Examples page | Worksheet | HW | Quiz 1 | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O1 Matrix–vector and matrix–matrix products, shape check, linear maps | §Matrices and Matrix–Vector Products, §Matrix Multiplication, Ex 3.1, Ex 3.2 | "A matrix times a vector…", "A quarter turn…", "Head 1's three weights in one matrix" | P1, P2, P3, P4 | WS1, WS2 | — | MC1, MC2, MC3, Matching, SA1 | ✅ |
| O2 Transpose; tables of dot products ($XX^\top$, $QK^\top$) | §The Transpose, Ex 3.3 | "The transpose: every dot product at once" | P5, P6 | WS3 | — | MC4, MC5, Matching, SA1 | ✅ |
| O3 Rank and shape; `(B, T, C)`; batched products and broadcasting | §Tensors, Batches and Broadcasting, Ex 3.4 | "Two transmissions in one (B, T, C) tensor" | P7 | WS4 | — | MC6, MC7, Matching, SA2 | ✅ |
| O4 Einsum notation; multiply–add counts | §Einsum and the Cost of a Product, Ex 3.5 | "Einsum names the axes and the cost" | P8 | WS5(a) | — | MC8, Matching | ✅ |
| O5 Linear layers ⑥a ⑥h ⑦a ⑦c ⑨; `(B, T, C)` through GPT-2; parameter counts | §GPT-2 Connection, Ex 3.6, notebook | "The linear layers are matrix products", "GPT-2: (B, T, 768) in, (B, T, 768) out" | P9 | WS5(b) | — | MC9, MC10, SA3 | ✅ |

Remaining for L03:

- HW1 and GR1 items for L03 are written when HW1 and GR1 are built. For HW1 (NumPy), O1, O3 and O4 fit best: products with shape checks, a batched product with broadcasting, and an einsum rewrite with its cost.

### L22: Self-Attention and Causal Masking

Realigned 2026-12-10. All hand calculations use "contact north armor" and other Watchtower transmissions with WT-GPT head 1, and every quoted value is pinned in `tests/test_toy.py`.

| Objective | Chapter | Slides | Examples page | Worksheet | HW5 | Quiz 5 | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O1 Self- vs. cross-attention | §From Attention to Self-Attention | "Every word asks, advertises, and shares" | — | — | — | MC1 | ✅ (no practice item) |
| O2 Averaging as a lower-triangular matmul | Ex 22.1 "contact north armor" | "The simplest look-back" (Ex 22.1) | P1 | WS1 "clear south over" | — | MC6, MC7 | ✅ |
| O3 Mask before the softmax; why the output is causal | §Causal Masking, Ex 22.3 | "Block the future", "Forget the mask" | P2, P3, P4, P6 | WS2, WS5, WS6 | — | MC2–MC4, Matching, SA1–SA3, SA5 | ✅ |
| O4 Causal attention by hand | Ex 22.2 "contact north armor", "clear north over" | "Head 1 reads…", "Mask, softmax, mix" | P8 "clear south over" | WS3 "contact south armor" | — | SA4 "north contact over", SA5 | ✅ |
| O5 Implement the head, trace shapes | Ex 22.4, Code, notebook | "In GPT-2: 144 heads" | P5, P7 | WS4 | — | MC5 | ✅ |

Remaining for L22:

- — **HW5** is not written yet. It must reuse the `CausalSelfAttentionHead` interface and check against the Watchtower values in `tests/test_toy.py`.
- **O1** is assessed (MC1) but has no practice or worksheet problem. That is acceptable for a definition-level objective.
- The notebook's "Cheating Model" demo trains on its own character-level log. It is a field demonstration, not a hand calculation, so rule 2 does not apply; the slides quote its losses (0.232 vs 0.005).
