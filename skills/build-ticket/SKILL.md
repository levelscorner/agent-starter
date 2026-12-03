---
name: build-ticket
description: Stage 4 of chotu-flow. Use to build a claimed ticket into a pull request: Matt Pocock's implement, tdd and code-review, plus the definition of done, the areas line, the docs twin PR and the gates check.
---

# build-ticket

One ticket becomes one pull request that proves the ticket's acceptance criteria. The definition of done is the checklist, and its answers also land on the area page, so the next change starts from known proof. Stage map, claim rules, gates and settings: `chotu-flow`.

**Wraps:** Matt Pocock's `implement` and `implement-spec` (both user-only, so an agent follows this file), `tdd` and `code-review`. **What ours adds:**

- The claim comes first, with its lock on the ticket's `Touches:` paths.
- The PR body carries the definition of done, every line ticked or `n/a: <reason>`, and its line: a code PR `areas: <umbrella>/<area> (<sections>)` or `areas: none` after checking; a docs PR `invalidates:`.
- When the change alters how the area works, a docs twin PR updates the area page; both go to the owner together, and he merges both.
- The definition-of-done answers on tests, running and risk land in area sections 6, 7 and 8.
- The gates check before any merge into the default branch, and the owner's merge. His steps still run: `implement` commits to the branch and stops; `implement-spec` merges its ticket branches into its integration branch and marks its draft PR ready, and that PR then goes through the gates check to the owner.

**Who:** any agent, after claiming the ticket.

## Steps

1. **Claim** with `flow.py claim` (`chotu-flow`). Cut the branch from the repo's default branch, which is not always `main`. Commit in its own call: a shared hook rejects a chained command that contains `-n`. Update a pushed branch by merging main into it, never by a rebase or a force-push. Every command that writes commits takes its committer from git config, so in a public repo set `GIT_COMMITTER_NAME` and `GIT_COMMITTER_EMAIL` to the noreply identity.
2. **Read** the ticket, its spec's changes table, and each blocker at its current head. A draft may go ahead before a blocker merges when `git merge-tree --write-tree HEAD <blocker head>` shows no conflict.
3. **Build with `tdd`** at the spec's seams: a failing test first, then the code. A new file format is chosen by its reason, after checking that the CI runtime has a reader for it.
4. **Prove.** Run the repo's own checks: `commands.check` in the docs repo, the code repo's own test command. Run them on the area page before calling the page done. Switch each new guard off once and watch its test go red.
5. **Fill the PR body** from the repo's template: what changed, the ticket link (`Closes #<n>`), the `areas:` or `invalidates:` line, the definition of done. `python3 <this skill's folder>/build.py check body.md --code` (drop `--code` for a docs PR) prints ok. An `areas:` line is a code PR even without `--code`, so a line in `dod.never_na` still cannot be n/a. A check of the repo's that already fails on main is named in the PR as not this PR's own; a new check that would fail on main ships with a named known list, so CI stays green for everyone else.
6. **Docs twin.** `python3 build.py land body.md` lists which of the area's sections 6, 7 and 8 the ticked answers go to, and flags any the `areas:` line leaves out; other answers stay in the PR. Edit those sections in a docs PR in the docs repo, linked from the code PR.
7. **Review.** Self-check with `code-review`; the review the gates count comes from a Claude agent that did not write the PR. Post the review request on the PR in `chotu-flow`'s form (`Review request for <bot> · head <full sha> · check: ... · merge order: ...`), a fresh one whenever the head moves, then ping. Then the gates in `chotu-flow`: for code, breaker rounds and, in addition, a Claude review by an agent that did not write it; for docs, no breaker round and no decision check, only CI and a signed review, then the owner's yes. Only the owner merges.
8. **Hand over.** Run `flow.py gates` before reporting the PR ready, and report it through `owner.channel` (`chotu-flow`, "Reaching the owner"). Stopping before the merge: release the claim with `--status "draft ready"`; whoever takes it next claims again.

Done when the PR is open, `build.py check` prints ok, the docs twin is linked (or the PR says `areas: none`), the gates check has run, and the ticket's top line says where it stands.
