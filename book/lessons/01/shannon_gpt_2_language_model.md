(lesson-01)=
# L01: From Shannon to GPT-2: What Is a Language Model?

:::{admonition} Chapter under development
:class: warning
This chapter has not been written yet. The planned content from the course plan is below. The **Course Map** section is complete.
:::

- *Why:* Shannon's 1948/1951 work on predicting English text; Markov's 1913 letter-sequence analysis of *Eugene Onegin*; the arc to GPT-2 (2019) and modern LLMs.
- *Math:* Language modeling as next-token prediction; chain rule of probability $P(x_1..x_T)=\prod_t P(x_t\mid x_{<t})$.
- *GPT-2 Connection:* The whole course roadmap; download and run pretrained GPT-2 as a black box we will open up.
- *Notebook:* Environment setup (Python, NumPy, PyTorch), sampling from pretrained GPT-2.
- *Cite:* Shannon 1948, 1951; Markov 1913; Radford et al. 2019; Jurafsky & Martin.

(course-map)=
## The Course Map

Everything in this course is a piece of one machine. The figure below is that machine: GPT-2 (124M), the model released by OpenAI in 2019 {footcite:p}`radford2019language`, drawn at three levels of zoom. We will come back to it in every chapter. Each chapter opens a zoomed-in view of the map with the parts that lesson builds outlined in orange and everything else faded, so you always know which piece of GPT-2 you are working on and how it connects to the rest.

:::{figure} ../../figures/gpt2_map/gpt2_map.svg
:class: dark-light
:name: fig-gpt2-map
:width: 100%

The GPT-2 course map. **Panel A** is the whole model, **panel B** zooms into one of its 12 Transformer blocks, and **panel C** zooms into the attention inside that block. Data flows from the bottom of each panel to the top. Architecture after Radford et al. {footcite:p}`radford2019language` and the original GPT-2 source code {footcite:p}`openai2019gpt2code`.
:::

### How to Read the Map

**Follow one sentence through panel A.** The text "The cat sat on the" enters at the bottom. The tokenizer ① splits it into $T$ integer token ids. Each id selects a row of the token-embedding matrix ②, and each position $1, \dots, T$ selects a row of the position-embedding matrix ③. Their sum is a $T \times C$ matrix, $h^{(0)}$, with one vector of width $C = 768$ per token. That matrix is the start of the **residual stream** ⑧, the green line. It passes up through 12 identical Transformer blocks ④, a final LayerNorm ⑤, and the LM head ⑨, which turns each token's vector into $V = 50{,}257$ scores, one for every token in the vocabulary. The softmax ⑩ converts those scores into a probability distribution over the next token. During training, the objective ⑪ compares that distribution with the token that actually came next, and the training loop ⑫ (red, dashed) adjusts every blue box to do better. During generation, ⑪ samples a token instead, appends it to the input, and repeats (grey, dotted).

**Panel B is one block.** Each block reads from the residual stream twice and writes back twice. First it normalizes ⑤ and applies causal self-attention ⑥, which lets each token gather information from the tokens before it. Then it normalizes again and applies the MLP ⑦, which processes each token on its own. Each result is *added* (⊕) to the stream, never substituted for it.

**Panel C is attention.** Each token's vector is projected into a query $Q$, key $K$, and value $V$ ⑥a, split across 12 heads ⑥b, compared by dot products ⑥c, masked so no token can see the future ⑥d, normalized into weights ⑥e, used to average the values ⑥f, and merged back together ⑥g–⑥h.

### Conventions That Never Change

| Mark | Meaning |
| --- | --- |
| ① – ⑫ | Fixed component numbers. "⑥" means causal self-attention in every chapter, quiz, and slide. |
| ⑥a – ⑥h, ⑦a – ⑦c | Parts inside a component. |
| Blue box | Has learned weights, updated by the training loop ⑫. |
| White box | A fixed operation with no weights. |
| Yellow box | LayerNorm ⑤ (it has a small number of learned weights of its own). |
| Grey box | A tensor (data), not an operation. |
| Green line, ⊕ | The residual stream ⑧ and the additions into it. |
| `(B, T, C)` | Tensor shape on that arrow. $B$ batch, $T$ tokens, $C = 768$, $H = 12$ heads, $d_k = 64$, $V = 50{,}257$. |
| `c_attn`, `c_proj` | Names of the matching weights in OpenAI's checkpoint, which we load in Lesson 27. |
| Orange outline | This lesson's focus (in the zoomed views). |

Symbols on the map are the ones used in the text. The full list is in the {doc}`Notation Reference <../../notation>`.

### Where Each Lesson Lands

| # | Component | Built or explained in |
| --- | --- | --- |
| ① | Tokenizer (BPE) | L17, L32 |
| ② | Token embedding $W_{te}$ | L02, L12, L13 |
| ③ | Position embedding $W_{pe}$ | L24 |
| ④ | Transformer block ×12 | L25, L26, L35 |
| ⑤ | LayerNorm | L15, L26 |
| ⑥ | Causal multi-head self-attention | L21, L22, L23, L34, L39 |
| ⑦ | MLP (feed-forward) with GELU | L13, L14 |
| ⑧ | Residual stream | L15, L25, L39 |
| ⑨ | LM head (tied to ②) | L12, L26 |
| ⑩ | Softmax over the vocabulary | L05, L11 |
| ⑪ | Next-token objective: loss and sampling | L05, L16, L28, L37 |
| ⑫ | Training loop: backpropagation and AdamW | L04, L06, L07, L08, L29, L36, L38 |

The linear-algebra and calculus lessons (L02–L08) do not build one box; they supply the operations inside all of them. Their map views highlight every place those operations occur. In Lesson 27 every box is filled with OpenAI's trained weights, and in Lesson 36 we train every blue box ourselves.

## References

:::{footbibliography}
:::
