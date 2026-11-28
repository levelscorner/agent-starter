---
name: record-decision
description: Stage 1 of chotu-flow. Use when the owner rules on something: writes the ruling with its replaces link, the decided numbers, and the area page's "Decided, not live" line, in one docs PR.
---

# record-decision

The owner rules; the agent writes it down where it is found again: a **ruling** (the owner's words, date, source and what it replaces), the decided numbers, and the area page's "Now". This is the first of the two times a change reaches the area page; the second is at ship. Stage map, comment format and settings: `chotu-flow`.

**Wraps:** Matt Pocock's `grilling` (when the owner's answer is still open) and `domain-modeling` (when a term changes). **Where ours differs:**

- A decision is a ruling, not an ADR. An ADR is kept for a call that passes all three of `domain-modeling`'s tests (hard to reverse, surprising without context, a real trade-off), and it never holds a number.
- Every number lives once, in the facts file (`paths.facts`), with the ruling that set it; pages quote it by tag.
- The glossary is the docs repo's index and area pages, not a repo-local `GLOSSARY.md`.
- The record is one docs PR with a decision check, merged the same day.

**Who:** the owner rules; any agent writes it down, after claiming the issue if there is one (`chotu-flow`). A ruling comes only from the owner's own words.

## Steps

1. **Get the words.** Quote the owner exactly, with the date and where it was said. An open answer: run `grilling`, one round at a time, and stop until the owner answers.
2. **Number it.** `python3 <this skill's folder>/ruling.py next --root <docs repo>` prints the next free id and fails when a number is used twice; fix a duplicate in the same PR.
3. **Find what it replaces.** Search the rulings folder and the area page for the topic. `replaces:` names each ruling or ADR it overrides, or `none`.
4. **Write the ruling.** `python3 ruling.py new --id ... --title ... --date ... --words ... --source ... --replaces ... --area ... [--fact <key>]`, saved as `<paths.rulings>/<id>.md`.
5. **Numbers.** Follow the facts file's own header for its format.
   - A settled number: edit its fact; the ruling becomes its `set_by`; the old display stays in `old`.
   - A number with no settled value is not a fact: it goes under `[open.<key>]` and is never tagged.
   - A settled number the owner reopened stays a fact, with an `open` note saying what is waiting.
   - A number copied from code stays in code spans and is never tagged with the decided key, so a fix-up run cannot overwrite the code's value.
6. **Area page.** "Now" gets or updates its "Decided, not live" line, linking the ruling. One changelog line: date, one line, the ruling id. A change to something in flight: edit the spec issue's changes table and add "changed by <id> on <date>" to section 9.
7. **Check.** Run every command in `commands.check`. Docs that still cite a replaced ruling are updated in this PR or listed in its body.
8. **PR.** One small docs PR. Ask for the decision check in a comment on the PR, then ping. The owner merges the same day.

Done when the docs PR is open, every check passes, and the decision check is asked for on the PR.

## No ruling home yet

When the docs repo has no rulings folder, the owner's words go in the spec's "Decisions so far" section, each with its date, and the first ticket of that spec lands them on main.
