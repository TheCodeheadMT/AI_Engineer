# L15: Normalization and Residual Connections

:::{admonition} Chapter under development
:class: warning
This chapter has not been written yet. The planned content from the course plan is below.
:::

- *Why:* ResNet (2015) made 100+ layer nets trainable; LayerNorm made transformers stable.
- *Math:* BatchNorm vs. LayerNorm (mean, variance, learnable $\gamma,\beta$), residual connections as gradient highways.
- *GPT-2 Connection:* `ln_1`, `ln_2`, `ln_f`, and the residual stream.
- *Cite:* Ioffe & Szegedy 2015; Ba et al. 2016; He et al. 2016.

## On the Course Map

:::{figure} ../../figures/gpt2_map/L15.svg
:class: dark-light
:name: map-l15
:width: 60%

Where this lesson sits on the GPT-2 course map ({ref}`introduced in Lesson 1 <course-map>`). Highlighted parts are this lesson's focus.
:::
