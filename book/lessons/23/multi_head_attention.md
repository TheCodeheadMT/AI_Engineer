# L23: Multi-Head Attention

:::{admonition} Chapter under development
:class: warning
This chapter has not been written yet. The planned content from the course plan is below.
:::

- *Math:* Per-head projections, splitting $C=n_{\text{head}}\cdot d_{\text{head}}$, reshape/transpose gymnastics, output projection, $O(T^2 d)$ cost.
- *GPT-2 Connection:* `c_attn` (fused QKV) and `c_proj`; 12 heads × 64 dims.
- *Cite:* Vaswani et al. 2017.

## On the Course Map

:::{figure} ../../figures/gpt2_map/L23.svg
:class: dark-light
:name: map-l23
:width: 60%

Where this lesson sits on the GPT-2 course map ({ref}`introduced in Lesson 1 <course-map>`). Highlighted parts are this lesson's focus.
:::
