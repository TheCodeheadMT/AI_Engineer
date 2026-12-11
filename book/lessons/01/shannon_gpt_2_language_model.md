(lesson-01)=
# ☑️ L01: From Shannon to GPT-2: What Is a Language Model?

GPT-2 does one thing. It reads a stretch of text and gives a probability to every token that could come next. Everything else it appears to do, from answering a question to finishing a story, comes from repeating that one step: pick a token from the distribution, add it to the text, and predict again. A model that assigns probabilities to text this way is a {term}`Language Model`. This lesson defines one, builds the simplest kind by counting the radio log of the {ref}`Watchtower Net <watchtower-net>`, and uses it to generate new reports. By the end you will have a working language model of seven tokens, and you will know why GPT-2 needs 124 million parameters to do the same job for English.

:::{admonition} Lesson Objectives
:class: note

* Define a language model as a probability distribution over token sequences, and state the next-token prediction task.
* Estimate a next-token distribution from a corpus by counting, for contexts of different lengths.
* Compute the probability of a sequence with the chain rule, and explain what is lost when the context is cut to one token.
* Generate text by sampling from next-token distributions, and contrast sampling with greedy decoding.
* Locate the output distribution and the next-token objective on the course map, and run the pretrained GPT-2 as a black box.
:::

<br>

<hr width="100%" size="4" color="black">

## Why This Matters

:::{admonition} Background: Predicting the Next Letter, 1913 to 2019
:class: seealso

On 23 January 1913, Andrei Markov stood before the Imperial Academy of Sciences in St. Petersburg and talked about a poem. He had taken the first 20,000 letters of Pushkin's *Eugene Onegin*, stripped out spaces and punctuation, and sorted every letter by hand into vowels and consonants {footcite:p}`markov2006example`. His point was a quarrel with a rival, Pavel Nekrasov, who had argued that the law of large numbers only holds for independent events. Markov showed that the letters were not independent. He counted 1,104 pairs of consecutive vowels, where independent letters would have produced about 3,731, so a vowel made the next letter much more likely to be a consonant. Yet the averages still settled down. The chain of dependent events he described now carries his name {footcite:p}`hayes2013first`.

Thirty-five years later, Claude Shannon at Bell Labs turned Markov's chains into a way to *generate* text. In his 1948 paper on communication he built a series of approximations to English. The first used random letters. The next drew letters with their English frequencies, then chose each letter by the one or two letters before it, and finally chose whole words, first by their frequency and then by the word before them. The word-pair version already produced phrases like "attack on an English writer that the character of this" {footcite:p}`shannon1948mathematical`. Each step used more of what came before, and each step sounded more like English.

In 1951 Shannon measured how predictable English is by asking a person to guess a hidden passage one letter at a time, counting the 26 letters and the space as 27 symbols. In one test the subject guessed 89 of 129 letters, 69%, on the first try. From experiments like this he estimated that once about 100 letters of context are known, English carries something of the order of one bit of information per letter, about 75% redundancy {footcite:p}`shannon1951prediction`.

Counting stayed the main method for decades. In the 1970s and 1980s Frederick Jelinek's group at IBM built speech recognizers around tables of word-sequence counts, which picked the most likely words among those that sounded alike {footcite:p}`jelinek1997statistical`. The tables had a limit that Shannon's ladder already showed: every extra word of context multiplies the number of entries, and most of them are never seen. In 2003 Bengio and colleagues replaced the table with a neural network that learns a vector for each word, so that similar contexts could share what they learned {footcite:p}`bengio2003neural`.

In February 2019 OpenAI described GPT-2, a 1.5-billion-parameter Transformer trained to predict the next token on about 40 GB of web text {footcite:p}`radford2019language`. Citing the risk of misuse, OpenAI first released only its smallest version, 124M (labelled 117M at the time), and released the larger versions in stages, the largest in November 2019 {footcite:p}`solaiman2019release`. The 124M model is the one this course builds. Its task is the one Markov and Shannon worked on: given what came before, what comes next?
:::

:::{admonition} Applications
:class: tip

- **Prediction as compression.** In September 2023, researchers at Google DeepMind used a large language model as a general-purpose compressor. Chinchilla 70B, trained mostly on text, shrank ImageNet image patches to 43.4% of their raw size and LibriSpeech audio to 16.4%, ahead of PNG and FLAC {footcite:p}`deletang2024language`. The model predicts each next byte, and an arithmetic coder spends few bits on bytes it predicted well.
- **Chat assistants for the military workforce.** On 9 December 2025 the Department of War launched GenAI.mil, a department-wide generative AI platform for military personnel, civilians and contractors, with Google's Gemini for Government as its first model {footcite:p}`dow2025genaimil`. Every reply from a chat model of this kind is built by the loop in this lesson: predict a distribution over the next token, pick one, append it, and predict again.
- **Speech recognition.** Recognizers still rank the candidate transcriptions of a sound with a language model, as Jelinek's group did with counts {footcite:p}`jurafsky2025speech`.
:::

<br>

<hr width="100%" size="4" color="black">

## What Is a Language Model?

### Text as a Sequence of Tokens

A model cannot read characters the way we do, so text is first cut into {term}`Token`s, units from a fixed vocabulary, each with an integer id {footcite:p}`jurafsky2025speech`. GPT-2's vocabulary has $V = 50{,}257$ tokens, most of them words or pieces of words (Lesson 17). The Watchtower Net uses seven tokens, six words and an end marker:

| id | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| token | `contact` | `clear` | `north` | `south` | `armor` | `over` | `<eot>` |

A text is a sequence of tokens $x_1, x_2, \dots, x_T$. The special token `<eot>` marks the end of a transmission, as GPT-2's `<|endoftext|>` marks the end of a document. The {term}`Corpus`, the text we learn from {footcite:p}`jurafsky2025speech`, is the Watchtower log:

```text
1  contact north armor over
2  contact south armor over
3  contact north armor over
4  clear north over
5  clear south over
6  contact north armor over
```

### The Definition

A **language model** assigns a probability $P(x_1, \dots, x_T)$ to every possible sequence of tokens, with all the probabilities adding up to 1 {footcite:p}`jurafsky2025speech`. A good language model gives high probability to sequences that look like real text and low probability to the rest. For the Watchtower Net, "contact north armor over" should be likely, and "armor contact over north" should be close to impossible.

Listing a probability for every sequence is hopeless, even for seven words. A language model instead answers a smaller question again and again: given the tokens so far, what is the probability of each possible next token? This is {term}`Next-Token Prediction` {footcite:p}`jurafsky2025speech`, and it is the whole of GPT-2's job. The output is a distribution over the vocabulary,

$$
P(x_t = w \mid x_1, \dots, x_{t-1}) \quad \text{for every token } w \text{ in the vocabulary},
$$

a list of $V$ non-negative numbers that add up to 1. The tokens the model has already seen are its {term}`Context` {footcite:p}`jurafsky2025speech`.

<br>

<hr width="100%" size="4" color="black">

## Next-Token Prediction by Counting

The oldest way to estimate a next-token distribution is to count. Find every place in the corpus where the context occurs, see which token came next each time, and divide by the number of places:

$$
P(w \mid \text{context}) \approx \frac{\operatorname{count}(\text{context followed by } w)}{\operatorname{count}(\text{context})}.
$$

This relative frequency is the maximum-likelihood estimate of the distribution {footcite:p}`jurafsky2025speech`. It is the model Markov built by hand, with vowels and consonants as the tokens.

> **Example 1.1 - Next-Word Distributions From the Log**
>
> Treat the start of each transmission as the context `<eot>`, as it is in the token stream, and count.
>
> 1. **Start of a transmission.** Six transmissions start; four begin with `contact` and two with `clear`. So $P(\texttt{contact} \mid \text{start}) = \tfrac46 = 0.667$ and $P(\texttt{clear} \mid \text{start}) = \tfrac26 = 0.333$.
> 2. **After `contact`.** `contact` opens four transmissions: three continue with `north`, one with `south`. So $P(\texttt{north} \mid \texttt{contact}) = \tfrac34$ and $P(\texttt{south} \mid \texttt{contact}) = \tfrac14$.
> 3. **After `contact north`.** The context occurs three times (transmissions 1, 3, 6), and `armor` follows every time: $P(\texttt{armor} \mid \texttt{contact north}) = 1$.
> 4. **After `north` alone.** `north` occurs four times. Three times `armor` follows, and once (transmission 4) `over` follows: $P(\texttt{armor} \mid \texttt{north}) = \tfrac34$, $P(\texttt{over} \mid \texttt{north}) = \tfrac14$.
>
> **Result:** The answer depends on how much context you count. With the whole transmission, `armor` after `contact north` is certain. With only the last word, `north`, the model gives `over` a 25% chance it does not deserve.

<br>

<hr width="100%" size="4" color="black">

## The Chain Rule: From Next Tokens to Whole Sequences

Next-token probabilities are enough to give a probability to a whole sequence. The {term}`Chain Rule of Probability` says that a joint probability is a product of conditionals {footcite:p}`jurafsky2025speech`:

$$
P(x_1, \dots, x_T) = P(x_1)\, P(x_2 \mid x_1)\, P(x_3 \mid x_1, x_2) \cdots P(x_T \mid x_1, \dots, x_{T-1}) = \prod_{t=1}^{T} P(x_t \mid x_{<t}),
$$

where $x_{<t}$ is shorthand for $x_1, \dots, x_{t-1}$. No assumption went into this. It is an identity of probability, so a model that gets every next-token distribution right gets the probability of every sequence right. For a transmission we include the closing `<eot>` as the last token, so that the model also predicts where a report ends.

> **Example 1.2 - The Chain Rule on a Full Transmission**
>
> Compute $P(\texttt{contact north armor over <eot>})$ from the full-context counts of Example 1.1.
>
> | $t$ | context $x_{<t}$ | $x_t$ | $P(x_t \mid x_{<t})$ |
> |---|---|---|---|
> | 1 | (start) | `contact` | $\tfrac46$ |
> | 2 | `contact` | `north` | $\tfrac34$ |
> | 3 | `contact north` | `armor` | $1$ |
> | 4 | `contact north armor` | `over` | $1$ |
> | 5 | `contact north armor over` | `<eot>` | $1$ |
>
> Multiply down the last column:
>
> $$P = \tfrac46 \cdot \tfrac34 \cdot 1 \cdot 1 \cdot 1 = \tfrac12.$$
>
> **Result:** $P = 0.5$. Three of the six transmissions in the log are "contact north armor over", so the chain rule with full context gives back the frequency in the corpus. The same calculation gives $\tfrac16$ for each of the other three reports in the log, and the four add up to 1.

<br>

<hr width="100%" size="4" color="black">

## How Far Back to Look

Counting with the full context works for the Watchtower log because the log is tiny. For real text it fails: almost every long context occurs only once in a corpus, or never, so there is nothing to count. The classic fix is the {term}`Markov Assumption`: pretend that only the last $k$ tokens matter {footcite:p}`jurafsky2025speech`,

$$
P(x_t \mid x_1, \dots, x_{t-1}) \approx P(x_t \mid x_{t-k}, \dots, x_{t-1}).
$$

With $k = 1$ this is a bigram model, the model Markov fit to *Eugene Onegin* and Shannon used for his word-pair approximation. Shannon's ladder raised $k$ step by step, and the text got better with each step. The price is size: a table with $k$ tokens of context needs a row for every one of the $V^k$ possible contexts.

> **Example 1.3 - What One Word of Context Costs**
>
> Recompute Example 1.2 with a bigram model ($k = 1$), where each factor sees only the previous word.
>
> 1. $P(\texttt{contact} \mid \text{start}) = \tfrac46$ and $P(\texttt{north} \mid \texttt{contact}) = \tfrac34$, as before.
> 2. $P(\texttt{armor} \mid \texttt{north}) = \tfrac34$. The model no longer sees `contact` and uses the distribution after `north` alone.
> 3. $P(\texttt{over} \mid \texttt{armor}) = 1$ and $P(\texttt{<eot>} \mid \texttt{over}) = 1$.
>
> $$P_{\text{bigram}} = \tfrac46 \cdot \tfrac34 \cdot \tfrac34 \cdot 1 \cdot 1 = \tfrac38 = 0.375.$$
>
> Now score a report that never appears in the log, "clear north armor over". With the full context, $P(\texttt{armor} \mid \texttt{clear north}) = 0$, so the whole product is 0. The bigram model sees only `north`:
>
> $$P_{\text{bigram}} = \tfrac26 \cdot \tfrac12 \cdot \tfrac34 \cdot 1 \cdot 1 = \tfrac18 = 0.125.$$
>
> **Result:** The bigram model takes probability away from real reports (0.375 instead of 0.5) and gives it to a report of armor after an all-clear, which the log never contains. Across the four reports the log never contains, it places $\tfrac{5}{12}$ of its probability, about 42%.

The Watchtower log was built to have this flaw. After a sector word, the right next word depends on the *first* word of the report, two tokens back. A model that looks one word back cannot learn that rule. In Lesson 11 we fit this bigram model properly. In Lesson 22 we give WT-GPT an attention head that looks back to the first word and fixes it.

<br>

<hr width="100%" size="4" color="black">

## Generating Text

A language model that predicts the next token can also write. Start with an empty context, draw a token from the next-token distribution, append it, and repeat until `<eot>` comes up. Feeding each output back in as input this way makes the model an {term}`Autoregressive Model` {footcite:p}`jurafsky2025speech`. GPT-2 generates every token of its output this way.

There are two common ways to choose the token at each step {footcite:p}`jurafsky2025speech`.

* **{term}`Greedy Decoding`** takes the most likely token every time. It always produces the same text for the same context.
* **{term}`Sampling`** draws the token at random with the model's probabilities, so a token with probability 0.25 is chosen a quarter of the time. Different runs produce different text.

To sample by hand, draw a uniform random number $u$ between 0 and 1. Walk through the vocabulary in id order and add up the probabilities. The first token whose running total exceeds $u$ is the sample. This is inverse-CDF sampling {footcite:p}`jurafsky2025speech`. In code, `torch.multinomial` draws from the same distribution for us.

> **Example 1.4 - Two Models, the Same Random Numbers**
>
> Generate one transmission with the draws $u = 0.80, 0.30, 0.50, 0.50, 0.50$, one per word, first from the full-context model, then from the bigram model. When one token has probability 1, it is chosen whatever $u$ is.
>
> **Full context.**
> 1. Start: running totals `contact` 0.667, `clear` 1.000. Since $0.80 \ge 0.667$, the sample is `clear`.
> 2. After `clear`: `north` 0.5, `south` 1.0. Since $0.30 < 0.5$, the sample is `north`.
> 3. After `clear north`: `over` has probability 1, so the sample is `over`.
> 4. After `clear north over`: `<eot>`. The transmission ends.
>
> **Bigram.** Steps 1 and 2 are the same, because with one word of context the distributions after the start and after `clear` do not change.
> 3. After `north` alone: `armor` 0.75, `over` 1.00. Since $0.50 < 0.75$, the sample is `armor`.
> 4. After `armor`: `over`. After `over`: `<eot>`.
>
> **Result:** The full-context model writes "clear north over", a real report. The bigram model, given the same random numbers, writes "clear north armor over": the sector was reported clear and then armor was reported in it. Greedy decoding gives "contact north armor over" for both models, the most common report, every time.

Sampling is why the same prompt to a chat model can give a different answer each time. Lesson 28 adds the controls that `generate()` offers on top of it: temperature, top-$k$ and top-$p$.

<br>

<hr width="100%" size="4" color="black">

## Why Not Just Count?

The Watchtower log can be counted because it is small. With $V = 7$ and transmissions of at most four words, there are $7^4 = 2{,}401$ sequences of length four, and the contexts that actually occur in the log fit on a page. English is a different scale.

> **Example 1.5 - Counting GPT-2's Sequences**
>
> GPT-2 reads up to $T = 1024$ tokens from a vocabulary of $V = 50{,}257$ {footcite:p}`radford2019language`.
>
> 1. Number of possible sequences of 1024 tokens: $V^{T} = 50{,}257^{1024}$.
> 2. Take logarithms: $\log_{10} 50{,}257 = 4.7012$, so $\log_{10} V^T = 1024 \times 4.7012 = 4{,}814.0$.
>
> **Result:** There are about $10^{4814}$ possible contexts of full length. No corpus will ever contain more than a vanishing fraction of them, so a table of counts would be empty almost everywhere. GPT-2 replaces the table with a function of 124 million learned numbers that computes a next-token distribution for *any* context, including ones it has never seen.

Building that function is the rest of this course. Module 1 supplies the mathematics and the machinery for learning the numbers. Module 2 replaces counts with neural networks, as Bengio did. Module 3 builds the Transformer, which looks back across the whole context with attention. Module 4 trains it at scale.

<br>

<hr width="100%" size="4" color="black">

(course-map)=
## In Context: The GPT-2 Connection

Everything in this course is a piece of one machine. The figure below is that machine: GPT-2 (124M), the model released by OpenAI in 2019 {footcite:p}`radford2019language`, drawn at three levels of zoom. We come back to it in every chapter. Each chapter opens a zoomed view of the map with the parts that lesson builds outlined in orange and the rest faded, so you always know which piece of GPT-2 you are working on.

:::{figure} ../../figures/gpt2_map/gpt2_map.svg
:class: dark-light
:name: fig-gpt2-map
:width: 100%

The GPT-2 course map. **Panel A** is the whole model, **panel B** zooms into one of its 12 Transformer blocks, and **panel C** zooms into the attention inside that block. Data flows from the bottom of each panel to the top. This lesson is about the top of panel A: the softmax ⑩ that turns scores into a next-token distribution, and the objective ⑪ that samples from it. Architecture after Radford et al. {footcite:p}`radford2019language` and the original GPT-2 source code {footcite:p}`openai2019gpt2code`.
:::

<!-- explorer:begin (generated by tools/export_explorer.py) -->
:::{admonition} Explore It
:class: tip

Open this lesson's parts in the interactive GPT-2 Explorer (a fork of Transformer Explainer{footcite:p}`cho2026transformer`). *GPT-2* runs the real 124M model on any text; *WT-GPT* runs the course's Watchtower Net model with the same numbers as the examples here.

* Probabilities (⑩): [GPT-2](https://thecodeheadmt.github.io/gpt2-explorer/?step=output-probabilities)
* Temperature (⑪): [GPT-2](https://thecodeheadmt.github.io/gpt2-explorer/?step=temperature)
* Sampling Strategy (⑪): [GPT-2](https://thecodeheadmt.github.io/gpt2-explorer/?step=sampling)
:::
<!-- explorer:end -->

### How to Read the Map

**Follow one sentence through panel A.** The text "The cat sat on the" enters at the bottom. The tokenizer ① splits it into $T$ integer token ids. Each id selects a row of the token-embedding matrix ②, and each position $1, \dots, T$ selects a row of the position-embedding matrix ③. Their sum is a $T \times C$ matrix, $h^{(0)}$, with one vector of width $C = 768$ per token. That matrix is the start of the **residual stream** ⑧, the green line. It passes up through 12 identical Transformer blocks ④, a final LayerNorm ⑤, and the LM head ⑨, which turns each token's vector into $V = 50{,}257$ scores, one for every token in the vocabulary. The softmax ⑩ converts those scores into a probability distribution over the next token, the distribution this lesson computed by counting. During training, the objective ⑪ compares that distribution with the token that came next, and the training loop ⑫ (red, dashed) adjusts every blue box to do better. During generation, ⑪ samples a token instead, appends it to the input, and repeats (grey, dotted), as in Example 1.4.

**Panel B is one block.** Each block reads from the residual stream twice and writes back twice. First it normalizes ⑤ and applies causal self-attention ⑥, which lets each token gather information from the tokens before it. Then it normalizes again and applies the MLP ⑦, which processes each token on its own. Each result is *added* (⊕) to the stream, never substituted for it.

**Panel C is attention.** Each token's vector is projected into a query $Q$, key $K$, and value $V$ ⑥a, and split across 12 heads ⑥b. The heads compare tokens by dot products ⑥c, mask the future ⑥d, turn the scores into weights ⑥e, average the values ⑥f, and merge back together ⑥g–⑥h. This is the part that lets a token look further back than one word.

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
| ⑩ | Softmax over the vocabulary | L01, L05, L11 |
| ⑪ | Next-token objective: loss and sampling | L01, L05, L16, L28, L37 |
| ⑫ | Training loop: backpropagation and AdamW | L04, L06, L07, L08, L29, L36, L38 |

The linear-algebra and calculus lessons (L02–L08) do not build one box; they supply the operations inside all of them. Their map views highlight every place those operations occur. In Lesson 27 every box is filled with OpenAI's trained weights, and in Lesson 36 we train every blue box ourselves.

:::{admonition} GPT-2 Connection
:class: hint

**The same output, 50,257 entries long.** Where our counting model returns seven probabilities, GPT-2's softmax ⑩ returns 50,257 for every position. In the notebook you will print the top five for a prompt of your choice. For "The patrol reported contact to the", its top guess is " police" with probability 0.068.

**The same loop.** GPT-2's `generate(do_sample=True, top_k=0)` is Example 1.4 with a bigger table. Without `top_k=0`, Hugging Face keeps only the 50 most likely tokens. It does the same steps: run the model on the context, take the distribution at the last position, sample a token, append it, and repeat. In Lesson 28 we write this loop ourselves.

**The same chain rule.** During training, GPT-2 is scored by how much probability it gives to the real next token at every position, which is the chain rule of Example 1.2 written as a sum of logarithms. Lesson 5 turns that into the cross-entropy loss ⑪.

**What it does not do.** GPT-2 (124M) has no memory between prompts, cannot look anything up, and has no notion of whether its text is true. Example 1.4's false armor report is a seven-word version of a problem large models still have.
:::

<br>

<hr width="100%" size="4" color="black">

## Code: Running GPT-2 as a Black Box

The companion notebook {doc}`shannon_gpt_2_language_model_nb` sets up the course environment and does three things. It reproduces Examples 1.1 to 1.4 with `gpt2_from_scratch/toy.py`. It loads the pretrained GPT-2 (124M) with the Hugging Face `transformers` library and prints its next-token distribution for a prompt. And it generates text with greedy decoding and with sampling, so you can see the difference for yourself.

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

tok = AutoTokenizer.from_pretrained("gpt2")                     # tokenizer ①
model = AutoModelForCausalLM.from_pretrained("gpt2").eval()     # GPT-2, 124M parameters

ids = tok("The patrol reported contact to the", return_tensors="pt").input_ids   # (1, T)
with torch.no_grad():
    logits = model(ids).logits                            # (1, T, 50257): scores from the LM head ⑨
probs = torch.softmax(logits[0, -1], dim=-1)              # softmax ⑩: next-token distribution
top = torch.topk(probs, 5)
for p, i in zip(top.values, top.indices):
    print(f"{tok.decode(int(i))!r:>12}  {p.item():.3f}")
```

By Lesson 27 every line of the model behind `AutoModelForCausalLM` will be code you wrote.

:::{admonition} Common Pitfalls
:class: warning

* **Confusing the model with the decoding.** The model gives a distribution. Greedy decoding and sampling are choices made afterwards, and they change the text without changing the model.
* **Forgetting the end token.** A sequence probability without the final `<eot>` factor scores an unfinished report, not a complete one.
* **Reading probability as truth.** A high-probability sequence is one that resembles the training text. Example 1.4's bigram model reports armor that is not there.
* **Taking the last position.** The model returns a distribution for *every* position. The next token comes from the last one, `logits[0, -1]`.
:::

<br>

<hr width="100%" size="4" color="black">

## Summary

* A **language model** gives a probability to every token sequence. It does this by predicting a distribution over the **next token** given the **context**.
* Counting the corpus gives a next-token distribution directly. How much context you count changes the answer (Example 1.1).
* The **chain rule** multiplies next-token probabilities into the probability of a whole sequence. With full context it reproduces the corpus (Example 1.2).
* The **Markov assumption** keeps only the last $k$ tokens. With $k = 1$ the Watchtower model loses the rule that ties `armor` to `contact` and puts 42% of its probability on reports that never happen (Example 1.3).
* Repeating "predict, choose, append" generates text. **Greedy decoding** takes the most likely token; **sampling** draws one at random (Example 1.4).
* Counting cannot scale to $10^{4814}$ contexts. GPT-2 replaces the table with a learned function, and building that function is this course.

**Key terms:** {term}`Language Model`, {term}`Token`, {term}`Corpus`, {term}`Context`, {term}`Next-Token Prediction`, {term}`Chain Rule of Probability`, {term}`Markov Assumption`, {term}`Autoregressive Model`, {term}`Greedy Decoding`, {term}`Sampling`

**Practice:** {doc}`../../exercises/L01` · **Notation:** {ref}`notation-l01`

## References

:::{footbibliography}
:::
