---
name: chotu-flow
description: Entry point of the talk-to-ship flow for a repo that keeps one area page per topic. Use to find which stage an issue is in and which skill runs next, to pick a change's path by size, before merging any pull request (gates check), or when anyone says "sync karo" (sort the discussion and route each point). Acts only in a repo under the org named in `guard.org` (the guard).
---

# chotu-flow

A change travels through GitHub issues, the **cache**, and is written into its area page, the **disk**, twice: when it is decided and when it ships. Area pages say what is true now; issues say what is changing. This skill is the map; each stage has its own skill.

**The skills are a speed-up, never a dependency.** Where they are not installed (a fresh server, a bot in another tool), an agent follows [house-rules.md](house-rules.md), which gives the exact text each stage writes: log line, ruling, spec headings, ticket checkboxes, triage labels, handoff and resolution comment. Golden tests run each skill on one sample talk and fail unless its output is the text that file shows. A docs repo copies it into `docs/agents/`, beside its issue templates.

**Setup.** The docs repo provides `docs/agents/flow.toml`, a copy of [config.example.toml](config.example.toml) with the repo's own names. Every script takes `--config <path>`. `flow.py` with no `--config` reads `docs/agents/flow.toml` from the base branch, the branch the pull request merges into, and never from the checkout the pull request can edit. A script given `--root` reads `<root>/docs/agents/flow.toml`. Anything left out falls back to the example. Scripts need Python 3.11 or newer and nothing else.

**The guard** (the coordinator's call, 1 Dec 2026). The flow acts only in a repo whose `origin` remote is on github.com under `guard.org` (example defaults `example-org`: example-app, example-api, example-docs, example-craft, example-bench). Before writing anything, run `python3 <this skill's folder>/flow.py guard` in the repo where the work happens; `log-talk` and `record-decision` run it too when called through this skill. It reads `git remote get-url origin` with no shell. Anywhere else (EAG V3, leveldb, a folder that is not a git repo) it prints `not a example-org repo: using the plain Pocock flow; nothing is written to example-docs` and exits 1: use Pocock's own skills there, and write nothing to the docs repo.

**Wraps:** no single Matt Pocock skill; it routes between his (`to-spec`, `to-tickets`, `implement`, `wayfinder`, `triage`) and the house skills. The flow is a strict superset of his skills, version 1.3.1 (the owner's ruling, 1 Dec 2026): every heading, fixed line and step of his stays, in his order, and ours only adds. agent-starter's `tests/golden/pocock-1.3.1-parts.toml` lists his parts, and the golden runner fails when a house rules shape misses one or moves it. **What ours adds:**

- His set moves on when a person types the next command; ours adds the issue's top line, which says the stage, and `flow.py stage`, which names the next skill, so any agent can pick up the next step.
- What his set leaves out: the claim and its lock, the gates check before a merge, and the rule that money, safety and personal data are never Tiny.
- His triage labels keep his names; `decision-needed`, the area label and `docs-only` are added beside them (house rules section 5).

## The stages

| Stage | Skill | Writes | Gate to the next stage |
|---|---|---|---|
| 0 Talk | `log-talk` | first, the talk's bucket (decision, work, knowledge or none) and a duplicate check; then the talk's issue (body the summary, comments the history) and one line in the day's log, with the source, the area, the bucket and that issue's link | the owner rules, or the talk ends with no decision |
| 1 Decide | `record-decision` | the ruling with `replaces:` and its links, decided numbers, the area's "Decided, not live" line, one docs PR | CI green and a signed review approves at this head, then the owner's yes; the owner merges the docs PR (no decision check) |
| 2 Spec | `area-spec` | one spec issue, made from the talk issue's discussion (`to-spec`), the nine area headings written as today → after | the owner approves the spec |
| 3 Tickets | `area-tickets` | sub-issues with native blocking links and the `area:` label | the owner approves the breakdown, a second yes; each ticket is ready for an agent |
| 4 Build | `build-ticket` | code PR with an `areas:` line, docs twin PR, the definition-of-done answers | the gates check prints ALLOW; the owner merges |
| 5 Ship | `ship-fold` | deployed; the spec's "Done when" checks pass on the live app; the change folded into the area page; spec and tickets closed | no closed spec still listed in the area's section 9 |
| 6 After | `retro` | a bug names the definition-of-done line that should have caught it, or adds one | none |

**Where the work lives.** A technical or ongoing discussion lives in one GitHub issue: its body is the summary, its comments are the history. A spec is made from that issue's discussion, the way Pocock's `to-spec` makes one from a conversation; `to-tickets`, `grill-with-docs`, `triage` and `handoff` read the same issue. Sync is through GitHub only: a merged docs PR is the truth, and issues, tickets and PRs carry the work. Every log line, ruling (`RUL-n`), facts entry and area changelog line carries its links with numbers: issue #, PR # or `RUL-n`.

## Six skills for any stage

Six of Matt Pocock's skills run beside the stages (the owner's ruling, 30 Nov 2026). Each has a plain rule in [house-rules.md](house-rules.md) with the same output, and `python3 <this skill's folder>/shapes.py check <skill> <file>` prints `ok` on a text in that shape. `to-questionnaire`, `chief-of-staff` and `wait-what` are user-only, so an agent follows their house rules section.

| Skill | Use it when | Writes | By hand |
|---|---|---|---|
| `to-questionnaire` | any question for the owner, at any stage | his form, whole, holding one decision: 2 to 4 options, one recommended | section 8 |
| `chief-of-staff` | one session coordinates subagents on a long goal | one brief per subagent, links and paths only | section 9 |
| `research` | a decision or a build depends on looking something up; research comes first | `research/<YYYY-MM-DD>-<slug>.md`, every source dated | section 10 |
| `pr` | writing any PR body | a short, plain body: what, why, one picture, before and after, merge danger | section 11 |
| `code-review` | every code PR, at its current head, by a Claude agent that did not write it; required in addition to the breaker rounds, never in place of them | his two reports, also posted as the `Reviewer:` comment the gates check counts as the Claude review | section 12 |
| `wait-what` | the owner says a message did not land | the same message, said simply, with one example | section 13 |

## Sync karo

When anyone says **sync karo** (the owner's trigger, 1 Dec 2026), the agent that hears it (Claude, Grok, any session) files the discussion so far; nobody has to name a skill.

1. Run the guard. Outside the org it stops there.
2. Split the discussion into points. For each, check for a duplicate by reading first: the area page, the talk's issue (body and comments) and the rulings (`RUL-<nn>` files) of that area. A point already recorded in other words is a duplicate too, and the script's sort finds only the same words. Then run `python3 <this skill's folder>/flow.py sync --root <docs repo> --area <area id, or none> --kind <kind> --said '"<the words>"' [--issue-json issue.json] [--duplicate <where>]`, passing `--duplicate` when you found the point already recorded: the area page's path, the issue's URL (a comment's URL for one comment) or `RUL-<nn>`. It runs `log-talk`'s sort (house rules section 1), then prints the route, what to write and the report line; with `--duplicate`, the route is chit-chat, nothing is written and the report links where it lives. `--kind research` is a point to look up first.
3. Write what each route says. Every record links its issue and its PR with numbers.
4. Reply with one report line per point, filled in, in the order the points were said.

| Route | When the sort says | Writes | Report line |
|---|---|---|---|
| research | `knowledge`, kind `research` | a research note in the area's `research/` folder (`areas/lab/research/` when no area fits), in one docs PR, and its 3-line summary on an issue | `research · <issue> · <PR>` |
| decision | `decision` | a ruling or facts PR in the owner's exact words (`record-decision`) | `decision · <issue> · <PR> · RUL-<nn>` |
| work | `work` | a spec issue (`to-spec`, `area-spec`), then tickets (`to-tickets`, `area-tickets`) once the owner approves the spec | `work · <issue> · spec <the spec issue>` |
| knowledge | `knowledge` | a comment on the talk's issue | `knowledge · <the comment's link>` |
| chit-chat | `none`, or a duplicate | nothing | `chit-chat · nothing written`, and for a duplicate `; already recorded <where>` |

Every route but chit-chat also writes `log-talk`'s log line. Done when each point is routed, each record is written with its links, and the reply has one report line per point. The exact text of each route: house rules section 14.

## Which stage am I in

1. Read the issue body, not its comments: `gh issue view <n> --json number,title,body,labels,state,url > issue.json`. The body's top block is the summary; comments are the history.
2. Run `python3 <this skill's folder>/flow.py stage issue.json`. It prints the stage, its status, who it waits on, the next skill and that stage's gate.
3. Done when you have claimed the job (below) and are running the printed skill, or you have sent the issue link to whoever it waits on (for the owner, `owner.channel`).

The **stage block** is the first line of every flow issue body. Whoever changes the state rewrites it:

```
> **Stage:** 3 Tickets · ready · **Working now:** none · **Area:** Umbrella › Area · **Type:** AFK · **Estimate:** 8 h · **Touches:** `scripts/check.sh`, `skills/`
```

The `**Working now:**` field says who holds the job, or `none`; `**Touches:**` lists its paths. Status, the words after the stage name: `ready` (this stage's gate passed), `waiting on the owner`, `blocked`, `draft ready` (local work done, waiting on its gates); none, `draft started` or anything else means work in progress. The `labels.waiting_on_owner` label means waiting on the owner, whatever the status says.

## Size: which path

| Size | Example | Path |
|---|---|---|
| Tiny | a typo, a broken link | PR only, with `areas: none` |
| Small | one ticket, no new decision | issue, PR, merge, one changelog line |
| Medium | a feature with one or more decisions | stages 1 to 5 |
| Large | unclear, more than one session of work | Pocock's `wayfinder` map first, then stage 1 for each decision |

Money, safety and personal data are never Tiny. `python3 flow.py size tiny --touches money` prints the path such a change must take.

## Claim before work, release when done

There are no fixed roles: any agent may do any job it claims. All agents may share one GitHub login, so the claim lives in the top block, not in the assignee.

1. **Check.** Get the issue and every open issue in the repos this job touches (`repos` in the config), each as JSON with `number,title,body,state,url`: `gh issue list --repo <repo> --state open --limit 500 --json number,title,body,state,url > open-<repo>.json`.
2. **Claim.** `python3 <this skill's folder>/flow.py claim issue.json open-*.json --agent "<agent> (<session>)"`. ALLOW prints the new top line (`Working now: <agent> (<session>) since <YYYY-MM-DD HH:MM> <zone>`, for example `Working now: Claude Code (docs-system) since 2026-12-01 10:30 IST`) and the comment. Assign yourself, write that line into the body, and post `<agent> (<session>) · stage <n> · claimed`, all before the first change. A board field that mirrors Working now gets the same value.
3. **Release.** On finishing: `python3 flow.py release issue.json --agent "<agent> (<session>)" --status "<new status>"`. In one step, write its top line (`Working now: none`, the new status such as `draft ready`) into the body and post `<agent> (<session>) · stage <n> · done`; a "done" comment under a top line that still says in progress misleads every reader.

`--agent` is the full `<agent> (<session>)`; a claim is yours only when that whole name matches.

The **lock**: each ticket's top block lists `Touches:`, the files and folders it changes, in backticks. Paths compare without case, `.` and `..` are resolved, `.` or `/` means the whole repo, a trailing `*` or `**` means the folder, and any other pattern is refused. Another claim's pattern locks that prefix: a star after a slash locks the folder, and a star inside a name (`skills/chotu*`) locks every path that continues that name. A claimed job, and every path another claimed job lists, stay untouched until that job says done. BLOCK names the job in the way.

A claim never expires by time. To take over a quiet claim, ask on its issue and through `owner.channel`; take it only after the owner's yes, quoted in the takeover comment.

## Reaching the owner

Every question for the owner, every merge-yes request and every status report goes to `owner.channel`, one question at a time. A question is one form (`to-questionnaire`, house rules section 8); when the owner says it did not land, say it again simply (`wait-what`, section 13). When that names a coordinating session, nobody asks the owner in their own chat, even when the owner is reading it. An answer the channel relays counts as the owner's word: quote it with who relayed it and the date, for example `--owner-yes "<words>, relayed by <channel>, <date>"`.

## Talking on issues

- Every comment starts with one line: `<agent> (<session>) · stage <n> · <what changed>`, the claim and release comments too (`· stage <n> · claimed`, `· stage <n> · done`). A triage comment puts Pocock's disclaimer line, `> *This was generated by AI during triage.*`, above it.
- Whoever changes the state rewrites the body's top block; the history goes in comments.
- Messages only ping: "see <issue or PR link>". Bots are reached only through issues, docs and PR comments, never by email.
- A review request is a PR comment, posted before any ping: `Review request for <bot> · head <full 40-character sha> · check: <what> · merge order: <after which PR>`. Post a fresh one whenever the head moves. A request with no answer after about 2 hours goes to whoever coordinates, who raises it with the owner.
- Only the agent in Working now edits a body; anyone else comments. Re-read the body right before writing it: an edit overwrites with no compare.
- Before filing a gap or a bug, search for an owner: an open issue or PR that already covers it gets a link, not a new issue.
- Every open PR links its issue, so lists generated from issues reach it.
- Titles name the change, never a number that may change.
- Close with a resolution comment: the answer in 3 to 5 lines, the text the area page folds in, then its links with numbers (`ship.py resolution` in `ship-fold`).
- Secrets and personal data stay out of issues.
- Code work lives in its code repo; decisions and docs-only work in the docs repo.

## Gates check: before any merge

Run it before merging anything, and before telling the owner a PR is ready.

1. `gh pr view <n> --json number,url,headRefOid,labels,files,body,comments,statusCheckRollup > pr.json`
2. `python3 <this skill's folder>/flow.py gates pr.json`, adding `--owner-yes "<the owner's words, date>"` once the owner has said yes (asked and relayed through `owner.channel`). In a repo with no CI, run its own check and pass `--local-check "<command>: <result>"`.
3. ALLOW prints the command the owner merges with, guarded by the full 40-character head SHA (`--match-head-commit` refuses a short one); only the owner runs it. BLOCK lists each missing gate. Done when it prints ALLOW and the owner has the PR link, or the BLOCK list is posted on the PR.

The gates:

- **Docs-only PR:** no breaker round and no decision check; CI green and a signed review approving at this head (`Reviewer: <bot> · head <sha>`, then `**Decision:** approve`), asked for by a review request on the PR, from a bot that did not write or dispatch it; then the owner's yes. An approval with a scope or a condition ("only", "once", "unless", "pending", "but", a bracket) is not an approval: only a bare `approve` counts. Docs PRs keep their `invalidates:` line.
- **Code PR:** breaker rounds (`Breaker: <bot> · round <n> · head <sha>`), clean at this head; in addition to the breaker rounds, at least one review by a Claude agent that did not write the PR: its `Reviewer: <Claude agent> (<session>) · head <sha>` comment (`code-review`) approving at this head with a bare `approve`, which a breaker round never replaces (any agent may break it); a proof run in the sandbox at this head (`Proof run: sandbox · head <sha> · pass`); the line `areas: <umbrella>/<area> (<sections>)` or `areas: none` in the body; CI green. At most `gates.break_rounds_max` rounds. When that last round is not clean, the script prints OWNER DECISION and no merge command: the owner decides. A pull request that still carries the label `breaker:found` is blocked.
- **The owner's yes, and the merge:** only the owner merges a docs PR, after his yes in chat, so a docs PR always needs it; no agent, bot or workflow merges one. A code PR needs it too unless the repo sets `gates.owner_yes = false` (the default is `true`); a PR that changes a file in `gates.owner_yes_paths`, such as the merge rules, always needs it. The owner merges every PR.

In a public repo, `gates.merge_flags` adds `--author-email <noreply address>`, so the merge commit carries no personal email.

A PR is docs-only when every changed file is a text doc (`gates.docs_files`) or an image inside `gates.image_dirs`, and none sits under `.github/`, `scripts/` or `tools/`; anything else gets the code gates, whatever its labels say.

A review names its head as `· head <sha>`, `(head <sha>)`, or a `Head:` or `Head reviewed:` line, and its decision as `**Decision:**`, `Decision:` or `Verdict:`. A gate passed at an older head is missing: re-read every review and every blocking PR at its current head. The last review from each reviewer at this head counts, and one objection blocks even when a later review approves. A comment counts only when `author.login` is in `owner.logins` (the example login is a placeholder); the repo is public, so any other comment is ignored. When `gates.ci_checks` lists names, those checks must be green. A secret scanner does not stand in for them. `gates.merge_flags` is only `--squash`, `--merge` or `--rebase`. Every bot may post under one GitHub login, so the owner's yes is the owner's own words, quoted with a date, never inferred from a login. The script cannot see who wrote a PR; checking that the reviewer is someone else is yours.

## The other skills

- `build-ticket`, stage 4: the code, the definition of done, the `areas:` line and the docs twin PR.
- `ship-fold`, stage 5: proof on the live app, then the spec folded into the area page.
- `issue-handoff`, any stage: passing a job to the next agent as an issue comment.
- `docs-librarian`, after every merge and once a week: the sync steps and the sweep for docs with no home.
- Every check runs the docs repo's own commands (`commands.check` in the config). A generic router may suggest another test runner; run these.

## Who does what

Anyone does any work, after claiming it. The owner alone rules, approves specs and breakdowns, and merges.

## Lessons

Every lesson from running this flow, and the skill line that covers it: [LESSONS.md](LESSONS.md). A new lesson gets a line there and a home in a skill; `python3 flow.py lessons` fails when a lesson's home is missing.
