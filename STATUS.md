# Status Board

The shared picture of who is building what. Read it before starting work, and update it on your branch when you claim, hand over, or finish something. `tests/test_course_conventions.py` checks that a lesson is marked ✅ Done exactly when its chapter is finished.

**Status values:** ⬜ Open (free to claim) · 🚧 In progress (claimed; see Owner and Branch) · 👀 In review (PR open) · ✅ Done (merged to `main`).

**Claiming:** a claim lives on its `lesson-NN` branch until it merges, so also check `origin/lesson-*` branches and open PRs. Put your GitHub handle in Owner, set 🚧, push the branch, and open a draft PR so the other person sees the claim. Lessons are built in order (WORKFLOW.md), so claim the lowest open lesson unless you have agreed otherwise. Two people never work on the same lesson.

## Lessons

### Module 1 — Math & Machinery (L01–L10)

| Lesson | Title | Status | Owner | Branch / PR |
| --- | --- | --- | --- | --- |
| L01 | From Shannon to GPT-2: What Is a Language Model? | ✅ Done | TheCodeheadMT | merged |
| L02 | Linear Algebra I: Vectors, Dot Products, and Similarity | ✅ Done | TheCodeheadMT | merged |
| L03 | Linear Algebra II: Matrices, Tensors, and Shapes | 👀 In review | TheCodeheadMT | `lesson-03`, PR #2 |
| L04 | Calculus for Learning: Derivatives, Gradients, and the Chain Rule | ⬜ Open | | |
| L05 | Probability & Information Theory for Language | ⬜ Open | | |
| L06 | Optimization: Loss Landscapes and Gradient Descent | ⬜ Open | | |
| L07 | Automatic Differentiation I: Computational Graphs and Backpropagation | ⬜ Open | | |
| L08 | Automatic Differentiation II: Tensors, Neural Networks, and PyTorch | ⬜ Open | | |
| L09 | Workshop & Review: Module 1 | ⬜ Open | | |
| L10 | GR1 | ⬜ Open | | |

### Module 2 — Neural Language Models (L11–L20)

| Lesson | Title | Status | Owner | Branch / PR |
| --- | --- | --- | --- | --- |
| L11 | Statistical Language Models: N-grams | ⬜ Open | | |
| L12 | The Bigram Model as a Neural Network | ⬜ Open | | |
| L13 | Embeddings and the Neural Probabilistic Language Model (MLP) | ⬜ Open | | |
| L14 | Training Dynamics: Activations and Initialization | ⬜ Open | | |
| L15 | Normalization and Residual Connections | ⬜ Open | | |
| L16 | Generalization: Overfitting, Regularization, and Evaluation | ⬜ Open | | |
| L17 | Tokenization: Byte Pair Encoding | ⬜ Open | | |
| L18 | Sequence Models and Their Limits: RNNs, LSTMs, Seq2Seq | ⬜ Open | | |
| L19 | Workshop & Review: Module 2 | ⬜ Open | | |
| L20 | GR2 | ⬜ Open | | |

### Module 3 — The Transformer (L21–L31)

| Lesson | Title | Status | Owner | Branch / PR |
| --- | --- | --- | --- | --- |
| L21 | Attention I: Soft Lookup and Scaled Dot-Product Attention | ⬜ Open | | |
| L22 | Self-Attention and Causal Masking | ✅ Done | TheCodeheadMT | merged |
| L23 | Multi-Head Attention | ⬜ Open | | |
| L24 | Positional Information | ⬜ Open | | |
| L25 | The Transformer Block and the Residual Stream | ⬜ Open | | |
| L26 | The GPT Architecture: From GPT-1 to GPT-2 | ⬜ Open | | |
| L27 | Build Session I: Assembling GPT-2 and Loading OpenAI's Weights | ⬜ Open | | |
| L28 | Decoding: How a Language Model Generates Text | ⬜ Open | | |
| L29 | Optimizers and Schedules for Transformers | ⬜ Open | | |
| L30 | Workshop & Review: Module 3 | ⬜ Open | | |
| L31 | GR3 | ⬜ Open | | |

### Module 4 — Training GPT-2 at Scale (L32–L41)

| Lesson | Title | Status | Owner | Branch / PR |
| --- | --- | --- | --- | --- |
| L32 | Data for Pretraining | ⬜ Open | | |
| L33 | Efficient Training I: GPUs, FLOPs, and Precision | ⬜ Open | | |
| L34 | Efficient Training II: FlashAttention, Compilation, and Parallelism | ⬜ Open | | |
| L35 | Scaling Laws | ⬜ Open | | |
| L36 | Build Session II: Pretraining Our GPT-2 | ⬜ Open | | |
| L37 | Evaluating Language Models | ⬜ Open | | |
| L38 | From Base Model to Assistant: Fine-Tuning and Alignment | ⬜ Open | | |
| L39 | Interpretability, Limitations, and Responsible Release | ⬜ Open | | |
| L40 | Capstone Workshop | ⬜ Open | | |
| L41 | Capstone Presentations | ⬜ Open | | |

## Assessments

Homework, quiz and GR items are written once their last lesson is done (WORKFLOW.md step 7). Quiz and GR sources and all keys live in the instructor folder on the shared drive, never in this repo (D12); this table only tracks them.

| Item | Covers | Status | Owner | Notes |
| --- | --- | --- | --- | --- |
| Quiz 1 | L01–L04 | 🚧 In progress | TheCodeheadMT | L01 items written (Quiz1_L01_item_bank.tex) |
| Quiz 2 | L05–L08 | ⬜ Open | | |
| Quiz 3 | L11–L14 | ⬜ Open | | |
| Quiz 4 | L15–L18 | ⬜ Open | | |
| Quiz 5 | L21–L24 | 🚧 In progress | TheCodeheadMT | L22 items written (Quiz5_L22_item_bank.tex) |
| Quiz 6 | L25–L29 | ⬜ Open | | |
| Quiz 7 | L32–L35 | ⬜ Open | | |
| Quiz 8 | L36–L39 | ⬜ Open | | |
| HW1 | L02–L05 | ⬜ Open | | |
| HW2 | L06–L08 | ⬜ Open | | |
| HW3 | L11–L13 | ⬜ Open | | |
| HW4 | L14–L17 | ⬜ Open | | |
| HW5 | L21–L24 | ⬜ Open | | L22 parts planned in ALIGNMENT.md |
| HW6 | L25–L28 | ⬜ Open | | |
| HW7 | L29, L32–L34 | ⬜ Open | | |
| HW8 | L35–L37 | ⬜ Open | | |
| GR1 | L01–L08 | ⬜ Open | | |
| GR2 | L11–L18 | ⬜ Open | | |
| GR3 | L21–L29 | ⬜ Open | | |

## Handoff Log

Newest first. At the end of a working session, `/handoff` adds one dated entry with your handle: what you finished, what is half-done (and on which branch), and anything the other person needs to decide. `/resume_work` reads the latest entries.

- **2026-12-14, TheCodeheadMT.** L03 built on `lesson-03` and handed over for review: chapter, notebook, examples P1–P9, Operation Grid Square worksheet, deck, Quiz 1 L03 items (instructor folder), alignment row; santa review passed in round 3. Lesson-data edits in `tools/`: `gpt2_map.py` LESSONS[3] caption (only `L03.svg` changes) and the L02 deck's closing note, which now previews what L03 actually computes. Explorer data unchanged. Next in order: L04.
- **2026-12-11, TheCodeheadMT.** L02 built on `lesson-02` and handed over for review: chapter, notebook, examples P1–P9, Operation True Bearing worksheet, deck, Quiz 1 L02 items (instructor folder), alignment row; santa review passed in round 3. The PR includes two lesson-data edits in `tools/` (`export_explorer.py` LESSON_EXAMPLE[2], `toy_figures.py` projection figure); explorer data unchanged. HW1 (L02–L05) is written when L05 is done. Next in order: L03.
- **2026-12-11, TheCodeheadMT.** L01 finished and merged (chapter, notebook, examples, worksheet, deck, Quiz 1 L01 items, alignment row; santa review passed). Explorer redeployed with L01 links. Repo set up for a second contributor (CLAUDE.md, CONTRIBUTING.md, this board, `/resume_work`). Next in order: L02.
