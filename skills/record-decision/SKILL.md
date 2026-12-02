---
name: record-decision
description: Stage 1 of chotu-flow. Use when the owner rules on something: writes the ruling with its replaces link and its links with numbers, the decided numbers, and the area page's "Decided, not live" line, in one docs PR.
---

# record-decision

The owner rules; the agent writes it down where it is found again: a **ruling** (the owner's words, date, source, what it replaces and its links), the decided numbers, and the area page's "Now". This is the first of the two times a change reaches the area page; the second is at ship. Stage map, comment format and settings: `chotu-flow`; the same text by hand: `chotu-flow`'s [house-rules.md](../chotu-flow/house-rules.md).

**Wraps:** Matt Pocock's `grilling` (when the owner's answer is still open) and `domain-modeling` (when a term changes). **What ours adds:**

- Every decision also gets a ruling. `domain-modeling`'s ADR is still offered, as he says, for a call that passes all three of his tests (hard to reverse, surprising without context, a real trade-off); its numbers live in the facts file, which it links.
- Every number lives once, in the facts file (`paths.facts`), with the ruling that set it; pages quote it by tag.
- A resolved term still goes into `GLOSSARY.md` the moment it is settled, as `domain-modeling` says; ours also adds it to the docs repo's index and the area page's `aliases:`.
- The record is one docs PR with no decision check: a signed review, then the owner's yes; only the owner merges it.

**Who:** the owner rules; any agent writes it down, after claiming the issue if there is one (`chotu-flow`). A ruling comes only from the owner's own words.

**Guard first.** This skill is a stage of `chotu-flow`, so its guard applies: before writing anything, run `python3 <chotu-flow's folder>/flow.py guard` in the repo where the work happens. Outside a repo under `guard.org` it prints `not a example-org repo: using the plain Pocock flow; nothing is written to example-docs`; then write no ruling, facts entry or area line to the docs repo.

## Steps

1. **Get the words.** Quote the owner verbatim at the moment of the ruling, with the date and where it was said; a paraphrase written later is not a ruling. An open answer: run `grilling`, one round at a time, each round sent through `owner.channel`, and stop until the owner answers. A relayed answer counts as the owner's words; the ruling's source names who relayed it.
2. **Number it.** `python3 <this skill's folder>/ruling.py next --root <docs repo>` prints the next free number and fails on a number used twice or a misnamed file; fix those in the same PR.
3. **Find what it replaces.** Search the rulings folder and the area page for the topic. `replaces:` names each ruling or ADR it overrides, or `none`. When it replaces a rule, grep every repo for the old rule's wording and list each place in the PR body: copies of a replaced rule outlive it.
4. **Write the ruling.** `python3 ruling.py new --root <docs repo> --number <n> --title ... --date ... --area <umbrella>/<area> --words "..." --source ... [--replaces ...] --link <the decision's issue> [--link ...]` prints the file name (`RUL-NN-<slug>.md`) and its text. Each `--link` is an issue or PR URL, `#<n>` for an issue in the docs repo, or `RUL-<n>`; the ruling lists them under "Links", and one with no link is refused. A title with no Latin letters gets the slug `ruling`. A newline in a title, source or replaces value is refused. `next` reports a file whose name and `number:` disagree, and that number counts as taken. For each ruling it replaces, `python3 ruling.py replace --root <docs repo> --number <old> --by "<new id>, <date>"` prints that file with `status: replaced` and `replaced_by:`.
5. **Numbers.** Follow the facts file's own header for its format.
   - A settled number: edit its fact; the ruling becomes its `set_by`; the old display stays in `old`.
   - A number with no settled value is not a fact: it goes under `[open.<key>]` and is never tagged.
   - A settled number the owner reopened stays a fact, with an `open` note saying what is waiting.
   - A number copied from code stays in code spans and is never tagged with the decided key, so a fix-up run cannot overwrite the code's value.
6. **Area page.** "Now" gets or updates its "Decided, not live" line, linking the ruling. One changelog line: date, one line, then the ruling id and the issue as links with numbers, `(RUL-<nn>, [#<n>](<issue URL>))`. A change to something in flight: edit the spec issue's "Changes by section" and comment `changed by <id> on <date>` on the spec; section 9 is generated from the issues, so nobody edits it by hand.
7. **Check.** Run every command in `commands.check`. Docs that still cite a replaced ruling are updated in this PR or listed in its body.
8. **PR.** One small docs PR with an `invalidates:` line. Post one review request on the PR (`chotu-flow`), for the signed review; a docs PR gets no decision check and no breaker round. Then ping. When CI is green and the review approves at this head, ask for the owner's yes through `owner.channel`; only the owner merges it.

Done when the docs PR is open, every check passes, and the review request for the signed review is on the PR.

## No ruling home yet

When the docs repo has no rulings folder, the owner's words go in the spec's "Decisions so far" section, each with its date, and the first ticket of that spec lands them on main.
