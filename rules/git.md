---
type: Rule
title: "Git"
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
- List what the change could make wrong in an `invalidates:` line: docs, public pages, other repos. Write `invalidates: none` after checking.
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

- A task lives in a GitHub issue. Take it by adding the label `in-progress` (create the label if the repo has none) and a comment: `claimed by <tool> <session>`.
- Release it when the PR merges, or after 24 hours with no update anyone may take it.
- A handoff is a comment on that issue: what is done, what is left, what to watch out for.
- The owner's board (a command center page or tracker) gets a card only when the owner must act or decide: set `owner_action` (one plain line saying what to do) or `question` (options, a recommended pick and the cost of each). Everything else goes in the session's own docs or on GitHub. A card with neither is an error.

## Who owns what

- One bot can own a product. The Chotu bot owns all work on Chotu: its repos, the chotu.studio site and its infrastructure.
- A bot that gets a request for a product it does not own hands it to the owning bot. It does not start the work itself.
- A repo's `AGENTS.md` and `STATE.md` say what the repo is for and what is happening now. One home per fact: link to `STATE.md`, do not copy it.
