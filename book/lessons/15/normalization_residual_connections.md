# L15: Normalization and Residual Connections

:::{admonition} Chapter under development
:class: warning
This chapter has not been written yet. The planned content from the course plan is below.
:::

- *Why:* ResNet (2015) made 100+ layer nets trainable; LayerNorm made transformers stable.
- *Math:* BatchNorm vs. LayerNorm (mean, variance, learnable $\gamma,\beta$), residual connections as gradient highways.
- *GPT-2 Connection:* `ln_1`, `ln_2`, `ln_f`, and the residual stream.
- *Cite:* Ioffe & Szegedy 2015; Ba et al. 2016; He et al. 2016.
