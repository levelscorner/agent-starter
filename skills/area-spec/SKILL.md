---
name: area-spec
description: Stage 2 of chotu-flow. Use to turn a decided change into a spec issue: Matt Pocock's to-spec plus the area page's nine sections written as today → after, held for the owner's approval.
---

# area-spec

One spec issue per change, written as a **diff of the area page**: each of the area's sections as it reads today and as it will read after. The owner approves the change in this one place. Stage map, comment format and settings: `chotu-flow`.

**Wraps:** Matt Pocock's `to-spec`. It is user-only (`disable-model-invocation`), so an agent cannot call it; this skill carries his steps, in his order, and keeps his template's seven headings in his order (Problem Statement, Solution, User Stories, Implementation Decisions, Testing Decisions, Out of Scope, Further Notes). The body comes from the docs repo's own spec template (`paths.spec_template`); the skill keeps no copy of it, and `spec.py` fails when the template lacks one of his headings. **What ours adds:**

- Sections between and after his: a stage block, "Decisions so far", "Changes by section" (Now plus the nine sections, each with Today and After), "Tickets", "Done when" (the epic's acceptance test), "Gates", and after his "Further Notes", "Open questions for the owner".
- Labels: his `ready-for-agent` (`labels.ready`) goes on once the owner approves; until then the spec carries the `labels.waiting_on_owner` label. The area label (`labels.area_prefix` plus the area page's `area:` value) is added beside them.
- One more exception to his no-paths rule, beside his prototype one: a file or folder name that is itself a decision.
- His seams check goes to the owner as one question (house rules section 8); the seams the owner confirms are also written in Testing Decisions.
- Code work's spec lives in its code repo; decisions and docs-only work in the docs repo.

**Who:** any agent, after claiming (`chotu-flow`). The owner approves.

## Steps

1. **Explore** (his step 1). Use the area's words, and respect its rulings and ADRs. Read the area page: its current sections are "today": copy them, word for word where they still hold. No area page yet: gather "today" from the docs that describe the topic, list those docs under Implementation Decisions, and say the area page is missing. Read the decisions: the rulings and the owner's words that this spec carries go in "Decisions so far", quoted, with dates.
2. **Sketch the seams** (his step 2): where the change will be tested, existing seams before new ones, the highest one possible, as few as possible. Check with the owner that they match what he expects: one question form (house rules section 8) through `owner.channel`.
3. **Write the body** (his step 3) by filling the repo's spec template, keeping its headings and order: user stories until every actor's need is covered; every section's Today and After filled ("No change.", or "None, because ..."); in Now, split After into "Live:" and "Decided, not live:"; leave "9. In flight" to the generator; Testing Decisions with his three points and the confirmed seams; "Done when" as checks on the live app; Gates as `chotu-flow`'s gates check lists them (a docs PR: CI green and a signed review, then the owner's yes, with no decision check and no breaker round, and only the owner merges it; a code PR: breaker rounds, with a Claude review on top); Further Notes, or "None.". A spec whose data crosses repos says how it crosses.
4. **Check.** `python3 <this skill's folder>/spec.py check body.md --root <docs repo>` prints `ok`. It reads the template, so a template change needs no skill change, and it refuses Gates that ask for a decision check.
5. **Publish** (his step 3). Create the area label if the repo lacks it, then `gh issue create --repo <repo> --title "Spec: <the outcome>" --body-file body.md --label <labels.waiting_on_owner> --label <area label>`. Comment `<agent> (<session>) · stage 2 · spec published`.
6. **Ask.** Send the link to `owner.channel` (`chotu-flow`, "Reaching the owner"); the owner reads the spec himself, with no decision check and no breaker round before him (the owner's ruling, 1 Dec 2026).

Done when the spec issue exists, `spec.py check` passes on its body, and the link has gone to `owner.channel`.

## On the owner's yes

Quote it, with who relayed it, in a comment `<agent> (<session>) · stage 2 → 3 · spec approved`. Remove the waiting label, add `labels.ready` (his `ready-for-agent`), and rewrite the stage block to `2 Spec · ready`, with the approval date. That yes approves the spec only; the ticket breakdown needs its own yes (`area-tickets`).
