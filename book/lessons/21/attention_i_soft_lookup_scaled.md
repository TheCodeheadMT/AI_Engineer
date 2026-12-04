# L21: Attention I: Soft Lookup and Scaled Dot-Product Attention

:::{admonition} Chapter under development
:class: warning
This chapter has not been written yet. The planned content from the course plan is below.
:::

- *Why:* Bahdanau et al. (2015) for translation; attention in vision, protein folding (AlphaFold), and speech today.
- *Math:* Queries, keys, values; attention as a weighted average; scaled dot-product; why $\sqrt{d_k}$ (variance argument).
- *GPT-2 Connection:* The core equation $\mathrm{softmax}(QK^\top/\sqrt{d_k})V$.
- *Cite:* Bahdanau et al. 2015; Vaswani et al. 2017.

## On the Course Map

:::{figure} ../../figures/gpt2_map/L21.svg
:class: dark-light
:name: map-l21
:width: 60%

Where this lesson sits on the GPT-2 course map ({ref}`introduced in Lesson 1 <course-map>`). Highlighted parts are this lesson's focus.
:::
