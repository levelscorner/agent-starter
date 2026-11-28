---
name: area-spec
description: Stage 2 of chotu-flow. Use to turn a decided change into a spec issue: Matt Pocock's to-spec plus the area page's nine sections written as today → after, held for the owner's approval.
---

# area-spec

One spec issue per change, written as a **diff of the area page**: each of the area's sections as it reads today and as it will read after. The owner approves the change in this one place. Stage map, comment format and settings: `chotu-flow`.

**Wraps:** Matt Pocock's `to-spec`. It is user-only (`disable-model-invocation`), so an agent cannot call it; this skill carries his steps. The body comes from the docs repo's own spec template (`paths.spec_template`); the skill keeps no copy of it. **Where ours differs:**

- The template adds a stage block, "Decisions so far", "Changes by section" (Now plus the nine sections, each with Today and After), "Done when" (the epic's acceptance test), "Gates" and "Open questions for the owner".
- Labels: the `labels.waiting_on_owner` label and the area label (`labels.area_prefix` plus the area page's `area:` value) until the owner approves; `to-spec` applies `ready-for-agent` at once.
- File and folder names appear when the name is itself a decision; `to-spec` leaves paths out.
- The seams go in the spec as "Seams to confirm with the owner" instead of a separate question first.
- One decision check on the spec before the owner reads it.
- Code work's spec lives in its code repo; decisions and docs-only work in the docs repo.

**Who:** any agent, after claiming (`chotu-flow`). The owner approves.

## Steps

1. **Read the area page.** Its current sections are "today": copy them, word for word where they still hold. No area page yet: gather "today" from the docs that describe the topic, list those docs under Implementation Decisions, and say the area page is missing.
2. **Read the decisions.** The rulings and the owner's words that this spec carries go in "Decisions so far", quoted, with dates.
3. **Write the body** by filling the repo's spec template, keeping its headings and order: user stories until every actor's need is covered; every section's Today and After filled ("No change.", or "None, because ..."); in Now, split After into "Live:" and "Decided, not live:"; leave "9. In flight" to the generator; "Done when" as checks on the live app. A spec whose data crosses repos says how it crosses.
4. **Check.** `python3 <this skill's folder>/spec.py check body.md --root <docs repo>` prints `ok`. It reads the template, so a template change needs no skill change.
5. **Publish.** Create the area label if the repo lacks it, then `gh issue create --repo <repo> --title "Spec: <the outcome>" --body-file body.md --label <labels.waiting_on_owner> --label <area label>`. Comment `<agent> (<session>) · stage 2 · spec published`.
6. **Ask.** Post the review request on the issue (`Review request for <bot> · head issue body · check: <what>`, per `chotu-flow`) for the decision check, then send the link to `owner.channel` (`chotu-flow`, "Reaching the owner").

Done when the spec issue exists, `spec.py check` passes on its body, the decision check is asked for on the issue, and the link has gone to `owner.channel`.

## On the owner's yes

Quote it, with who relayed it, in a comment `<agent> (<session>) · stage 2 → 3 · spec approved`. Remove the waiting label, add `labels.ready`, and rewrite the stage block to `2 Spec · ready`, with the approval date. That yes approves the spec only; the ticket breakdown needs its own yes (`area-tickets`).
