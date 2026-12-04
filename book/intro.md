(intro)=
# AI Engineering: Building GPT-2 From First Principles

This course teaches the mathematics, algorithms, and engineering needed to build a large language model, and then uses them to build one. By the final lesson, every student will have written a complete **GPT-2** {footcite:p}`radford2019language` in PyTorch from an empty file. They will prove it correct by loading OpenAI's published weights into it, and then pretrain a scaled-down version from scratch.

Each topic is introduced with the question *"What piece of GPT-2 does this give us?"* The code written in each lesson is added to a single course package, `gpt2_from_scratch`, so the model grows one lesson at a time.

**Prerequisites:** Programming in Python, Calculus I, and an introductory statistics course. Linear algebra is reviewed from the beginning.

## Course Roadmap

```{mermaid}
flowchart LR
    M1["Module 1<br/>Math & Machinery<br/>L01–L10"] --> M2["Module 2<br/>Neural Language Models<br/>L11–L20"]
    M2 --> M3["Module 3<br/>The Transformer<br/>L21–L31"]
    M3 --> M4["Module 4<br/>Training GPT-2 at Scale<br/>L32–L41"]
    M1 -.- D1["autograd engine"]
    M2 -.- D2["MLP language model<br/>+ BPE tokenizer"]
    M3 -.- D3["GPT-2 that loads<br/>OpenAI's weights"]
    M4 -.- D4["GPT-2 pretrained<br/>from scratch"]
```

Lesson 1 introduces the **course map**, a single figure of GPT-2 that every chapter zooms into to show which piece of the model it builds ({ref}`course-map`).

## How Each Chapter Is Organized

| Section | What you will find |
| --- | --- |
| **Why This Matters** | Where the idea came from, and where it is used today in science and technology |
| **Lesson Objectives** | What you should be able to do after the lesson |
| **The Math** | Definitions, derivations, and citations to the original sources |
| **Worked Examples** | Numbered examples you can follow by hand |
| **GPT-2 Connection** | Exactly where the concept appears inside GPT-2, with a zoomed view of the course map |
| **Code** | A companion notebook and the module it adds to `gpt2_from_scratch` |
| **Summary & References** | Key points, glossary terms, and the works cited |

Practice problems with hidden solutions are in the **Examples** section. In-class worksheets are in the **Worksheets** section.

## Assessments

* **Homework labs:** Eight Jupyter labs, each adding a component to the course codebase.
* **Quizzes:** Eight short conceptual quizzes.
* **Graded Reviews (GRs):** GR1 (L10), GR2 (L20), GR3 (L31), and a cumulative final exam.
* **Capstone:** Verify your GPT-2 against OpenAI's weights, pretrain a scaled-down model, and present your results (L41).

## Acknowledgements

The build-from-scratch sequence draws on Andrej Karpathy's open-source projects *micrograd*, *nanoGPT*, and *llm.c* {footcite:p}`karpathy2020micrograd,karpathy2022nanogpt,karpathy2024llmc`.

## References

:::{footbibliography}
:::
