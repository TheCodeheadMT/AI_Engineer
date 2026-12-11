# Writing Style: Voice, Clarity, History and Current Events

This guide covers every piece of writing a student reads: chapters, examples pages, worksheets, slides and their speaker notes. The goal is simple to state and hard to do. The book should read as if one experienced instructor wrote it for the cadets in front of them, and it should never read as if it was generated.

Decision D17 in [DECISIONS.md](DECISIONS.md) adopts this guide. `tools/voice_check.py` checks what a machine can check, and the conventions test runs it. Everything else is in the Definition of Done in [WORKFLOW.md](WORKFLOW.md).

## 1. Who is talking

- **One instructor, talking to a capable student.** Use "we" for work we do together ("we build the mask"). Use "you" for what the student will do or see ("you will see `attn.bias` when you load the weights"). Do not use "I" in chapters. It is fine in speaker notes.
- **Plain and specific.** Say what a thing is, what it does, and how big it is. Numbers, names and dates beat adjectives. "4 MiB per head" says more than "very large".
- **Confident where the evidence is, honest where it is not.** State settled facts plainly, without "arguably" or "it could be said". When something is uncertain or disputed, say so once and give the source.
- **No selling.** The material does not need to be called powerful, remarkable, fascinating or elegant. Show the result and let the student decide.
- **Military framing where it fits (D04).** Operational examples, the Watchtower Net and "Operation …" worksheets. Use real terms (watch officer, SITREP, sector), never movie dialogue.

## 2. Habits that make text read as generated

These are the most common tells. The checker flags most of them, but read for them too.

| Tell | Example | Instead |
| --- | --- | --- |
| Inflated vocabulary | *delve, tapestry, landscape, realm, pivotal, unlock, harness the power, seamless, testament to* | the plain word, or cut it |
| Announcing instead of saying | *It's worth noting that…*, *The key insight is that…*, *It is important to remember…* | state the fact |
| "Not X, but Y" contrasts | *Attention isn't just a lookup, it's a learned conversation.* | make the one direct claim |
| Triplets by reflex | *fast, flexible, and powerful*; three bullets every time | as many items as there really are |
| Bold lead-ins on every bullet or paragraph | **Speed.** … **Scale.** … **Safety.** … | use bold leads only in reference lists (Pitfalls, Applications) |
| Moral at the end of each paragraph | *…and that is why attention matters.* | end on the last real fact |
| Preview, then content, then recap | *In this section we will… / As we have seen…* | the heading previews; the Summary recaps |
| Hedge stacking | *can potentially help to somewhat reduce* | pick one, or none |
| Every sentence the same length | twelve 20-word sentences in a row | vary it; short sentences land points |
| Em dashes for every aside | *the mask — crucially — …* | commas, parentheses, or two sentences |
| Rhetorical-question transitions | *So what does this mean? Let's find out.* | at most one real question per section |
| Filler intensifiers | *simply, just, exactly, clearly, of course, essentially* | cut. If it is simple, the student will see that. |

## 3. Making it easy to read

- **One idea per paragraph,** usually three to five sentences. A paragraph longer than about eight lines is two paragraphs.
- **Sentences average under about 22 words.** Any sentence over 40 words is split (the checker lists them).
- **Concrete before abstract.** Show the Watchtower example or a picture first, or right after the first general statement. Never more than about two paragraphs of abstraction without a number.
- **Define before use.** A new term appears in `{term}` on first use, with a one-sentence plain definition next to it.
- **Name the payoff once, at the start.** The opening paragraph says what the lesson builds and which part of GPT-2 it becomes. Do not repeat it in every section.
- **Read it aloud.** Before you hand a chapter over, read the Why section and one worked example aloud. Rewrite any sentence you would not say to a student in class.

## 4. History: tell it as a story

The *Background* box in Why This Matters is history, not a reading list.

- **People, place, date, problem.** Who was stuck on what, where they worked, and when. "In 1948 Claude Shannon, working on telephone lines at Bell Labs, wanted to know how much English could be compressed" is history. "Shannon (1948) introduced entropy" is a citation.
- **Show the chain.** Each step should answer a limit of the step before it, so the student sees why the idea had to come next.
- **One concrete detail per episode**: a number, a machine, an experiment or a quote from the source. Never invent one.
- **Accuracy first.** Every date, name, affiliation and quote is checked against the primary source (the paper, the archive, the official release) before it is written, and is cited (D07). If two sources disagree, use the primary one or leave the detail out. Never quote a person unless the quote is in a cited source.
- **Length.** Three to five short paragraphs. If the history runs longer, the rest belongs in a "Further Reading" note.

## 5. Current events: show that it matters now

The *Applications* box in Why This Matters must include at least one event from the last three years (the conventions test sets the cutoff year), so that the lesson connects to something a student could read about this week.

- **Use a real, dated, cited event.** A product release, a deployment, a paper, a policy, an incident or a competition result. Give the month and year in the text, and give the source in `references.bib` with its URL or DOI.
- **Prefer primary sources:** the organization's own release, the paper, or the official record. If you use reputable reporting, cite it as reporting ("Defense News reported…").
- **Mix civilian and defense examples** across the course. A lesson should have at least one of each where they exist.
- **Tie it to the mechanism.** Say which part of what the student just learned is at work in the event. If you cannot name the connection, pick another event.
- **Claim only what the source says.** If an organization did not say which model it used, do not guess. Write "as of <month year>" when the situation may change.
- **No predictions or hype.** Describe what happened, not what it might lead to.
- **Refresh every year.** When the course year rolls over, raise the cutoff in the conventions test (`CURRENT_SINCE`) and replace any event that fell out of the window, as a backfill (D15).

## 6. Before and after

> **Before:** The key insight is that we can produce exactly the same matrix with a softmax. This elegant trick is pivotal: it unlocks learned weights.
>
> **After:** The same matrix $A$ also comes out of a softmax.

> **Before:** **Attention is all you need (2017).** Vaswani et al. removed recurrence entirely and built the Transformer.
>
> **After:** In June 2017 Ashish Vaswani and seven co-authors, most of them at Google, published a translation model with no recurrence at all, built only from attention layers.

> **Before:** Today, causal attention powers a myriad of cutting-edge applications across the AI landscape.
>
> **After:** In June 2024 the Department of the Air Force opened NIPRGPT, an experimental chatbot on its unclassified network. Like GPT-2, a chatbot of this kind writes its reply one token at a time, and each new token can attend only to the tokens before it.

## 7. The voice pass (WORKFLOW step 2b)

1. Run `.venv/bin/python tools/voice_check.py book/lessons/NN` and fix every BANNED hit. Bring every WATCH count under its limit, and split every LONG sentence or justify keeping it.
2. Check that the history box tells a story (section 4) and that the Applications box has a cited event from the last three years with its connection named (section 5).
3. Verify every date, name and figure in both boxes against the cited source.
4. Read the opening, the Why section and one example aloud, and rewrite what sounds wrong.
5. The `santa-method` reviewers score voice too: "Would a student guess a machine wrote any paragraph? Which one, and why?"
