# L14: Training Dynamics: Activations and Initialization

:::{admonition} Chapter under development
:class: warning
This chapter has not been written yet. The planned content from the course plan is below.
:::

- *Why:* Why deep nets "didn't work" before ~2010.
- *Math:* Sigmoid/tanh saturation, ReLU, GELU; variance propagation; Xavier/Glorot and Kaiming/He initialization; vanishing/exploding gradients; diagnosing activation and gradient statistics.
- *GPT-2 Connection:* GPT-2 uses GELU and a scaled residual init ($1/\sqrt{N_{\text{layers}}}$).
- *Cite:* Glorot & Bengio 2010; He et al. 2015; Hendrycks & Gimpel 2016; Radford et al. 2019.

## On the Course Map

:::{figure} ../../figures/gpt2_map/L14.svg
:class: dark-light
:name: map-l14
:width: 60%

Where this lesson sits on the GPT-2 course map ({ref}`introduced in Lesson 1 <course-map>`). Highlighted parts are this lesson's focus.
:::
