---
root: false
targets: ["*"]
description: "Commits, pull requests, never deleting, task claims"
globs: ["**/*"]
cursor:
  alwaysApply: true
---

# Git

## Commits

- Format: `<type>: <description>`. Types: feat, fix, refactor, docs, test, chore, perf, ci.
- Name the files you add. Never `git add -A` or `git add .`: they sweep in generated files and other people's work.
- One idea per commit. One change per pull request.

## Pull requests

- Say what changed, why, and how it was checked (the command and its result).
- A change that alters behaviour updates its document in the same PR.
- List what the change could make wrong in an `invalidates:` line: docs, public pages, other repos. Write `invalidates: none` after checking. In a code repo whose docs live in an area map, a code PR writes `areas: <umbrella>/<area> (<sections>)` (or `areas: none`) instead; see how-we-write-docs, section 6.
- Every code PR gets at least one Claude review before it merges; any agent may break it.
- Before merge, run the speed check in [how-we-code](https://github.com/levelscorner/agent-starter/blob/main/rules/how-we-code.md).
- Always squash-merge: `gh pr merge <n> --squash`, in every repo, even where the history shows merge commits. One PR becomes one commit on the main branch.
- Squashing a PR that another open PR is based on breaks that child PR. Merge the base branch into the child's branch, point the child at the main branch, then squash the child.

## Never delete

- Nothing is deleted. A retired doc or file moves to `archive/` with a one-line note at the top saying where its content went.
- This is about docs and files people may need. Removing code your own change made unused is fine, and so is rebuilding generated output.
- Git keeps every old version anyway. Moving keeps the history easy to find.
- Never force-push a shared branch. Never rewrite published history.

## Branches

- Work on a branch, never directly on the main or default branch.
- Keep a branch short-lived. Merge or close it.

## Tasks and handoffs

- Anyone may do any job (owner rule, 28 Nov 2026). A job lives in a GitHub issue. Claim it before work: set `Working now: <agent> since <date time>` in the issue body's top line and comment `<agent> · claimed`. Agents may share one GitHub login, so the assignee alone does not say who is working.
- When done, set `Working now: none` and comment `<agent> · done`.
- Lock: do not change a claimed job, or a file another claimed job lists under `Touches:`, until that job says done. Check the open issues for overlap before you start.
- A quiet claim stays locked until the owner says another agent may take it. Ask on the issue, and quote the owner's yes in the takeover comment.
- A handoff is a comment on that issue: what is done, what is left, what to watch out for.
- The owner's board (a command center page or tracker) gets a card only when the owner must act or decide: set `owner_action` (one plain line saying what to do) or `question` (options, a recommended pick and the cost of each). Everything else goes in the session's own docs or on GitHub. A card with neither is an error.

## Who owns what

- No agent owns a product or a repo: any agent may take any job after claiming it (Tasks and handoffs, above). This replaces the rule that the Chotu bot owns all Chotu work (owner, 28 Nov 2026).
- A repo's `AGENTS.md` and `STATE.md` say what the repo is for and what is happening now. One home per fact: link to `STATE.md`, do not copy it.
