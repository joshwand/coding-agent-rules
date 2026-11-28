---
name: unslop
description: Review or rewrite prose to remove LLM writing tells (claudisms) such as "delve", "load-bearing", "worth noting", em dashes, "X, not Y" contrasts, staccato negation, crowned superlatives, and announce-the-structure openers. Use when asked to unslop, de-slop, de-AI, humanize, or "make this not sound like an LLM"; when asked to check a draft, README, PR description, commit message, doc, email, or article for AI tells; and before handing the user any substantial prose you wrote yourself if they ask for a style pass.
---

# Unslop

Find and remove the words, phrases and sentence structures that mark text as machine-written, while keeping the author's meaning, facts, and voice.

The catalog is `references/claudisms.md` (136 entries, snapshot of joshwand/claudisms branch `jw-additions` at commit `ea750cf`, CC0). `references/house-rules.json` adds Josh's own rules from his CLAUDE.md and overrides the catalog where they disagree.

## Modes

Pick the mode from the request. If it is ambiguous, default to review.

Review: report the problems and leave the text alone. Use when asked to "check", "review", "flag", or "audit".

Rewrite: return a cleaned version. Use when asked to "unslop", "fix", "rewrite", "clean up", or when the target is a file the user asked you to edit. For files, edit in place. For pasted text, return the rewritten text in chat.

## Procedure

First, read `references/claudisms.md` in full. It is about 50KB; read it once per session and work from what you learned. Many entries can only be caught by reading (structural tics, templates such as "the whole [X]", novel nouns in a banned slot), so the scanner alone is not enough.

Second, run the scanner on the target to get literal-phrase candidates. `SKILL_DIR` is the directory holding this file (`~/.claude/skills/unslop` when installed globally, `.claude/skills/unslop` inside a project):

```bash
python3 -I "$SKILL_DIR/scripts/scan.py" FILE        # or - for stdin
python3 -I "$SKILL_DIR/scripts/scan.py" --json FILE
```

Every hit is a candidate, not a verdict. Judge each one in context. Literal uses are fine: "hold the door", "carry the boxes", "the plane landed", "ship the package", a landing page. Metaphorical or filler uses are the tell: "hold a tension", "the rule still holds", "that carries two costs", "the fix landed". Single-word entries also match their inflections (delve, delves, delving), and overlapping hits are merged into one line listing every entry id.

The scanner skips fenced code blocks (backtick or tilde), inline code spans, link targets, bare URLs, and HTML tags. It does not skip quoted material, so a hit inside a quotation is yours to leave alone. It also flags ASCII arrows (`->`, `=>`) in prose; leave them where they are real operators or notation.

Third, read the text through yourself for the tics a scanner cannot match. Check at least these catalog sections: "Structural / framing tics", "Register tics to avoid", and the "Structural tics" subsection under the imported references. Check "Spoken-word tells" only for scripts or transcripts meant to be read aloud. Also check the template entries the scanner skips ("the whole [X]", "the only X that [verb]", "a [noun] nobody [verbs]", "every X Ys") and the house rules below that have no regex.

Fourth, produce the output for the mode.

## House rules (override the catalog)

These come from the DontSoundLikeALLM and KeepItProfessional agreements in this repo's `AGENTS.md`.

Dashes: the catalog's "Em dashes" entry, its "Stacked dashes in a single sentence" entry, and the dashes in its own example text all use a spaced hyphen (` - `) as the replacement. Do not follow that. Space-padded dashes of any kind are also a tell. Restructure the sentence with a comma, colon, parentheses, or a period. Hyphens inside compound words and CLI flags are fine.

Skip the catalog's "essays" entry; it is the original author's house term for his own publication.

Also catch, by eye where the scanner cannot: "the X is [not] Y" pronouncements, "X, not Y" contrasts, lists of exactly three used for rhythm ("lists, of, three"; "the X, the Y, the Z"), "the Subject Verbs the Object, never the Counterexample", "what makes the Subject Verb", "why X matters", "the key insight", "N-layer", "X + Y + Z", unicode arrows, "invariant", "framing", "shapes", "shipped", "land", "load-bearing", "honest". No emoji, no ALL CAPS for emphasis, no strings of exclamation marks, no affirming openers ("You're absolutely right", "Great catch").

## Rewriting rules

Keep the meaning. Every claim, number, name, caveat, and instruction in the original must survive. If a sentence was pure filler ("Here's where it gets interesting"), delete it rather than paraphrase it.

Do not invent specifics. When a vague tell hides missing information ("this carries two costs" with no costs named, "the tests confirm the invariant" with no rule stated), you cannot sharpen it from context alone. In rewrite mode, keep the vagueness in plain words ("this has two costs") and list it under the changes as a question for the author. In review mode, report it as a gap the author has to fill.

Prefer the plain version over a new metaphor. Replacing "load-bearing" with "foundational" swaps one tic for another. Say what the thing does: "the rest of the parser depends on this function".

Do not introduce new tells while fixing old ones. After rewriting, rerun the scanner on the result and reread it against the structural tics.

Keep the author's voice and register. Do not make casual text formal or formal text casual. Do not add hedges, warmth, or summaries that were not there.

Leave alone: quoted material, code, identifiers, command output, titles of other works, and text the user marked as already published. In technical docs, terms of art are fine when used literally (a database "invariant" in a formal spec, "robust statistics").

Do not over-correct. One "real" in a page of plain prose is not a problem. The catalog targets habits and density; flag isolated uses only when they read as filler.

## Output

Review mode: a list of findings ordered by how much each one hurts the text. For each, give the location (line number or a short quote), the catalog entry or house rule by name, and a suggested replacement. Group repeats of the same tic into one finding with all locations. End with a one-line count of judged findings (not raw scanner hits), for example "14 findings: 9 phrase-level, 5 structural."

Rewrite mode: the rewritten text (or the edited file), then a short list of the changes that were not obvious deletions, so the user can check meaning was kept. If you left a scanner hit in place because it was literal or appropriate, say which and why in one line.

## Updating the catalog

To refresh the snapshot from the fork:

```bash
tmp=$(mktemp -d) && gh repo clone joshwand/claudisms "$tmp" -- -b jw-additions -q \
  && cp "$tmp"/claudisms.md "$tmp"/claudisms.json "$SKILL_DIR"/references/ \
  && git -C "$tmp" rev-parse --short HEAD
```

Then update the commit hash and entry count at the top of this file. `scripts/scan.py` reads the JSON directly, so new phrase entries are picked up without code changes. Entry ids that the house rules replace or that do not apply are listed in `SKIPPED_CATALOG_IDS` in the scanner: `em-dashes`, `emojis`, and `arrow-glyph` are replaced by house patterns, and `essays` is dropped.
