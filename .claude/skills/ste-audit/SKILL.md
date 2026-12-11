---
name: ste-audit
description: Audit a Markdown or text document against ASD-STE100 Simplified Technical English - sentence length, unapproved vocabulary and part of speech, passive voice, complex tenses, noun stacks over three, compound sentences, warning placement - and produce a line-numbered report with a compliance score and a suggested STE rewrite for each violation. Use when the user says "ste audit", "audit this doc for STE", "check this against simplified technical english", or wants a compliance report on a README, guide, runbook or PR text.
metadata:
  origin: "dandye/ste-writing-style (MIT), trimmed for the FAIR plugin"
---

# STE compliance audit

Audit one document against the ASD-STE100 rules and report every violation with a fix. The rules and the dictionaries live in the `ste-writing-style` skill; this skill only applies them and reports.

## Inputs

- The document to audit: a path, or the text the user pasted. Default when none is given: the Markdown file the conversation is working on.
- The project dictionary: `.ste-dictionary.yaml` at the repo root, if present.

The audit is read-only. It changes no file. Offer the rewrite afterwards; the user applies it or asks `ste-writing-style` to.

## Step 1: resolve the vocabulary

1. Read the document's YAML frontmatter for an `ste_vocabulary` block.
2. Read `.ste-dictionary.yaml` from the repo root if it exists.
3. Load the core dictionary from `ste-writing-style/references/ste-general-dictionary.md`.
4. The effective vocabulary is the union, with frontmatter over project over core.

## Step 2: check every sentence

Skip code blocks, tables of identifiers, link targets and frontmatter. Classify each remaining sentence as an instruction (a step, a command to the reader) or a description. Then run the seven checks:

1. **Length.** Instructions over 20 words; descriptions over 25.
2. **Vocabulary and part of speech.** Words not in the effective vocabulary. Approved words in a forbidden role (`access` or `impact` as a verb).
3. **Passive voice.** Any passive in an instruction. Passives in descriptions are noted with an active alternative.
4. **Tense and modals.** Progressive (`is running`), perfect (`has completed`), and `should`, `would`, `could`, `might`, `may`.
5. **Noun stacks.** Four or more nouns in a row.
6. **One idea per sentence.** Two or more independent clauses joined by conjunctions.
7. **Warning placement.** A WARNING or CAUTION that follows the step it applies to.

Rule detail: `ste-writing-style/references/ste-grammar-rules.md`.

## Step 3: report

Write the report in this shape. Put it in the terminal by default; write it to a file only when the user asks for one.

```markdown
# STE Compliance Audit Report

**Document**: `docs/setup-guide.md`
**Compliance**: 18 of 24 sentences pass (75%)

## Summary
- Sentence length violations: 3
- Unapproved vocabulary: 4
- Passive voice: 2
- Noun stacks: 1
- Tense or modal: 0
- Compound sentences: 0
- Warning placement: 0

## Violations

### 1. Line 14: sentence length (32 words)
- **Original**: "Prior to starting the server container deployment process, administrators must verify that all environment variable secrets have been populated in the secure key-value store."
- **Issue**: 32 words in an instruction (limit 20). Unapproved `prior to`. Passive `have been populated`.
- **Rewrite**:
  > **CAUTION**: Missing secrets stop the server at startup.
  >
  > 1. Set all environment variable secrets in the key-value store.
  > 2. Make sure the secrets exist.
  > 3. Start the server container.

### 2. Line 28: unapproved vocabulary
- **Original**: "Utilize the CLI tool to terminate background processes."
- **Issue**: `utilize` (use `use`); `terminate` (use `stop` or `end`).
- **Rewrite**:
  > "Use the CLI tool to stop background processes."

### 3. Line 42: noun stack (4 nouns)
- **Original**: "Adjust the network interface card buffer size."
- **Issue**: `network interface card buffer` is four nouns in a row.
- **Rewrite**:
  > "Adjust the buffer size for the network interface card."
```

Group violations by line, most severe first within a line. Every violation gets a rewrite that keeps the original meaning. Where the meaning is ambiguous, say so instead of guessing.

End with one line: how many Technical Names or Technical Verbs the document uses that no dictionary declares, and an offer to add them to `.ste-dictionary.yaml`.
