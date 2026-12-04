# L17: Tokenization: Byte Pair Encoding

:::{admonition} Chapter under development
:class: warning
This chapter has not been written yet. The planned content from the course plan is below.
:::

- *Why:* Gage's 1994 compression algorithm repurposed for NMT (Sennrich 2016); Unicode and UTF-8.
- *Math/Algorithms:* Character vs. word vs. subword vocabularies, BPE merge algorithm, byte-level BPE, complexity, vocabulary size tradeoffs.
- *GPT-2 Connection:* Build GPT-2's tokenizer (50,257 tokens, regex pre-split) and verify against `tiktoken`.
- *Cite:* Gage 1994; Sennrich et al. 2016; Radford et al. 2019.

## On the Course Map

:::{figure} ../../figures/gpt2_map/L17.svg
:class: dark-light
:name: map-l17
:width: 100%

Where this lesson sits on the GPT-2 course map ({ref}`introduced in Lesson 1 <course-map>`). Highlighted parts are this lesson's focus.
:::
