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
