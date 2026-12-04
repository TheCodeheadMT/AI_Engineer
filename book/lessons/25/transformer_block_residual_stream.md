# L25: The Transformer Block and the Residual Stream

:::{admonition} Chapter under development
:class: warning
This chapter has not been written yet. The planned content from the course plan is below.
:::

- *Math:* Pre-LN vs. Post-LN, the MLP (4× expansion, GELU), the residual stream as a communication channel.
- *GPT-2 Connection:* `Block = x + attn(ln_1(x)); x + mlp(ln_2(x))`.
- *Cite:* Xiong et al. 2020; Elhage et al. 2021; Vaswani et al. 2017.

## On the Course Map

:::{figure} ../../figures/gpt2_map/L25.svg
:class: dark-light
:name: map-l25
:width: 60%

Where this lesson sits on the GPT-2 course map ({ref}`introduced in Lesson 1 <course-map>`). Highlighted parts are this lesson's focus.
:::
