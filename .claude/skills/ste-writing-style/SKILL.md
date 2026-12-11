---
name: ste-writing-style
description: Write and rewrite technical prose in ASD-STE100 Simplified Technical English (STE) - controlled vocabulary, one idea per sentence, instructions of at most 20 words and descriptions of at most 25, imperative active voice, simple tenses, at most three nouns in a row, warnings before the step. Resolves approved words through the document's frontmatter, the repo's .ste-dictionary.yaml and the core STE dictionary. Use when writing or editing READMEs, guides, runbooks, SOPs, API docs, release notes, issue or PR text, or when the user says "write this in STE", "simplified technical english", "rewrite this plainly", or "ste".
metadata:
  origin: "dandye/ste-writing-style (MIT), trimmed for the FAIR plugin"
---

# Simplified Technical English (STE) writing style

ASD-STE100 is a controlled language for technical writing. It removes ambiguity, reads fast, and translates well. This skill tells you how to write in it and how to rewrite prose into it.

It fits the lab's existing writing rules (plain present-state prose, ASCII only, no em-dashes, no semicolons, one idea per sentence). Where the two differ, the lab rule in the repo's `CLAUDE.md` wins.

## When to use

- Writing or editing user guides, READMEs, API docs, runbooks, SOPs, release notes, CHANGELOG entries.
- Rewriting dense or ambiguous prose into short unambiguous sentences.
- Reviewing a document for sentence length, passive voice, tense, noun stacks or unapproved words (for a full rule-by-rule report, use the `ste-audit` skill).
- Building or updating a repo's `.ste-dictionary.yaml`.

Do not apply it to code, Python docstrings or comments. Those follow the repo's `CLAUDE.md` and py-guard.

## Step 1: resolve the vocabulary

Approved words come from three levels. The highest level that mentions a word wins.

1. **Document frontmatter.** An `ste_vocabulary:` block in the target Markdown file declares file-specific Technical Names, Technical Verbs and overrides:
   ```yaml
   ---
   title: Cluster Setup Guide
   ste_vocabulary:
     technical_names:
       - "hypervisor"
       - "pod"
     technical_verbs:
       - "bootstrap"
     allowed_overrides:
       - word: "provision"
         reason: "Approved domain verb for cloud infrastructure"
   ---
   ```
2. **Project dictionary.** `.ste-dictionary.yaml` at the repo root holds the shared Technical Names and Technical Verbs. Schema: [references/dictionary-schema.md](references/dictionary-schema.md). Example: [examples/project-dictionary-example.yaml](examples/project-dictionary-example.yaml). If the repo has none and the document needs several domain terms, offer to write one from the repo's glossary, public names and docs.
3. **Core STE dictionary.** [references/ste-general-dictionary.md](references/ste-general-dictionary.md): approved core words, their part of speech, and the mandatory replacements for common unapproved words.

Rules of use: one word, one meaning, one part of speech. `access` is a noun, never a verb. Pick one term for a thing and keep it through the document.

Technical Names (TN) are domain nouns: `kernel`, `pull request`, `O-ring`, `ToolRegistry`. Technical Verbs (TV) are domain actions no core verb covers: `compile`, `serialize`, `calibrate`. Do not add a TV when a core verb (`make`, `change`, `turn`, `put`, `remove`) says the same thing.

## Step 2: apply the grammar

Full reference: [references/ste-grammar-rules.md](references/ste-grammar-rules.md).

1. **Length.** Instructions: at most 20 words. Descriptions: at most 25 words.
2. **One idea per sentence.** One command or one statement. Split compound sentences into sequential ones.
3. **Imperative active voice** for instructions: "Push the button.", never "The button should be pushed." Passive only in descriptions when the actor is unknown or irrelevant.
4. **Simple tenses only.** Simple present, simple past, simple future, imperative. No progressive (`is running`), no perfect (`has completed`). Modals: `can` for ability, `must` for obligation. No `should`, `would`, `could`, `might`, `may`.
5. **Noun stacks of at most three.** "reset switch for the flight control system computer", not "flight control system computer reset switch".
6. **Procedures.** Numbered steps in order, each starting with a verb. WARNING (injury) and CAUTION (damage or data loss) go immediately before the step they apply to.
7. **Punctuation.** Periods, commas, colons, hyphens. No semicolons, no em-dashes. Vertical lists for three or more items.

## Step 3: check before you hand it over

| Check | Constraint | Fix |
| :--- | :--- | :--- |
| Sentence length | Instructions <= 20 words, descriptions <= 25 | Split |
| Vocabulary | Core STE words or declared TN/TV only | Replace from the dictionary |
| Part of speech | Each word in its approved role | Fix converted nouns and verbs (`to impact`) |
| Voice | Active in instructions and procedures | Subject + verb + object |
| Noun stacks | At most 3 nouns in a row | Insert `of`, `for`, `in` |
| Tense | Simple tenses and imperative only | Remove `-ing` verbs and `have + participle` |
| Warnings | Right before the step | Move the block above the action |

For a rule-by-rule report with line numbers and a compliance score, run the `ste-audit` skill.

## Rewriting an existing document

- Keep the meaning exactly. If a sentence is ambiguous, ask or mark it, do not guess.
- Keep the document's frontmatter, headings, code blocks, links and tables. Rewrite the prose around them.
- Keep proper nouns, product names, identifiers and code spans as written. Declare recurring ones as Technical Names.
- Show the result, then list the changes that altered emphasis or structure (a warning moved, a sentence split into steps). Worked examples: [examples/before-after-rewrites.md](examples/before-after-rewrites.md).

## Quick reference

- Instructions: 20 words max, imperative, one action per step.
- Descriptions: 25 words max, simple tenses, 3 nouns in a row max.
- Vocabulary: core STE words + declared Technical Names and Technical Verbs.
- Warnings and cautions before the step, never after.
