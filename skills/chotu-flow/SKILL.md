---
name: chotu-flow
description: Entry point of the talk-to-ship flow for a repo that keeps one area page per topic. Use to find which stage an issue is in and which skill runs next, to pick a change's path by size, or before merging any pull request (gates check).
---

# chotu-flow

A change travels through GitHub issues, the **cache**, and is written into its area page, the **disk**, twice: when it is decided and when it ships. Area pages say what is true now; issues say what is changing. This skill is the map; each stage has its own skill.

**Setup.** The docs repo provides `docs/agents/flow.toml`, a copy of [config.example.toml](config.example.toml) with the repo's own names. Every script takes `--config <path>`; without it, it reads `./docs/agents/flow.toml`, then the example's values. Scripts need Python 3.11 or newer and nothing else.

Wraps no Matt Pocock skill. His skills each do one step; this one says which step you are on, a job his set leaves to the setup files and to the human.

## The stages

| Stage | Skill | Writes | Gate to the next stage |
|---|---|---|---|
| 0 Talk | `log-talk` | 3 lines in the day's log, with the source and the area | the owner rules, or the talk ends with no decision |
| 1 Decide | `record-decision` | the ruling with `replaces:`, decided numbers, the area's "Decided, not live" line, one docs PR | the decision check passes and the docs PR merges the same day |
| 2 Spec | `area-spec` | one spec issue, the nine area headings written as today → after | the owner approves the spec |
| 3 Tickets | `area-tickets` | sub-issues with native blocking links and the `area:` label | the owner approves the breakdown, a second yes; each ticket is ready for an agent |
| 4 Build | `build-ticket` | code PR with an `areas:` line, docs twin PR, the definition-of-done answers | the gates check prints ALLOW; the owner merges |
| 5 Ship | `ship-fold` | deployed; the spec's "Done when" checks pass on the live app; the change folded into the area page; spec and tickets closed | no closed spec still listed in the area's section 9 |
| 6 After | `retro` | a bug names the definition-of-done line that should have caught it, or adds one | none |

A skill that is not installed yet: do its row by hand, from this table and the rules below.

## Which stage am I in

1. Read the issue body, not its comments: `gh issue view <n> --json number,title,body,labels,state > issue.json`. The body's top block is the summary; comments are the history.
2. Run `python3 <this skill's folder>/flow.py stage issue.json`. It prints the stage, its status, who it waits on, the next skill and that stage's gate.
3. Done when you are running the printed skill, or you have pinged whoever it waits on with the issue link.

The **stage block** is the first line of every flow issue body. Whoever changes the state rewrites it:

```
> **Stage:** 3 Tickets · ready · **Area:** Umbrella › Area · **Type:** AFK · **Estimate:** 8 h
```

Status, the words after the stage name: `ready` (this stage's gate passed), `waiting on the owner`, `blocked`, `draft ready` (local work done, waiting on its gates); none, `draft started` or anything else means work in progress. The `labels.waiting_on_owner` label means waiting on the owner, whatever the status says.

## Size: which path

| Size | Example | Path |
|---|---|---|
| Tiny | a typo, a broken link | PR only, with `areas: none` |
| Small | one ticket, no new decision | issue, PR, merge, one changelog line |
| Medium | a feature with one or more decisions | stages 1 to 5 |
| Large | unclear, more than one session of work | Pocock's `wayfinder` map first, then stage 1 for each decision |

Money, safety and personal data are never Tiny. `python3 flow.py size tiny --touches money` prints the path such a change must take.

## Talking on issues

- Claim before work: assign yourself. A bot with no GitHub user of its own adds a `claimed:<bot>` label and a comment.
- Every comment starts with one line: `<agent> (<session>) · stage <n> · <what changed>`.
- Whoever changes the state rewrites the body's top block; the history goes in comments.
- Messages only ping: "see <issue or PR link>". A review request goes on the PR first, then the ping.
- Before filing a gap or a bug, search for an owner: an open issue or PR that already covers it gets a link, not a new issue.
- Close with a resolution comment: the answer in 3 to 5 lines, the text the area page folds in.
- Secrets and personal data stay out of issues.
- Code work lives in its code repo; decisions and docs-only work in the docs repo.

## Gates check: before any merge

Run it before merging anything, and before telling the owner a PR is ready.

1. `gh pr view <n> --json number,url,headRefOid,labels,files,body,comments,statusCheckRollup > pr.json`
2. `python3 <this skill's folder>/flow.py gates pr.json`, adding `--owner-yes "<the owner's words, date>"` once the owner has said yes.
3. ALLOW prints the merge command, guarded by the full 40-character head SHA (`--match-head-commit` refuses a short one). BLOCK lists each missing gate. Done when it prints ALLOW, or the BLOCK list is posted on the PR.

The gates:

- **Docs-only PR:** a decision check at this head (`Breaker: <bot> · decision check · head <sha>`, saying "no mismatch"); then a signed review approving at this head (`Reviewer: <bot> · head <sha>`, then `**Decision:** approve`), asked for by a comment on the PR, from a bot that did not write or dispatch it; CI green; the owner's yes.
- **Code PR:** breaker rounds (`Breaker: <bot> · round <n> · head <sha>`), clean at this head or `gates.break_rounds_max` rounds done, then one last fix push; at least one review by a Claude agent; a proof run in the sandbox at this head (`Proof run: sandbox · head <sha> · pass`); an `areas:` line in the body; CI green; the owner's yes.

A PR is docs-only when every changed file has an extension in `gates.docs_files` and none sits under `.github/`, `scripts/` or `tools/`; anything else gets the code gates, whatever its labels say.

A gate passed at an older head is missing: re-read every review and every blocking PR at its current head. Every bot may post under one GitHub login, so the owner's yes is the owner's own words, quoted with a date, never inferred from a login. The script cannot see who wrote a PR; checking that the reviewer is someone else is yours. Bots are reached only through issues and PRs.

## Build and ship until their skills exist

- A draft can be built before its blocker merges: `git merge-tree --write-tree HEAD <blocker head>` shows conflicts without touching the tree.
- Run the docs repo's own checks (`commands.check` in the config) on the area page before calling the page done. A generic router may suggest another test runner; run these.
- Choose a file format by its reason, and check the CI runtime has a reader for it before fixing it.
- The sync line in the state file (`paths.state`) is written after the merge, never before: many open PRs edit that file. A ticket with no docs PR of its own puts its line in the next docs PR and says where it went.
- "Ship" means deployed and every "Done when" check passing on the live app, not "all PRs merged".

## Doer

Any agent may run any stage once it has claimed the issue; others wait until it is done. `doers.<stage>` in the config names the usual doer; while it says "to confirm", run a stage only when the owner or the session that started you asked for it, and name yourself in the stage comment. The owner alone rules, approves specs and breakdowns, and merges.

## Lessons

Every lesson from running this flow, and the skill line that covers it: [LESSONS.md](LESSONS.md). A new lesson gets a line there and a home in a skill; `python3 flow.py lessons` fails when a lesson's home is missing.
