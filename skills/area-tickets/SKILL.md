---
name: area-tickets
description: Stage 3 of chotu-flow. Use to break an approved spec into ticket issues: Matt Pocock's to-tickets plus the area label, definition-of-done categories per ticket, and sub-issues with native blocking links published blockers first.
---

# area-tickets

An approved spec becomes **tracer-bullet** tickets: each a thin, complete path through every layer, demoable alone, sized for one fresh context. They are published as sub-issues of the spec, with native blocking links, so the **frontier** (tickets whose blockers are all closed) is always visible. Stage map, comment format and settings: `chotu-flow`.

**Wraps:** Matt Pocock's `to-tickets`. It is user-only, so an agent follows this file instead. **Where ours differs:**

- Two approvals: the owner's yes to the spec does not approve the breakdown. The breakdown waits for a second yes.
- Each body fills the docs repo's own ticket template (`paths.ticket_template`); the skill keeps no copy. It carries a stage block, its type (AFK or HITL), an estimate, the definition-of-done categories that apply, and the PR line: "the PR's `areas:` line names the area sections it changes" for code, "the PR's `invalidates:` line ..." for docs.
- Labels: `labels.ready` and the area label, `labels.area_prefix` plus the area page's `area:` value (for example `area:money/plans-and-prices`). The area label is created before the first ticket.
- Each ticket's top block starts with `Working now: none` and lists `Touches:`, the files and folders it will change, so the claim check can lock them.
- One call per ticket: `gh issue create --parent <spec> --blocked-by <numbers>` (`gh` 2.102 or newer has both flags), blockers first, so no second wiring pass.
- A pull request cannot be a native blocker. A wait on a PR goes in the body under "Also waits for".
- Sub-issues and blocking links work across repos, so a spec in the docs repo can hold code-repo tickets as real sub-issues.

**Who:** any agent, after claiming the spec (`chotu-flow`). The owner approves the breakdown.

## Steps

1. **Read the spec**: its body (the summary) and the comments since the approval.
2. **Draft the slices.** Prefactoring first. A wide refactor goes expand, migrate in batches, contract, instead of one vertical slice. For each ticket: title, what it delivers end to end, blocked by (ticket keys, or a PR link), type, estimate, definition-of-done categories, the paths it touches, acceptance criteria. A key is letters, digits, `-` and `_` only, so it cannot be a path.
3. **Get the second yes.** Send `owner.channel` a numbered list (title, blocked by, what it delivers) and ask three things: is the size of each right, are the blocking edges real, should any merge or split. Iterate. Done when the owner's words approving the breakdown are quoted in a spec comment.
4. **Plan the publish.** Write the breakdown as JSON (shape in `tickets.py --help`; `kind` is `code` or `docs`) and run `python3 <this skill's folder>/tickets.py plan breakdown.json --root <docs repo> --out <scratch dir>`. It orders blockers first, fails on a cycle or an unknown blocker, moves PR waits to "Also waits for", and writes `publish.sh` plus one body per ticket.
5. **Publish.** Read `publish.sh`, then run it. It creates the area label if missing, then each ticket with its parent and blockers in one call, and prints each new number.
6. **Update the spec.** Add a "Tickets" section: one line per ticket, its link and what it waits for. Rewrite the stage block to `4 Build`, naming the frontier. Comment `<agent> (<session>) · stage 3 → 4 · <n> tickets published`.

Done when every ticket is a sub-issue of the spec with its native blockers, the spec lists them, and the stage block names the frontier.

## Rules

- A ticket that counts records says "every one in the record at build time", and its build re-reads the record. A ticket whose data crosses repos names how it crosses.
- Ticket text uses the area's words and respects its rulings. Titles name the change, never a number that may change. File paths appear in `Touches:`, and in the text only when the name is a decision.
- The parent spec's body changes only in its stage block and its Tickets section.
