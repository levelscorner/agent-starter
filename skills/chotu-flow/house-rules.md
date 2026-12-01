---
type: Reference
title: "Chotu-flow house rules"
description: "The exact text each chotu-flow stage writes, as plain rules an agent with no skills installed follows by hand."
---
# Chotu-flow house rules

The chotu-flow skills are a speed-up, never a dependency. An agent with none of them installed (a fresh server, a bot in another tool) follows this file and writes the same text the skills write: the same lines, in the same order, with the same labels. A docs repo copies this file into `docs/agents/`, beside its `flow.toml`; its issue templates hold the spec and ticket headings.

How to read a shape: `<name>` is filled in, and everything else is written exactly as shown. Label and repo names are the defaults of `flow.toml`, which a repo may rename. Each shape ends with the text for one sample talk. agent-starter's golden tests (`tests/golden/house-rules/`) run each skill on that talk and fail unless its output is the text shown here.

**The sample talk.** On 30 Nov 2026 at 09:30, in a planning chat, the owner said "a job stuck for ten minutes should fail and tell the user". The talk lives in issue 41 of `example-org/docs`.

## Where the work lives

- A technical or ongoing discussion lives in one GitHub issue: its body is the summary, its comments are the history.
- Sync is through GitHub only: a merged docs PR is the truth; issues, tickets and PRs carry the work.
- A spec is made from an issue's discussion: the body and comments of the talk's issue, and the rulings it links (Pocock's `to-spec`). `to-tickets`, `grill-with-docs`, `triage` and `handoff` read the same issue.
- Every log line, ruling, facts entry and area changelog line carries its links with numbers, each written one way:

| Link to | Written |
|---|---|
| an issue | `[#<n>](https://github.com/<owner>/<repo>/issues/<n>)` |
| a pull request | `[PR #<n>](https://github.com/<owner>/<repo>/pull/<n>)` |
| a ruling | `RUL-<nn>`, at least two digits: `RUL-08` |

- The first line of a flow issue's body is its stage block, as the repo's issue template shows it. Every comment starts with `<agent> (<session>) · stage <n> · <what changed>`.
- A claim writes `Working now: <agent> (<session>) since <YYYY-MM-DD HH:MM> <zone>` into the stage block, for example `Working now: Claude Code (docs-system) since 2026-12-01 10:30 IST`, and posts `<agent> (<session>) · stage <n> · claimed`. A release writes `Working now: none` and posts `<agent> (<session>) · stage <n> · done`.
- A docs PR gets no breaker round and no decision check: CI green and a signed review, then the owner's yes, and only the owner merges it. A code PR gets breaker rounds and, in addition, a Claude review (section 12).

## The guard: PlatypusEngine repos only

The chotu flow acts only in a repo whose `origin` remote is on github.com under the org in `guard.org`: `PlatypusEngine`, whose repos are chotu, clotho, chotu-docs, chotu-craft and chotu-bench (the coordinator's call, 1 Dec 2026). Before writing anything, `chotu-flow`, sync karo (section 14), and `log-talk` and `record-decision` when called through it, run `python3 <chotu-flow's folder>/flow.py guard` in the repo where the talk happens. It reads `git remote get-url origin`, with no shell, and takes the https and ssh forms; an org or a host that only starts with the right name is another one.

Anywhere else, such as EAG V3, leveldb or a folder that is not a git repo, it prints one line and exits 1. The agent then follows Pocock's own skills and writes nothing to the docs repo. By hand: run `git remote get-url origin`; unless it is github.com and the org, say the same line and stop.

`flow.py sync` in agent-starter's own repo, with the default settings:

<!-- golden: house-rules/sync-guard-elsewhere/expected.txt -->
```text
not a PlatypusEngine repo: using the plain Pocock flow; nothing is written to chotu-docs
exit: 1
```

## 1. Sort the talk, then its log line (stage 0, `log-talk`)

Before anything is written, the talk goes into exactly one bucket (the owner's ruling, 30 Nov 2026):

| Bucket | The talk holds | What is written | `talk.py sort --kind` |
|---|---|---|---|
| 1 `decision` | a decision or a number | a ruling (`RUL-<nn>`, section 2) and/or a facts entry, then the log line | `ruling`, `number` |
| 2 `work` | work to do | an issue: a spec (section 3, `to-spec`) or tickets (section 4, `to-tickets`), then the log line | `work` |
| 3 `knowledge` | lasting knowledge: a technical why, a lesson, a trade-off, or a point to look up first | a comment on the talk's issue or a line on the area page (for research, a research note: section 14), then the log line | `why`, `lesson`, `trade-off`, `research` |
| 4 `none` | not for docs: status, chit-chat, a one-off question, or a point already recorded | nothing, and no log line; at most a link to where it already lives | `status`, `chit-chat`, `question` |

- **Duplicates first.** Read the area page and the talk's issue, body and comments. A point that is already there is linked, never copied: the talk goes in bucket 4 and the reply gives the link. `talk.py sort` finds the same words; a point said in other words is a duplicate too.
- **When unsure,** ask yourself one line: "will someone need this in 6 months?" Yes is bucket 3, no is bucket 4 (`--kind unsure --six-months yes` or `no`). Never ask the owner.
- Buckets 1 to 3 put the talk on its issue as a comment (the comment line, the owner's exact words in quotes, the outcome), write their record, then add one log line.

`talk.py sort` prints three lines:

```text
bucket: <decision | work | knowledge | none> (<its number>, <its name>[: <why, when unsure or already recorded>])
duplicate check: <not found in <the places checked> | found <where> | skipped, fewer than 3 words to compare>
write: <what the bucket writes>; then the log line with --bucket <bucket>
```

For bucket 4 the last line is `write: nothing, and no log line`, and for a duplicate `write: nothing, and no log line; link to it instead of copying it`.

The sample talk, sorted before anything is written:

<!-- golden: house-rules/sort/expected.txt -->
```text
bucket: decision (1, decision or number)
duplicate check: not found in areas/backend/generation-queue/README.md or [#41](https://github.com/example-org/docs/issues/41)
write: a ruling with record-decision, and a facts entry for a decided number; then the log line with --bucket decision
```

The same words said again, once issue 41 holds them:

<!-- golden: house-rules/sort-duplicate/expected.txt -->
```text
bucket: none (4, not for docs: already recorded)
duplicate check: found in a comment on [#41](https://github.com/example-org/docs/issues/41#issuecomment-102)
write: nothing, and no log line; link to it instead of copying it
```

### The log line

One short line per talk, in `log/<YYYY-MM-DD>.md`, always linking the issue where the talk lives; a line with no issue link is refused. No issue yet: open one first, its body the talk's summary. The talk itself (the exact words, the outcome) goes in that issue's comments, never in the log. No field holds a `·` or a line break.

```text
- <HH:MM> · <who spoke> · <source> · area: <umbrella>/<area> · bucket: <decision | work | knowledge> · issue: [#<n>](https://github.com/<owner>/<repo>/issues/<n>)
```

A new day's file starts with this header. The `area:` line is there only when the docs repo sets `paths.log_area`, for a check that needs an area on every new doc:

```text
---
type: Log
title: "Log: <YYYY-MM-DD>"
description: "What was said on <YYYY-MM-DD>: one line per talk, with its source, area, bucket and issue link."
area: <paths.log_area>
---
# <YYYY-MM-DD>
```

The sample talk's log line:

<!-- golden: house-rules/log-line/expected.txt -->
```text
- 09:30 · owner · chat, planning session · area: backend/generation-queue · bucket: decision · issue: [#41](https://github.com/example-org/docs/issues/41)
```

## 2. Ruling (stage 1, `record-decision`)

One file per ruling: `decisions/rulings/RUL-<nn>-<slug>.md`, where the slug is the title in lower case, each run of characters other than `a-z` and `0-9` one `-` (none at either end), cut to its first 8 words. A ruling with no link is refused: it links the talk's issue, and any PR or ruling it rests on, one per line. The skill prints `file: <path>`, then the file's text.

```text
---
type: Ruling
title: "RUL-<nn>: <title>"
description: "<title>."
number: <n>
date: <YYYY-MM-DD>
status: stands
area: <umbrella>/<area>
replaces: "<what it replaces, or none>"
source: "<where and when the owner said it>"
confirmed: false
---
# RUL-<nn>: <title>

**Status:** stands. **Date:** <YYYY-MM-DD>. **Area:** <umbrella>/<area>.

## The owner's words

- "<the owner's exact words>"

## Links

- <a link with its number>

## Replaces

<what it replaces, or none>

## Confirmation

Waiting for the owner to confirm these words on the decision's issue.
```

The same ruling reaches two more places, each with its links:

- the facts file: the decided number's `set_by = "RUL-<nn>"`;
- the area page's changelog: `- <YYYY-MM-DD>: <what changed, in one line> (RUL-<nn>, [#<n>](https://github.com/<owner>/<repo>/issues/<n>))`.

The sample talk's ruling:

<!-- golden: house-rules/ruling/expected.txt -->
```text
file: decisions/rulings/RUL-08-stuck-jobs-fail-after-ten-minutes.md
---
type: Ruling
title: "RUL-08: Stuck jobs fail after ten minutes"
description: "Stuck jobs fail after ten minutes."
number: 8
date: 2026-11-30
status: stands
area: backend/generation-queue
replaces: "none"
source: "chat, planning session, 30 Nov 2026"
confirmed: false
---
# RUL-08: Stuck jobs fail after ten minutes

**Status:** stands. **Date:** 2026-11-30. **Area:** backend/generation-queue.

## The owner's words

- "a job stuck for ten minutes should fail and tell the user"

## Links

- [#41](https://github.com/example-org/docs/issues/41)
- RUL-02

## Replaces

none

## Confirmation

Waiting for the owner to confirm these words on the decision's issue.
```

## 3. Spec (stage 2, `area-spec`)

Made from the talk's issue: its body, its comments and the rulings it links. The title is `Spec: <the outcome>`; the labels are `decision-needed` and the area label:

```text
gh issue create --repo <repo> --title "Spec: <the outcome>" --body-file body.md --label decision-needed --label area:<umbrella>/<area>
```

The body fills the repo's spec template and keeps its headings, in its order:

- Line 1 is the stage block: `> **Stage:** 2 Spec · waiting on the owner · **Working now:** none · **Area:** <Umbrella › Area> · **Touches:** the area page · **Next:** the owner approves`.
- The `## ` headings: Problem Statement, Solution, Decisions so far, User Stories, Changes by section, Implementation Decisions, Testing Decisions, Tickets, Done when, Gates, Out of Scope, Open questions for the owner.
- Decisions so far: each ruling, quoted, with its date and links.
- User Stories: numbered lines, `1. As a <who>, I want <what>, so that <why>.`
- Changes by section: `### Now`, then one `### ` per numbered section of the area page (`### 1. What the user gets` to `### 9. In flight`), each with a `- **Today:** ` and a `- **After:** ` line, never empty (`No change.`, or `None, because ...`). Now's After reads `Live: ... Decided, not live: ...`; 9's After is `generated from the issues`.
- Tickets: empty until stage 3.
- Done when: `- [ ] <a check on the live app>` lines.

On the owner's yes, `decision-needed` comes off, `ready-for-agent` goes on, and the stage block reads `2 Spec · ready`.

The sample talk's spec body (the sample template has the area sections 1, 2 and 9; `spec.py check` prints `ok` on it):

<!-- golden: house-rules/spec/body.md -->
```markdown
> **Stage:** 2 Spec · waiting on the owner · **Working now:** none · **Area:** Backend › Generation queue · **Touches:** the area page · **Next:** the owner approves

## Problem Statement

A stuck job waits with no end, and the user is never told. Made from the talk on [#41](https://github.com/example-org/docs/issues/41).

## Solution

A job with no progress for ten minutes fails, and the user sees why.

## Decisions so far

- RUL-08: "a job stuck for ten minutes should fail and tell the user" (owner, 30 Nov 2026, [#41](https://github.com/example-org/docs/issues/41))

## User Stories

1. As a user, I want a stuck job to fail with a message, so that I am not left waiting.
2. As the owner, I want one timeout for every job, so that support can explain it.

## Changes by section

### Now

- **Today:** Live: jobs retry twice. Decided, not live: none.
- **After:** Live: jobs retry twice. Decided, not live: stuck jobs fail after ten minutes.

### 1. What the user gets

- **Today:** a stuck job spins with no end
- **After:** a stuck job fails after ten minutes, with a message

### 2. How it works

- **Today:** no timeout
- **After:** the queue fails a job with no progress for ten minutes

### 9. In flight

- **Today:** none
- **After:** generated from the issues

## Implementation Decisions

- One timeout for every job, set by RUL-08.

## Testing Decisions

- A test job that never finishes fails at ten minutes.

## Tickets

## Done when

- [ ] A job stuck for ten minutes fails and shows its message on the live app.

## Gates

- The gates check prints ALLOW.

## Out of Scope

- How many times a job retries.

## Open questions for the owner

1. None, because RUL-08 settles the timeout.
```

## 4. Tickets (stage 3, `area-tickets`)

After the owner's second yes, for the breakdown. Each ticket is a sub-issue of the spec, published blockers first, with the labels `ready-for-agent` and the area label. The area label is made first when the repo lacks it:

```text
gh label create area:<umbrella>/<area> --repo <repo> --description 'Area: <Umbrella › Area>'
gh issue create --repo <repo> --parent <spec> --title '<title>' --body-file <key>.md --label ready-for-agent --label area:<umbrella>/<area> --blocked-by <its blockers' numbers, comma-separated>
```

`--blocked-by` is left out for a ticket with no blockers.

The body fills the repo's ticket template:

```text
> **Stage:** 3 Tickets · ready · **Working now:** none · **Area:** <Umbrella › Area> · **Type:** <AFK or HITL> · **Estimate:** <n> h · **Touches:** `<path>`, `<path>`

<the template's hidden note, kept as it is>

## Parent

<#<n> for a spec in the same repo, else the spec's URL>

## What to build

<what works end to end>

## Acceptance criteria

- [ ] <one line per criterion>
- [ ] Definition of done: categories <A, B> apply; every line ticked or `n/a: reason`
- [ ] The PR's `areas:` line names the area sections it changes

## Also waits for

<one line per open PR it waits for: - <PR URL> merged (a pull request cannot be a native blocker); or none>
```

A docs ticket's last checkbox is instead ``- [ ] The PR's `invalidates:` line names the docs it changes or makes stale``.

The skill prints the order, the publish script, then each body. The sample talk's one ticket:

<!-- golden: house-rules/tickets/expected.txt -->
```text
order: stuck-jobs
==> publish.sh <==
#!/usr/bin/env bash
# Publishes 1 ticket under https://github.com/example-org/docs/issues/42, blockers first. Generated by tickets.py; read it before running.
set -euo pipefail
cd "$(dirname "$0")"
REPO=example-org/app

# The area label first: publishing with a missing label fails.
labels=$(gh label list --repo "$REPO" --limit 1000 --json name --jq '.[].name')
grep -qxF area:backend/generation-queue <<<"$labels" || gh label create area:backend/generation-queue --repo "$REPO" --description 'Area: Backend › Generation queue'

t_stuck_jobs=$(gh issue create --repo "$REPO" --parent https://github.com/example-org/docs/issues/42 --title 'Stuck jobs fail and tell the user' --body-file stuck-jobs.md --label ready-for-agent --label area:backend/generation-queue)
t_stuck_jobs=${t_stuck_jobs##*/}
echo 'stuck-jobs: #'"$t_stuck_jobs"
==> stuck-jobs.md <==
> **Stage:** 3 Tickets · ready · **Working now:** none · **Area:** Backend › Generation queue · **Type:** AFK · **Estimate:** 3 h · **Touches:** `app/queue/`

<!-- How this issue works: the quote block above is the summary. Claim it before work; release it when done. -->

## Parent

https://github.com/example-org/docs/issues/42

## What to build

The queue fails a job with no progress for ten minutes and shows the user why.

## Acceptance criteria

- [ ] a test job that never finishes fails at ten minutes
- [ ] the user sees the message on the live app
- [ ] Definition of done: categories T apply; every line ticked or `n/a: reason`
- [ ] The PR's `areas:` line names the area sections it changes

## Also waits for

none
```

## 5. Triage labels

These are all the flow's labels:

| Label (`flow.toml` key) | On | When |
|---|---|---|
| `decision-needed` (`labels.waiting_on_owner`) | a spec, or any issue that waits on the owner | until the owner's yes |
| `ready-for-agent` (`labels.ready`) | an approved spec, and every ticket | once its gate passed: any agent may claim it |
| `area:<umbrella>/<area>` (`labels.area_prefix`) | every spec and ticket | always; the name is the area page's `area:` |
| `docs-only` (`labels.docs_only`) | a pull request | every changed file is a text doc |

## 6. Handoff comment (any stage, `issue-handoff`)

Posted on the job's issue by whoever stops before the job is done; in the same step the stage block says `Working now: none` and its `Next:` matches. `**Waits on:**` is there only when something waits, `**Skills to load:**` only when a skill is named. Links and paths only, at most 25 lines, no secrets, no email addresses.

```text
<agent> (<session>) · stage <n> · handoff

**Done:** <what is finished>
**Next:** <the next agent's first step>
**Waits on:** <who or what>
**Read:**
- <a URL>
- `<a repo path>`
**Skills to load:** <skill>, <skill>
```

The sample talk's handoff, from the agent building its ticket:

<!-- golden: house-rules/handoff/expected.txt -->
```text
Claude Code (sample) · stage 4 · handoff

**Done:** the timeout and its test, on a local branch
**Next:** open the PR with its areas: line
**Read:**
- https://github.com/example-org/app/issues/43
- `app/queue/timeout.py`
```

## 7. Resolution comment (closing, `ship-fold`)

Every issue closes with one, after the docs PR that folds it into the area page has merged: the answer in 3 to 5 lines (the text the area page folds in), then its links with numbers, the folding PR first.

```text
<agent> (<session>) · stage <n> · resolved

- <answer line>
- <answer line>
- <answer line>

**Links:** <link>, <link>
```

The sample talk's resolution, on its spec:

<!-- golden: house-rules/resolution/expected.txt -->
```text
Claude Code (sample) · stage 5 · resolved

- A job with no progress for ten minutes fails.
- The user sees a message saying the job timed out.
- The area page says so in sections 1 and 2.

**Links:** [PR #44](https://github.com/example-org/docs/pull/44), RUL-08
```

## The six skills of 30 Nov

Six of Matt Pocock's skills join the flow (the owner's ruling, 30 Nov 2026). Each has a plain rule below that gives the same output, so an agent without the skill writes the same text. Three of them (`to-questionnaire`, `chief-of-staff`, `wait-what`) are user-only, so an agent always follows its section here. `python3 <chotu-flow's folder>/shapes.py check <skill> <file>` prints `ok` on a text in the shape, whoever wrote it.

## 8. Question for the owner (any stage, `to-questionnaire`)

Every question for the owner is one form: one decision, two to four options, one of them recommended, and enough context to answer without opening anything. It goes to `owner.channel`, one question at a time, and on the decision's issue, which carries the `decision-needed` label until the answer.

- Line 1 names the decision. The `**From:**` line says who asks, links the issue and says what waits on the answer.
- Context: one to three lines.
- One `### ` question, one idea, ending with `?`. Each option says what follows and what it costs. Exactly one is `(recommended)`. Then `**Answer:**`.
- Name things, never bare numbers: "the stuck-jobs ruling", with a number only inside a link.
- At most 20 lines.

**Where ours differs:** Pocock's form is a discovery questionnaire with many questions grouped by theme; ours asks one decision per form, with a recommended pick, because the owner answers one question at a time.

````markdown
# Question for the owner: <the decision in a few words>

**From:** <agent> (<session>) · **Issue:** [#<n>](https://github.com/<owner>/<repo>/issues/<n>) · **Waits on it:** <what waits on the answer>

## Context

<one to three lines>

## The question

### <the one question>?

1. **<option>** (recommended): <what follows, and its cost>
2. **<option>**: <what follows, and its cost>

**Answer:**
````

The sample talk's open question:

<!-- golden: house-rules/to-questionnaire/form.md -->
```markdown
# Question for the owner: does a timed-out job retry?

**From:** Claude Code (sample) · **Issue:** [#41](https://github.com/example-org/docs/issues/41) · **Waits on it:** the stuck-jobs spec

## Context

A job with no progress for ten minutes now fails, under the stuck-jobs ruling. Every job retries twice, under the retries ruling. Nobody has said whether a timeout uses those retries.

## The question

### Does a job that times out use its retries?

1. **No, it fails at once** (recommended): the user hears within ten minutes.
2. **Yes, it retries**: a slow job gets more tries, but the user may wait thirty minutes.

**Answer:**
```

## 9. Brief to a subagent (a long goal, `chief-of-staff`)

One session holds a long goal and gets it done through subagents, each with one brief.

- The coordinating session keeps the goal and its decisions; the work happens in subagents, so its own context stays free.
- A brief points, it never pastes: links and repo paths only. The subagent reads what they point to.
- A report comes back in the shape `Report:` names. The coordinator records reports without relaying them, and asks the owner one question at a time (section 8).
- Two tracks at once: finish this job, and after each report make one change that helps the next job (a check, a lint rule, a line in a doc).
- No secrets and no email addresses; at most 25 lines.

**Where ours differs:** Pocock's skill is a stance for the coordinator; ours adds the brief's fixed labels, so every subagent starts the same way.

```text
Goal: <the long goal, one line>
Task: <this subagent's one job>
Where: <repo> · branch <branch> · worktree <path>
Read first:
- <a link, or a `repo path`>
Rules: <the standing rules, by name>
Done when: <the check that proves it>
Report: <what comes back, and its shape>
```

The brief for the sample talk's ticket:

<!-- golden: house-rules/chief-of-staff/brief.md -->
```text
Goal: stuck jobs fail after ten minutes and tell the user, live on the app
Task: build the stuck-jobs ticket into one pull request
Where: example-org/app · branch stuck-jobs · worktree .claude/worktrees/stuck-jobs
Read first:
- https://github.com/example-org/app/issues/43
- https://github.com/example-org/docs/issues/42
- `app/queue/`
Rules: claim before work; never force-push; never change a money number
Done when: the PR is open, its tests pass and the gates check has run
Report: the PR link, the full head sha, the CI result and one line of notes
```

## 10. Research note (before a decision or a build, `research`)

Research comes first: a decision or a build that depends on looking something up waits for its note. The note is saved in the repo as `research/<YYYY-MM-DD>-<slug>.md` (or in the folder the repo already keeps research in) and linked from the talk's issue.

- Primary sources first: the vendor's docs, the source code, the spec.
- Each finding ends with its label and source: `(research: [<title>](<url>), updated <YYYY-MM-DD>, read <YYYY-MM-DD>)`, `(measured: <command>, run <YYYY-MM-DD>)` or `(seen: <where>, <YYYY-MM-DD>)`. A page that shows no date says `no date shown`.
- Two or three options in a table, then the pick and why.
- `## Not checked` lists every source that failed or was left out, or `- none`. A failed source is "not checked", never "nothing found".
- Cite only links you opened; never guess a URL.

**Where ours differs:** Pocock's note has no fixed shape; ours has the header every doc carries, dated sources, options and a pick.

```markdown
---
type: Research
title: "<the question, short>"
description: "<the answer, in one sentence>"
date: <YYYY-MM-DD>
---
# <the question, short>

**Question:** <the question>
**Answer:** <the answer and the pick, in one line>

## Findings

1. <one claim>. (research: [<title>](<url>), updated <YYYY-MM-DD>, read <YYYY-MM-DD>)

## Options

| Option | For | Against |
|---|---|---|
| <option> | <for> | <against> |

## Pick

<the pick and why>

## Not checked

- <a source that failed or was left out, and why>
```

The research behind the sample talk's build:

<!-- golden: house-rules/research/2026-11-30-stuck-job-timeout.md -->
```markdown
---
type: Research
title: "How a Python worker fails a job with no progress"
description: "asyncio.timeout(), moved forward on each progress tick, fails only a job that stopped moving."
date: 2026-11-30
---
# How a Python worker fails a job with no progress

**Question:** how does the queue's Python worker fail a job that shows no progress for ten minutes?
**Answer:** wrap the job in `asyncio.timeout()` and move its deadline forward on each progress tick.

## Findings

1. `asyncio.wait_for` cancels the job and raises `TimeoutError` when its timeout passes; the timeout counts the whole run. (research: [Python docs, Coroutines and Tasks](https://docs.python.org/3/library/asyncio-task.html), updated 2026-11-30, read 2026-11-30)
2. `asyncio.timeout()`, added in Python 3.11, does the same for a block of code, and its `reschedule()` moves the deadline. (research: [Python docs, Coroutines and Tasks](https://docs.python.org/3/library/asyncio-task.html), updated 2026-11-30, read 2026-11-30)

## Options

| Option | For | Against |
|---|---|---|
| `asyncio.wait_for` | one call | a slow job that is still moving fails too |
| `asyncio.timeout()`, rescheduled on each tick | fails only a job that stopped moving | every job must report progress |
| a sweep every minute | works for any worker | one more scheduled task to run |

## Pick

`asyncio.timeout()`, rescheduled on each progress tick: it fails only a job that stopped moving, which is what the ruling asks.

## Not checked

- Celery's time limits: the app does not use Celery.
```

## 11. PR body (stage 4, `pr`)

Short and plain: the plan doc holds the depth, the PR body points to it.

- `**What:**` and `**Why:**` first, one line each, then the issue link: `Closes #<n>` on the last PR of an issue, `Part of #<n>` before it.
- `## Summary`: the smallest picture that makes the point, in a fenced block: a diff sketch, a call tree or a file tree.
- `## Evidence`: before and after, as a run or its output.
- `## Merge danger`: a one-way door cannot be walked back (deleted data, a public promise); a two-way door can. The blast radius is one word.
- The `areas:` line on a code PR, the `invalidates:` line on a docs PR. The repo's own template, such as the definition of done, follows.
- At most 30 lines before the definition of done. No Co-Authored-By or "Generated with" lines.

**Where ours differs:** Pocock's body starts at the Summary; ours adds the What and Why lines, the issue link and the `areas:` line the gates check reads.

````markdown
**What:** <what changed, one plain line>
**Why:** <why, one plain line>. Closes #<n>

## Summary

```<diff or text>
<the smallest picture>
```

## Evidence

- **Before:** <a run or its output>
- **After:** <a run or its output>

## Merge danger

**Door:** <one-way or two-way>. **Blast radius:** <one word>.

areas: <umbrella>/<area> (<sections>)
````

The sample talk's code PR:

<!-- golden: house-rules/pr/body.md -->
````markdown
**What:** a job with no progress for ten minutes fails and tells the user.
**Why:** the owner's stuck-jobs ruling. Closes #43

## Summary

```diff
 on(tick)
   for job in running
+    if job.no_progress_for >= 10 minutes
+      fail(job, "timed out")
+      tell(job.user)
```

## Evidence

- **Before:** `pytest tests/test_timeout.py` fails: the stuck test job is still running at ten minutes.
- **After:** the same command passes: the job fails at ten minutes with its message.

## Merge danger

**Door:** two-way. **Blast radius:** queue.

areas: backend/generation-queue (1. What the user gets, 2. How it works)
````

## 12. Code review (stage 4, `code-review`)

The review a Claude agent gives every code PR, in addition to its breaker rounds, never in place of them (the owner's ruling, 1 Dec 2026: code PRs still get breaker rounds). Its first line is the `Reviewer:` line the gates check counts as the Claude review; a breaker round never counts as it.

- A Claude agent that did not write the PR reviews it at its current head; a new head needs a new review.
- Two lists, kept apart: Standards (the repo's written rules, and code smells as judgement calls) and Spec (what the ticket asked for: missing, extra or wrong). Never merge or rerank them.
- One line per finding: where, what, and the rule or the spec line it breaks. A clean list says `- none: <why>`.
- `**Summary:**` gives the findings per list and the worst in each. `**Decision:**` is `approve` or `changes`, bare.
- Posted as a comment on the PR.

**Where ours differs:** Pocock's review prints its two reports in the session; ours is a PR comment with the head and a bare decision, so the gates check can read it.

```text
Reviewer: <Claude agent> (<session>) · head <full 40-character sha>

## Standards

- <where>: <what> (<the rule, or "judgement call: <smell>">)

## Spec

- <where>: <what> (<the spec line>)

**Summary:** Standards <n> findings, worst: <one line>. Spec <n> findings, worst: <one line>.
**Decision:** <approve or changes>
```

The review of the sample talk's code PR:

<!-- golden: house-rules/code-review/review.md -->
```text
Reviewer: Claude Code (sample) · head 3f2a9c1e5b7d4a6f8e0c2b4d6f8a0c2e4b6d8f0a

## Standards

- `app/queue/timeout.py:12`: the ten minutes is a bare number; name it `STUCK_AFTER` (judgement call: mysterious name).

## Spec

- none: the PR does what the ticket asks, and nothing more.

**Summary:** Standards 1 finding, worst: the bare number. Spec 0 findings.
**Decision:** approve
```

## 13. Re-explain (any time, `wait-what`)

When the owner says a message did not land ("I do not understand", "wait, what?"), say it again, simply.

- The point in one line first. Then where we are, then one example with real values, before and after. Last, what you need from the owner: one question, or nothing.
- Short sentences: at most 20 words, one idea each, plain words, the glossary's names (Simplified Technical English).
- Name things, never bare numbers: a PR, issue or ruling by what it is, its number only inside a link.
- Nothing new: the same message, said simply. At most 12 lines.

**Where ours differs:** Pocock's skill is a prompt the owner types; ours fixes the four parts, so every re-explanation has the same shape.

```text
**In one line:** <the point, in plain words>

**Where we are:** <how we got here, one or two short sentences>

**Example:**
- Before: <a real case, as it was>
- After: <the same case, now>

**What I need from you:** <one question, or nothing>
```

The sample ruling, re-explained:

<!-- golden: house-rules/wait-what/re-explain.md -->
```text
**In one line:** a job that stops moving now fails after ten minutes, and the user sees why.

**Where we are:** before, a stuck job spun with no end. You ruled that it should fail and tell the user ([its issue](https://github.com/example-org/docs/issues/41)).

**Example:**
- Before: a video job freezes at 40%. The user waits all day.
- After: the same job fails at minute ten. The user sees "this job timed out".

**What I need from you:** nothing.
```

## 14. Sync karo (any time, `chotu-flow`)

When anyone says **sync karo** (the owner's trigger, 1 Dec 2026), the agent that hears it (Claude, Grok, any session) files the discussion so far, with no skill named:

1. The guard (above). Elsewhere, it stops there.
2. Split the discussion into points, and sort each one (section 1) into its route: `python3 <chotu-flow's folder>/flow.py sync --root <docs repo> --area <umbrella>/<area, or none> --kind <kind> --said '"<the words>"' [--issue-json issue.json]`. `--kind research` is a point to look up first; the other kinds are section 1's.
3. Write what the route says. Every record links its issue and its PR with numbers.
4. Reply to whoever said it with one report line per point, in the order the points were said, each `<...>` filled in.

| Route | The sort says | Written | Report line |
|---|---|---|---|
| research | `knowledge`, kind `research` | a research note (section 10) in the area's `research/` folder, or `areas/lab/research/` when no area fits, in one docs PR; its 3-line summary on an issue | `research · <issue> · <PR>` |
| decision | `decision` | a ruling (section 2) or a facts entry, in the owner's exact words, in one docs PR | `decision · <issue> · <PR> · RUL-<nn>` |
| work | `work` | a spec issue (section 3, `to-spec`), then its tickets (section 4, `to-tickets`) once the owner approves the spec | `work · <issue> · spec <the spec issue>` |
| knowledge | `knowledge` | a comment on the talk's issue | `knowledge · <the comment's link>` |
| chit-chat | `none` | nothing, and no log line | `chit-chat · nothing written` |

Every route but chit-chat also writes the log line (section 1). A talk with no issue yet gets one in the docs repo first; for research, its body is the 3-line summary.

`flow.py sync` prints:

```text
guard: <owner>/<repo>, so the chotu flow applies
bucket: <decision | work | knowledge | none> (<its number>, <its name>[: <why>])
duplicate check: <as in section 1>
route: <research | decision | work | knowledge | chit-chat>
issue: <[#<n>](https://github.com/<owner>/<repo>/issues/<n>), the talk's issue | none yet: open one in <owner>/<repo> first, its body <the talk's summary | the 3-line summary>>
write: <the route's record>
then: <what follows, ending with the log line>
report: <route> · <its links with numbers>
```

For chit-chat, only three lines follow the duplicate check: `route: chit-chat`, `write: nothing, and no log line` and `report: chit-chat · nothing written`. A point already recorded adds `; link to it instead of copying it` to the second and `; already recorded <where>` to the third.

The research summary, three lines, after the comment line in a comment, or alone as a new issue's body:

```text
**Question:** <the question>
**Answer:** <the answer and the pick, in one line>
**Note:** `<the note's path>` in [PR #<n>](https://github.com/<owner>/<repo>/pull/<n>)
```

The knowledge comment:

```text
<agent> (<session>) · stage 0 · knowledge

"<the words as said>"

<why they last, in one line>
```

The sample talk, one point per route, in `example-org/docs`:

Research: "find out how a Python worker can fail a job that stops moving".

<!-- golden: house-rules/sync-research/expected.txt -->
```text
guard: example-org/docs, so the chotu flow applies
bucket: knowledge (3, lasting knowledge)
duplicate check: not found in areas/backend/generation-queue/README.md or [#41](https://github.com/example-org/docs/issues/41)
route: research
issue: [#41](https://github.com/example-org/docs/issues/41), the talk's issue
write: a research note (house rules section 10) at areas/backend/generation-queue/research/<YYYY-MM-DD>-<slug>.md, in one docs PR
then: the 3-line summary as a comment on the issue; then the log line with --area backend/generation-queue --bucket knowledge
report: research · [#41](https://github.com/example-org/docs/issues/41) · [PR #<pr>](https://github.com/example-org/docs/pull/<pr>)
```

Decision: the owner's "a job stuck for ten minutes should fail and tell the user".

<!-- golden: house-rules/sync-decision/expected.txt -->
```text
guard: example-org/docs, so the chotu flow applies
bucket: decision (1, decision or number)
duplicate check: not found in areas/backend/generation-queue/README.md or [#41](https://github.com/example-org/docs/issues/41)
route: decision
issue: [#41](https://github.com/example-org/docs/issues/41), the talk's issue
write: a ruling (house rules section 2) or a facts entry, in the owner's exact words, linking the issue, in one docs PR
then: the log line with --area backend/generation-queue --bucket decision
report: decision · [#41](https://github.com/example-org/docs/issues/41) · [PR #<pr>](https://github.com/example-org/docs/pull/<pr>) · RUL-<nn>
```

Work: "build the timeout into the queue and show the user a message".

<!-- golden: house-rules/sync-work/expected.txt -->
```text
guard: example-org/docs, so the chotu flow applies
bucket: work (2, work to do)
duplicate check: not found in areas/backend/generation-queue/README.md or [#41](https://github.com/example-org/docs/issues/41)
route: work
issue: [#41](https://github.com/example-org/docs/issues/41), the talk's issue
write: a spec issue made from the issue (house rules section 3), with to-spec or area-spec
then: tickets (house rules section 4), with to-tickets or area-tickets, once the owner approves the spec; then the log line with --area backend/generation-queue --bucket work
report: work · [#41](https://github.com/example-org/docs/issues/41) · spec [#<spec>](https://github.com/<owner>/<repo>/issues/<spec>)
```

Knowledge: "the timeout counts from the last progress tick, so a slow job that still moves never fails".

<!-- golden: house-rules/sync-knowledge/expected.txt -->
```text
guard: example-org/docs, so the chotu flow applies
bucket: knowledge (3, lasting knowledge)
duplicate check: not found in areas/backend/generation-queue/README.md or [#41](https://github.com/example-org/docs/issues/41)
route: knowledge
issue: [#41](https://github.com/example-org/docs/issues/41), the talk's issue
write: a comment on the issue: the comment line, the words as said in quotes, then why they last in one line
then: the log line with --area backend/generation-queue --bucket knowledge
report: knowledge · [#41](https://github.com/example-org/docs/issues/41#issuecomment-<id>)
```

Chit-chat: "thanks, that reads well".

<!-- golden: house-rules/sync-chit-chat/expected.txt -->
```text
guard: example-org/docs, so the chotu flow applies
bucket: none (4, not for docs)
duplicate check: not found in areas/backend/generation-queue/README.md or [#41](https://github.com/example-org/docs/issues/41)
route: chit-chat
write: nothing, and no log line
report: chit-chat · nothing written
```
