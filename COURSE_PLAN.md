# AI Engineering: Building GPT-2 From First Principles — Course Plan (DRAFT v0.1)

> Working draft for discussion. Items marked **[DECIDE]** are open questions for the course director.
> Structure, formats, and conventions mirror the CS471 Intro to AI TeachBook (`../CS471_Intro_to_AI`).

---

## 1. Course Concept

**Audience:** Undergraduate CS and Data Science students (assumes programming in Python, Calc I, and an intro statistics course; linear algebra is reviewed, not assumed).

**Capstone goal:** Every student builds, trains, and evaluates their own **GPT-2 (124M)** in PyTorch from an empty file, then proves their implementation is correct by loading OpenAI's published GPT-2 weights into it and reproducing the reference outputs.

**Through-line:** Every lesson answers *"What piece of GPT-2 does this give us?"* The course code grows lesson by lesson into a single package, `gpt2_from_scratch/`, so that by Lesson 36 every line of the model is something the student derived and wrote.

**Pedagogical pattern for every chapter (lesson):**

| Section | Purpose | TeachBook element |
|---|---|---|
| 1. **Why this matters** | Historical origin of the idea (who, when, what problem) and where it is used today in science/industry | `:::{admonition} Background` + `:::{admonition} Applications` |
| 2. **Lesson Objectives** | 3–5 measurable objectives | `:::{admonition} Lesson Objectives` |
| 3. **The Math** | Definitions, notation, derivations, every claim cited | MyST math + `{footcite:p}` |
| 4. **Worked Examples** | 2–4 numbered, hand-computable examples (e.g., *Example 12.2*) | blockquote examples, as in CS471 |
| 5. **In Context: The GPT-2 Connection** | Where this concept lives in GPT-2 (file, class, tensor shape) | `:::{admonition} GPT-2 Connection` (new, consistent color) |
| 6. **Code** | Companion notebook implementing the concept, then the reusable module | `lessons/NN/<topic>_nb.ipynb` |
| 7. **Summary & Key Terms** | Recap; glossary terms via `{term}` | links to `terms.md`, `notation.md` |
| 8. **References** | Per-chapter bibliography | `{footbibliography}` |

---

## 2. Course Map (41 Lessons)

Four modules, each ending in a workshop/review lesson and a Graded Review (GR), matching the CS471 rhythm. Lesson 41 is capstone presentations; the cumulative TEE falls outside the 41 lessons.

```
Module 1  Math & Machinery        L01–L10   → GR1 (L10)   Deliverable: autograd engine
Module 2  Neural Language Models  L11–L20   → GR2 (L20)   Deliverable: char-level MLP LM + BPE tokenizer
Module 3  The Transformer         L21–L31   → GR3 (L31)   Deliverable: GPT-2 that loads OpenAI weights
Module 4  Training at Scale       L32–L41   → Capstone    Deliverable: scaled-down GPT-2 pretrained from scratch
```

### Module 1 — Math & Machinery (L01–L10)

**L01 — From Shannon to GPT-2: What Is a Language Model?**
- *Why:* Shannon's 1948/1951 work on predicting English text; Markov's 1913 letter-sequence analysis of *Eugene Onegin*; the arc to GPT-2 (2019) and modern LLMs.
- *Math:* Language modeling as next-token prediction; chain rule of probability $P(x_1..x_T)=\prod_t P(x_t\mid x_{<t})$.
- *GPT-2 Connection:* The whole course roadmap; download and run pretrained GPT-2 as a black box we will open up.
- *Notebook:* Environment setup (Python, NumPy, PyTorch), sampling from pretrained GPT-2.
- *Cite:* Shannon 1948, 1951; Markov 1913; Radford et al. 2019; Jurafsky & Martin.

**L02 — Linear Algebra I: Vectors, Dot Products, and Similarity**
- *Why:* From Grassmann/Cayley to search engines and recommender systems; word2vec analogies.
- *Math:* Vectors, norms, dot product, cosine similarity, projection, orthogonality.
- *GPT-2 Connection:* Token embeddings are vectors in $\mathbb{R}^{768}$; attention scores are dot products.
- *Cite:* Strang 2023; Deisenroth et al. 2020; Mikolov et al. 2013.

**L03 — Linear Algebra II: Matrices, Tensors, and Shapes**
- *Why:* Matrix multiplication as the engine of graphics, scientific computing, and GPUs.
- *Math:* Matrix–vector and matrix–matrix products, transpose, linear maps, batched matmul, broadcasting, tensor rank/shape algebra, einsum notation.
- *GPT-2 Connection:* Every Linear layer; tracking `(B, T, C)` shapes end-to-end.
- *Cite:* Strang 2023; Harris et al. 2020 (NumPy); Paszke et al. 2019.

**L04 — Calculus for Learning: Derivatives, Gradients, and the Chain Rule**
- *Why:* Newton/Leibniz to sensitivity analysis in engineering and economics.
- *Math:* Derivatives, partial derivatives, gradient, Jacobian, multivariate chain rule, numerical vs. analytic derivatives.
- *GPT-2 Connection:* Training = following the gradient of loss with respect to 124M parameters.
- *Cite:* Deisenroth et al. 2020; Goodfellow et al. 2016 (Ch. 4).

**L05 — Probability & Information Theory for Language**
- *Why:* Shannon entropy in communications, compression (ZIP), and cryptography.
- *Math:* Discrete random variables, categorical distribution, expectation, maximum likelihood, entropy, cross-entropy, KL divergence, perplexity; softmax and log-sum-exp stability.
- *GPT-2 Connection:* The output layer is a softmax over 50,257 tokens; the loss is cross-entropy.
- *Cite:* Shannon 1948; Cover & Thomas 2006; Bishop 2006.

**L06 — Optimization: Loss Landscapes and Gradient Descent**
- *Why:* Cauchy (1847) for astronomy orbit calculations; Robbins–Monro (1951) stochastic approximation; today in every ML system.
- *Math:* Loss functions, gradient descent, learning rate, convexity, SGD and mini-batches, convergence intuition.
- *GPT-2 Connection:* The training loop skeleton we will reuse until L36.
- *Cite:* Cauchy 1847; Robbins & Monro 1951; Bottou et al. 2018.

**L07 — Automatic Differentiation I: Computational Graphs and Backpropagation**
- *Why:* Linnainmaa (1970), Werbos (1974), Rumelhart–Hinton–Williams (1986); autodiff in climate models and physics simulation.
- *Math:* Computational graphs, forward vs. reverse mode, local gradients, backprop by hand.
- *GPT-2 Connection:* Build a scalar autograd engine (`Value` class) and train a tiny neuron.
- *Cite:* Linnainmaa 1970; Werbos 1974; Rumelhart et al. 1986; Baydin et al. 2018; Karpathy *micrograd* (influence).

**L08 — Automatic Differentiation II: Tensors, Neural Networks, and PyTorch**
- *Why:* Why frameworks (Theano → TensorFlow → PyTorch) changed research velocity.
- *Math:* Vector-Jacobian products, backprop through matmul/softmax/cross-entropy in matrix form, gradient checking.
- *GPT-2 Connection:* Transition from our engine to `torch.autograd`; verify our hand gradients match PyTorch.
- *Cite:* Baydin et al. 2018; Paszke et al. 2019; Goodfellow et al. 2016 (Ch. 6).

**L09 — Workshop & Review: Module 1** (worksheet + GR1 study guide)

**L10 — GR1** (Lessons 1–8)

### Module 2 — Neural Language Models (L11–L20)

**L11 — Statistical Language Models: N-grams**
- *Why:* Jelinek at IBM and speech recognition; autocomplete and spell-check today.
- *Math:* Counting, MLE for bigrams/trigrams, smoothing (add-k), sampling, evaluating with NLL/perplexity.
- *GPT-2 Connection:* Our first "model" and the baseline every later model must beat (character-level dataset, e.g., Tiny Shakespeare).
- *Cite:* Markov 1913; Jelinek 1997; Chen & Goodman 1999; Jurafsky & Martin (Ch. 3).

**L12 — The Bigram Model as a Neural Network**
- *Why:* Unifying counting and gradient-based learning.
- *Math:* One-hot encoding, logits, softmax, NLL loss, equivalence of the trained network to the count table, regularization as smoothing.
- *GPT-2 Connection:* `logits → softmax → cross_entropy`, exactly GPT-2's output head.
- *Cite:* Bishop 2006; Goodfellow et al. 2016.

**L13 — Embeddings and the Neural Probabilistic Language Model (MLP)**
- *Why:* Bengio et al. (2003) and the birth of neural language modeling; embeddings in search, recommendations, genomics.
- *Math:* Embedding lookup as matrix indexing, context windows, MLP with hidden layer, the curse of dimensionality argument.
- *GPT-2 Connection:* `wte` (token embedding table) and the MLP sub-block.
- *Cite:* Bengio et al. 2003; Mikolov et al. 2013.

**L14 — Training Dynamics: Activations and Initialization**
- *Why:* Why deep nets "didn't work" before ~2010.
- *Math:* Sigmoid/tanh saturation, ReLU, GELU; variance propagation; Xavier/Glorot and Kaiming/He initialization; vanishing/exploding gradients; diagnosing activation and gradient statistics.
- *GPT-2 Connection:* GPT-2 uses GELU and a scaled residual init ($1/\sqrt{N_{\text{layers}}}$).
- *Cite:* Glorot & Bengio 2010; He et al. 2015; Hendrycks & Gimpel 2016; Radford et al. 2019.

**L15 — Normalization and Residual Connections**
- *Why:* ResNet (2015) made 100+ layer nets trainable; LayerNorm made transformers stable.
- *Math:* BatchNorm vs. LayerNorm (mean, variance, learnable $\gamma,\beta$), residual connections as gradient highways.
- *GPT-2 Connection:* `ln_1`, `ln_2`, `ln_f`, and the residual stream.
- *Cite:* Ioffe & Szegedy 2015; Ba et al. 2016; He et al. 2016.

**L16 — Generalization: Overfitting, Regularization, and Evaluation**
- *Why:* The bias–variance tradeoff from statistics to deep learning.
- *Math:* Train/val/test splits, dropout, weight decay ($L_2$), early stopping, perplexity as evaluation.
- *GPT-2 Connection:* Dropout locations in GPT-2; why large-scale pretraining rarely overfits.
- *Cite:* Srivastava et al. 2014; Krogh & Hertz 1992; Goodfellow et al. 2016 (Ch. 7).

**L17 — Tokenization: Byte Pair Encoding**
- *Why:* Gage's 1994 compression algorithm repurposed for NMT (Sennrich 2016); Unicode and UTF-8.
- *Math/Algorithms:* Character vs. word vs. subword vocabularies, BPE merge algorithm, byte-level BPE, complexity, vocabulary size tradeoffs.
- *GPT-2 Connection:* Build GPT-2's tokenizer (50,257 tokens, regex pre-split) and verify against `tiktoken`.
- *Cite:* Gage 1994; Sennrich et al. 2016; Radford et al. 2019.

**L18 — Sequence Models and Their Limits: RNNs, LSTMs, Seq2Seq**
- *Why:* Elman networks, LSTMs in speech and translation (2014–2017).
- *Math:* Recurrence, backprop through time, vanishing gradients in time, LSTM gating, the encoder bottleneck.
- *GPT-2 Connection:* The problem attention solves: parallelism and long-range dependencies.
- *Cite:* Elman 1990; Hochreiter & Schmidhuber 1997; Sutskever et al. 2014; Cho et al. 2014.

**L19 — Workshop & Review: Module 2**

**L20 — GR2** (Lessons 11–18)

### Module 3 — The Transformer (L21–L31)

**L21 — Attention I: Soft Lookup and Scaled Dot-Product Attention**
- *Why:* Bahdanau et al. (2015) for translation; attention in vision, protein folding (AlphaFold), and speech today.
- *Math:* Queries, keys, values; attention as a weighted average; scaled dot-product; why $\sqrt{d_k}$ (variance argument).
- *GPT-2 Connection:* The core equation $\mathrm{softmax}(QK^\top/\sqrt{d_k})V$.
- *Cite:* Bahdanau et al. 2015; Vaswani et al. 2017.

**L22 — Attention II: Self-Attention and Causal Masking**
- *Math:* Self-attention, lower-triangular masks, $-\infty$ before softmax, the matrix "weighted aggregation" trick, worked $T=4$ example by hand.
- *GPT-2 Connection:* Autoregressive (decoder-only) attention; the `bias`/mask buffer.
- *Cite:* Vaswani et al. 2017; Radford et al. 2018.

**L23 — Multi-Head Attention**
- *Math:* Per-head projections, splitting $C=n_{\text{head}}\cdot d_{\text{head}}$, reshape/transpose gymnastics, output projection, $O(T^2 d)$ cost.
- *GPT-2 Connection:* `c_attn` (fused QKV) and `c_proj`; 12 heads × 64 dims.
- *Cite:* Vaswani et al. 2017.

**L24 — Positional Information**
- *Why:* Attention is permutation-invariant—order must be injected.
- *Math:* Sinusoidal encodings, learned absolute embeddings, relative/rotary (RoPE) as a modern contrast.
- *GPT-2 Connection:* `wpe`, 1024 learned positions.
- *Cite:* Vaswani et al. 2017; Shaw et al. 2018; Su et al. 2024 (RoFormer).

**L25 — The Transformer Block and the Residual Stream**
- *Math:* Pre-LN vs. Post-LN, the MLP (4× expansion, GELU), the residual stream as a communication channel.
- *GPT-2 Connection:* `Block = x + attn(ln_1(x)); x + mlp(ln_2(x))`.
- *Cite:* Xiong et al. 2020; Elhage et al. 2021; Vaswani et al. 2017.

**L26 — The GPT Architecture: From GPT-1 to GPT-2**
- *Why:* Unsupervised pretraining (GPT-1, 2018), zero-shot behavior (GPT-2, 2019), the staged-release debate.
- *Math:* Full forward pass, parameter counting to 124M by hand, weight tying, model configs (124M/350M/774M/1.5B).
- *GPT-2 Connection:* `GPT`, `GPTConfig`, `lm_head` tied to `wte`.
- *Cite:* Radford et al. 2018, 2019; Press & Wolf 2017.

**L27 — Build Session I: Assembling GPT-2 and Loading OpenAI's Weights**
- Implement the full model in our package with HuggingFace-compatible parameter names; load the official checkpoint; match reference logits to $10^{-5}$.
- *Cite:* Radford et al. 2019; Wolf et al. 2020; Karpathy *nanoGPT* (influence).

**L28 — Decoding: How a Language Model Generates Text**
- *Why:* Degenerate repetition and the search for "human-like" text.
- *Math:* Greedy, beam search, temperature scaling, top-$k$, nucleus (top-$p$) sampling; KV-cache complexity.
- *GPT-2 Connection:* `generate()` method.
- *Cite:* Fan et al. 2018; Holtzman et al. 2020.

**L29 — Optimizers and Schedules for Transformers**
- *Math:* Momentum, RMSProp, Adam (bias correction), AdamW (decoupled weight decay), warmup + cosine decay, gradient clipping.
- *GPT-2 Connection:* The optimizer configuration used to pretrain our model.
- *Cite:* Polyak 1964; Kingma & Ba 2015; Loshchilov & Hutter 2017, 2019; Pascanu et al. 2013; Goyal et al. 2017.

**L30 — Workshop & Review: Module 3**

**L31 — GR3** (Lessons 21–29)

### Module 4 — Training GPT-2 at Scale (L32–L41)

**L32 — Data for Pretraining**
- *Why:* WebText → OpenWebText → FineWeb; data quality as the hidden variable.
- *Topics:* Dataset construction, filtering, deduplication, tokenizing and sharding, efficient data loaders, train/val hygiene.
- *Cite:* Radford et al. 2019; Gokaslan & Cohen 2019; Penedo et al. 2024; Lee et al. 2022 (dedup).

**L33 — Efficient Training I: GPUs, FLOPs, and Precision**
- *Math:* FLOP counting ($\approx 6ND$), memory accounting (params, grads, optimizer state, activations), floating-point formats (fp32/tf32/bf16/fp16), mixed precision.
- *Cite:* Micikevicius et al. 2018; Kaplan et al. 2020; NVIDIA architecture whitepaper.

**L34 — Efficient Training II: FlashAttention, Compilation, and Parallelism**
- *Topics:* Memory hierarchy and kernel fusion, FlashAttention, `torch.compile`, gradient accumulation, Distributed Data Parallel.
- *Cite:* Dao et al. 2022; Li et al. 2020 (PyTorch DDP); Ansel et al. 2024 (PyTorch 2).

**L35 — Scaling Laws**
- *Why:* How labs decide model size and data budgets.
- *Math:* Power laws, log–log fits, Kaplan vs. Chinchilla compute-optimal allocation; budgeting our own 124M run.
- *Cite:* Kaplan et al. 2020; Hoffmann et al. 2022.

**L36 — Build Session II: Pretraining Our GPT-2**
- Launch a from-scratch pretraining run of a scaled-down GPT-2 config on a single GPU/Colab; monitor loss, grad norms, LR; checkpointing and resumption.
- *Cite:* Radford et al. 2019; Karpathy *llm.c* (influence).

**L37 — Evaluating Language Models**
- *Math/Topics:* Validation loss/perplexity, zero-shot multiple choice scoring by likelihood, HellaSwag, benchmark contamination.
- *GPT-2 Connection:* Compare our model vs. OpenAI's 124M checkpoint.
- *Cite:* Zellers et al. 2019; Radford et al. 2019; Liang et al. 2023 (HELM).

**L38 — From Base Model to Assistant: Fine-Tuning and Alignment**
- *Topics:* Supervised fine-tuning, instruction tuning, RLHF, DPO, parameter-efficient fine-tuning (LoRA); fine-tune our GPT-2 on a small task.
- *Cite:* Wei et al. 2022; Christiano et al. 2017; Ouyang et al. 2022; Rafailov et al. 2023; Hu et al. 2022.

**L39 — Interpretability, Limitations, and Responsible Release**
- *Topics:* Logit lens, attention-pattern analysis, induction heads, hallucination, bias, GPT-2's staged release.
- *Cite:* nostalgebraist 2020; Olsson et al. 2022; Bender et al. 2021; Solaiman et al. 2019.

**L40 — Capstone Workshop**

**L41 — Capstone Presentations** (cumulative final exam/TEE held outside the 41 lessons)

---

## 3. Assessment Plan

Formats copied from CS471 (`../CS 471 Files/`):

| Type | Format | Versions | Delivered as |
|---|---|---|---|
| **Homework (lab)** | Jupyter notebook "Operation …" lab, Student + Instructor versions; 20-question Blackboard import (`.txt`) + instructor guide | Student / Instructor | `.ipynb`, `.txt`, `.docx` |
| **Quiz** | 10 min, 30 pts, conceptual (5 MC, 2 matching, 3 short answer) | A / B (+ Student copies) | LaTeX → PDF |
| **GR** | Written exam with computation + concept | A / B + solutions + study guide | LaTeX → PDF |
| **Worksheet** | In-class problems | Worksheet + Solutions | LaTeX → PDF |
| **Examples** | Per-lesson practice with hidden solutions (`<details>`) | — | Markdown in book (`exercises/LNN.md`) |

### Homework (8 labs — each adds to `gpt2_from_scratch/`)

| HW | Lessons | Lab deliverable |
|---|---|---|
| HW1 | L02–L05 | Shapes, matmul, gradients, softmax/cross-entropy in NumPy |
| HW2 | L06–L08 | Scalar autograd engine; train a tiny MLP; gradient check vs. PyTorch |
| HW3 | L11–L13 | Bigram (counting + neural) and MLP character LM |
| HW4 | L14–L17 | Training diagnostics (init/norm) + BPE tokenizer verified against `tiktoken` |
| HW5 | L21–L24 | Causal multi-head self-attention module with shape tests |
| HW6 | L25–L28 | Full GPT-2; load OpenAI weights; implement sampling strategies |
| HW7 | L29, L32–L34 | Production training loop: AdamW, schedule, data loader, mixed precision, grad accumulation |
| HW8 | L35–L37 | Scaling-law experiment on small models + evaluation harness |

### Quizzes (8)

| Quiz | Lessons | | Quiz | Lessons |
|---|---|---|---|---|
| Q1 | L01–L04 | | Q5 | L21–L24 |
| Q2 | L05–L08 | | Q6 | L25–L29 |
| Q3 | L11–L14 | | Q7 | L32–L35 |
| Q4 | L15–L18 | | Q8 | L36–L39 |

### Graded Reviews

| GR | Lesson | Coverage |
|---|---|---|
| GR1 | L10 | L01–L08 |
| GR2 | L20 | L11–L18 |
| GR3 | L31 | L21–L29 |
| Capstone | L41 | Presentations of the capstone project |
| TEE | Finals period | Cumulative written exam (L01–L39), A/B versions + solutions |

### Capstone Project
Two parts, both on the student's own `gpt2_from_scratch` code:
1. **Verification:** load OpenAI's GPT-2 124M weights; match reference logits and generations; report validation perplexity and HellaSwag for the pretrained checkpoint.
2. **Pretraining:** train a scaled-down GPT-2 configuration from scratch on a single GPU/Colab; report loss curves, validation perplexity, samples, and a comparison with the 124M checkpoint, using scaling laws to extrapolate what a full run would need.

Deliverables: a written technical report and a short presentation.

---

## 4. Repository Layout (proposed)

```
AI_Engineer/
├── README.md, LICENSE, CITATION.cff, requirements.txt
├── .github/workflows/          # TeachBooks build & deploy (copy from CS471)
├── book/
│   ├── _config.yml, _toc.yml, intro.md
│   ├── references.bib          # single course-wide BibTeX (sphinxcontrib-bibtex)
│   ├── notation.md, terms.md   # per-lesson notation tables & glossary (as in CS471)
│   ├── lessons/NN/             # chapter .md + companion notebook(s)
│   ├── exercises/LNN.md        # Examples with hidden solutions
│   ├── worksheets/             # compiled worksheet PDFs + worksheets.md index
│   └── figures/
├── gpt2_from_scratch/          # course codebase grown lesson by lesson (+ tests/)
├── latex/
│   ├── course.sty              # shared preamble, macros, notation (\vect, \R, etc.)
│   └── worksheets/             # LNN_worksheet.tex, LNN_worksheet_solutions.tex
└── slides/                     # lesson decks
```

**Instructor-only material** (HW instructor notebooks, quiz/GR sources and solutions) lives outside this repo in `../AI Engineer Files/` (mirroring CS471's `CS 471 Files/`), so solutions are never published by the book's deploy workflow. Worksheet solutions *are* published, as in CS471.

**Citations:** one `references.bib`; chapters cite with `{footcite:p}` / `{footcite:t}` and end with `{footbibliography}`, so each chapter has its own reference list without duplicate-citation conflicts. `references.md` lists every work. Every definition, theorem, algorithm, and historical claim carries a citation. LaTeX worksheets/GRs share the same `.bib` via `biblatex`.

**Requirements additions over CS471:** `torch`, `tiktoken`, `transformers` (weight loading/verification only), `datasets`, `numpy`, `matplotlib`, `sphinxcontrib-bibtex`.

---

## 5. Open Decisions [DECIDE]

1. ~~**Compute for the capstone.**~~ **DECIDED (2026-11-20):** Students load OpenAI's GPT-2 124M weights into their own implementation to prove it is correct, then pretrain a **scaled-down configuration** of the same architecture (e.g., 6 layers × 6 heads × 384 dims on a TinyStories or FineWeb-Edu subset) on a single GPU or Colab. The full 124M/10B-token run is presented in lecture as a worked compute budget (L33/L35), not run by students.
2. ~~**Lesson length.**~~ **DECIDED:** 55-minute lessons. Each chapter targets ~10 min "Why", ~25 min math + worked examples, ~15 min GPT-2 Connection/code demo, ~5 min wrap-up. Build sessions (L27, L36) begin in class and finish in the associated HW; chapter text can go deeper than lecture time allows, with the lecture covering the core.
3. ~~**Lesson 41.**~~ **DECIDED:** Capstone presentations. A cumulative final exam (TEE) is held outside the 41 lessons.
4. ~~**Framing/theme.**~~ **DECIDED:** Military/operational framing, as in CS471 ("Operation …" labs, tactical applications in examples). Chapter "Why" sections still give the general scientific history and current uses.
5. **Slides:** PowerPoint (as in CS471) or LaTeX Beamer generated from the same source as the chapters. *(open)*
6. ~~**Prerequisites.**~~ **DECIDED:** No linear algebra prerequisite; keep the full two-lesson review (L02–L03).

---

## 6. Proposed Build Order

1. ✅ Scaffold repo (TeachBooks config, TOC with 41 chapters, `course.sty`, `references.bib` seeded with all citations above, chapter template). *(2026-11-23)*
2. ✅ Write **one exemplar chapter end-to-end**: L22 Self-Attention and Causal Masking, with notebook, Examples page, worksheet, quiz items, and `gpt2_from_scratch/attention.py` + tests. *(2026-11-23; awaiting style review)*
3. Produce Module 1 → 4 in order, with each module's HW, quizzes, worksheets, and GR built alongside its chapters.

## Key References (seed for `references.bib`)
Textbooks: Goodfellow, Bengio & Courville (2016) *Deep Learning*; Bishop (2006); Jurafsky & Martin (3rd ed. draft); Strang (2023) *Introduction to Linear Algebra* 6e; Deisenroth, Faisal & Ong (2020) *Mathematics for Machine Learning*; Cover & Thomas (2006); Prince (2023) *Understanding Deep Learning*.
Primary papers: as cited per lesson above. Software influences acknowledged: Karpathy's *micrograd*, *nanoGPT*, *llm.c*, and *Neural Networks: Zero to Hero*.
