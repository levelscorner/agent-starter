---
name: area-spec
description: Stage 2 of chotu-flow. Use to turn a decided change into a spec issue: Matt Pocock's to-spec plus the area page's nine sections written as today → after, held for the owner's approval.
---

# area-spec

One spec issue per change, written as a **diff of the area page**: each of the area's sections as it reads today and as it will read after. The owner approves the change in this one place. Stage map, comment format and settings: `chotu-flow`.

**Wraps:** Matt Pocock's `to-spec`. It is user-only (`disable-model-invocation`), so an agent cannot call it; this skill is self-contained and keeps its template. **Where ours differs:**

- Adds a stage block, "Decisions so far", a "Changes by section" table (Now plus the nine sections, today → after), "Done when" (the epic's acceptance test), "Gates" and "Open questions for the owner".
- Labels: the `labels.waiting_on_owner` label and the area label (`labels.area_prefix` plus the area page's `area:` value) until the owner approves; `to-spec` applies `ready-for-agent` at once.
- File and folder names appear when the name is itself a decision; `to-spec` leaves paths out.
- The seams go in the spec as "Seams to confirm with the owner" instead of a separate question first.
- One decision check on the spec before the owner reads it.
- Code work's spec lives in its code repo; decisions and docs-only work in the docs repo.

**Who:** any agent, after claiming (`chotu-flow`). The owner approves.

## Steps

1. **Read the area page.** Its current sections are "today": copy them, word for word where they still hold. No area page yet: gather "today" from the docs that describe the topic, list those docs in Further Notes, and say the area page is missing.
2. **Read the decisions.** The rulings and the owner's words that this spec carries go in "Decisions so far", quoted, with dates.
3. **Write the body** from [TEMPLATE.md](TEMPLATE.md): user stories until every actor's need is covered; every row of the changes table filled ("no change", or "None, because ..."); "Done when" as checks on the live app.
4. **Check.** `python3 <this skill's folder>/spec.py check body.md` prints `ok`.
5. **Publish.** Create the area label if the repo lacks it, then `gh issue create --repo <repo> --title "Spec: <the outcome>" --body-file body.md --label <labels.waiting_on_owner> --label <area label>`. Comment `<agent> (<session>) · stage 2 · spec published`.
6. **Ask.** Request the decision check in a comment on the issue, then ping the owner with the link.

Done when the spec issue exists, `spec.py check` passes on its body, the decision check is asked for on the issue, and the owner is pinged.

## On the owner's yes

Quote it in a comment `<agent> (<session>) · stage 2 → 3 · spec approved`. Remove the waiting label, add `labels.ready`, and rewrite the stage block to `2 Spec · ready`, with the approval date. That yes approves the spec only; the ticket breakdown needs its own yes (`area-tickets`).
