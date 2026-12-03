---
type: Reference
title: "Chotu-flow house rules"
description: "The exact text each chotu-flow stage writes, as plain rules an agent with no skills installed follows by hand."
---
# Chotu-flow house rules

The chotu-flow skills are a speed-up, never a dependency. An agent with none of them installed (a fresh server, a bot in another tool) follows this file and writes the same text the skills write: the same lines, in the same order, with the same labels. A docs repo copies this file into `docs/agents/`, beside its `flow.toml`; its issue templates hold the spec and ticket headings.

How to read a shape: `<name>` is filled in, and everything else is written exactly as shown. Label and repo names are the defaults of `flow.toml`, which a repo may rename. Each shape ends with the text for one sample talk. agent-starter's golden tests (`tests/golden/house-rules/`) run each skill on that talk and fail unless its output is the text shown here.

**Pocock's parts stay.** The flow is a strict superset of Matt Pocock's skills, version 1.3.1 (the owner's ruling, 1 Dec 2026): every heading, fixed line and step his skill writes stays, in his order, and ours only adds: sections between or after his, extra lines, extra places it is posted. Each section below says what ours adds. agent-starter's `tests/golden/pocock-1.3.1-parts.toml` lists his parts, and its golden runner fails when a shape marked `<!-- pocock: ... -->` here misses one or moves it. Those copied parts are © 2026 Matt Pocock, used under the MIT Licence; the copyright and permission notice are in [CREDITS.md](../CREDITS.md).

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

- The first line of a flow issue's body is its stage block, as the repo's issue template shows it. Every comment starts with `<agent> (<session>) · stage <n> · <what changed>`; a triage comment puts Pocock's disclaimer line above it (section 5).
- A claim writes `Working now: <agent> (<session>) since <YYYY-MM-DD HH:MM> <zone>` into the stage block, for example `Working now: Claude Code (docs-system) since 2026-12-01 10:30 IST`, and posts `<agent> (<session>) · stage <n> · claimed`. A release writes `Working now: none` and posts `<agent> (<session>) · stage <n> · done`.
- A docs PR gets no breaker round and no decision check: CI green and a signed review, then the owner's yes, and only the owner merges it. A code PR gets breaker rounds and, in addition, a Claude review (section 12).

## The guard: only repos under guard.org

The chotu flow acts only in a repo whose `origin` remote is on github.com under the org in `guard.org` (example default `example-org`, with example-app, example-api, example-docs, example-craft and example-bench). The docs repo's `flow.toml` sets the real names (the coordinator's call, 1 Dec 2026). Before writing anything, `chotu-flow`, sync karo (section 14), and `log-talk` and `record-decision` when called through it, run `python3 <chotu-flow's folder>/flow.py guard` in the repo where the talk happens. It reads `git remote get-url origin`, with no shell, and takes the https and ssh forms; an org or a host that only starts with the right name is another one.

Anywhere else, such as EAG V3, leveldb or a folder that is not a git repo, it prints one line and exits 1. The agent then follows Pocock's own skills and writes nothing to the docs repo. By hand: run `git remote get-url origin`; unless it is github.com and the org, say the same line and stop.

`flow.py sync` in agent-starter's own repo, with the default settings:

<!-- golden: house-rules/sync-guard-elsewhere/expected.txt -->
```text
not a example-org repo: using the plain Pocock flow; nothing is written to example-docs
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

- **Duplicates first.** Read the area page, the talk's issue (body and comments) and the area's rulings (`RUL-<nn>` files). A point that is already there is linked, never copied: the talk goes in bucket 4 and the reply gives the link. `talk.py sort` finds only the same words; a point recorded in other words is a duplicate too, so reading comes first, and sync karo takes what you found as `--duplicate <where>` (section 14).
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

Made from the talk's issue: its body, its comments and the rulings it links. Pocock's `to-spec` steps stay, in his order: explore the repo (its glossary's words, and the rulings and ADRs in the area); sketch the seams where the change is tested, the existing and highest ones first, and check them with the owner (one question, section 8); then write the spec in his template and publish it. The title is `Spec: <the outcome>`; the labels are `decision-needed` and the area label:

```text
gh issue create --repo <repo> --title "Spec: <the outcome>" --body-file body.md --label decision-needed --label area:<umbrella>/<area>
```

The body fills the repo's spec template, which keeps Pocock's seven headings in his order; ours are added between and after them:

<!-- pocock: to-spec/spec -->
```markdown
> **Stage:** 2 Spec · waiting on the owner · **Working now:** none · **Area:** <Umbrella › Area> · **Touches:** the area page · **Next:** the owner approves

## Problem Statement
## Solution
## Decisions so far
## User Stories
## Changes by section
## Implementation Decisions
## Testing Decisions
## Tickets
## Done when
## Gates
## Out of Scope
## Further Notes
## Open questions for the owner
```

- Line 1 is the stage block.
- Decisions so far: each ruling, quoted, with its date and links.
- User Stories: numbered lines, `1. As a <who>, I want <what>, so that <why>.`
- Changes by section: `### Now`, then one `### ` per numbered section of the area page (`### 1. What the user gets` to `### 9. In flight`), each with a `- **Today:** ` and a `- **After:** ` line, never empty (`No change.`, or `None, because ...`). Now's After reads `Live: ... Decided, not live: ...`; 9's After is `generated from the issues`.
- Testing Decisions: Pocock's three (what makes a good test, which modules, the tests already like it), and the seams the owner confirmed.
- Tickets: empty until stage 3.
- Done when: `- [ ] <a check on the live app>` lines.
- Gates: the gates each PR of the change passes, as `chotu-flow`'s gates check lists them: a docs PR gets CI green and a signed review, then the owner's yes, with no decision check and no breaker round, and only the owner merges it; a code PR gets breaker rounds, with a Claude review on top (section 12). `spec.py check` refuses Gates that ask for a decision check.
- Further Notes: any further notes about the change, or `None.`

On the owner's yes, `decision-needed` comes off, Pocock's `ready-for-agent` goes on, and the stage block reads `2 Spec · ready`.

**What ours adds:** the stage block; the sections Decisions so far, Changes by section, Tickets, Done when and Gates between his, and Open questions for the owner after his Further Notes; the area label; and a wait for the owner's yes before his `ready-for-agent` label goes on, with `decision-needed` until then.

The sample talk's spec body (the sample template has the area sections 1, 2 and 9; `spec.py check` prints `ok` on it):

<!-- pocock: to-spec/spec -->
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

- A good test runs a job through the queue and checks only what the user sees: the job's state and its message.
- Tested: the queue. Tests already like it: the queue's retry tests.
- The seam the owner confirmed: a test job that never finishes fails at ten minutes.

## Tickets

## Done when

- [ ] A job stuck for ten minutes fails and shows its message on the live app.

## Gates

- The gates check prints ALLOW.

## Out of Scope

- How many times a job retries.

## Further Notes

- The ten minutes count from the job's last progress tick.

## Open questions for the owner

1. None, because RUL-08 settles the timeout.
```

## 4. Tickets (stage 3, `area-tickets`)

Pocock's `to-tickets` steps stay, in his order: gather the spec, explore the code, draft tracer-bullet slices with their blocking edges, quiz the owner, then publish blockers first. His quiz is the owner's second yes, the one for the breakdown: a numbered list to `owner.channel`, each ticket with his three lines, then his three questions (is each ticket the right size, is each blocking edge real, should any merge or split), until the owner says yes:

<!-- pocock: to-tickets/breakdown -->
```text
1. **Title**: <a short name>
   - **Blocked by**: <the tickets that must finish first, or none>
   - **What it delivers**: <the end-to-end behaviour it makes work>
```

Each ticket is a sub-issue of the spec, published blockers first, with the labels `ready-for-agent` and the area label. Its blockers are written twice: as GitHub's native blocking links (`--blocked-by`), and in Pocock's `## Blocked by` section, which lists each blocking ticket by number. The area label is made first when the repo lacks it:

```text
gh label create area:<umbrella>/<area> --repo <repo> --description 'Area: <Umbrella › Area>'
gh issue create --repo <repo> --parent <spec> --title '<title>' --body-file <key>.md --label ready-for-agent --label area:<umbrella>/<area> --blocked-by <its blockers' numbers, comma-separated>
```

`--blocked-by` is left out for a ticket with no blockers. A blocker's number is known only once it is made, so the publish script fills each one into the body's `## Blocked by` as it goes.

The body fills the repo's ticket template, which keeps Pocock's four headings in his order:

<!-- pocock: to-tickets/issue -->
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

## Blocked by

<one line per blocking ticket: - <its title> (#<n>); or None (can start immediately)>

## Also waits for

<one line per open PR it waits for: - <PR URL> merged (a pull request cannot be a native blocker); or none>
```

A docs ticket's last checkbox is instead ``- [ ] The PR's `invalidates:` line names the docs it changes or makes stale``. A ticket that waits only for pull requests says `None among the tickets; it waits for the pull requests under Also waits for.` under `## Blocked by`.

**What ours adds:** the stage block; the definition-of-done and PR-line checkboxes after his criteria; GitHub's native blocking links beside his `## Blocked by` (his skill leaves the section out when native links are set; the owner keeps both, 1 Dec 2026); `## Also waits for` after it, for pull requests, which cannot be native blockers; the area label beside his `ready-for-agent`; the owner as the one his quiz asks.

The skill prints the order, the publish script, then each body. The sample talk's one ticket:

<!-- pocock: to-tickets/issue -->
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

## Blocked by

None (can start immediately)

## Also waits for

none
```

## 5. Triage labels and comments (`triage`)

Pocock's `triage` roles keep his label names, and the flow's labels are added beside them (the owner's ruling, 1 Dec 2026). As he says, every triaged issue or PR carries one category role and one state role; two state roles at once go to the owner before anything else. These are all the labels:

<!-- pocock: triage/roles -->
| Label (`flow.toml` key) | Kind | On | When |
|---|---|---|---|
| `bug` | category (Pocock) | an issue or PR | something is broken |
| `enhancement` | category (Pocock) | an issue or PR | a new feature or an improvement |
| `needs-triage` | state (Pocock) | an issue or PR | the maintainer has yet to evaluate it |
| `needs-info` | state (Pocock) | an issue or PR | waiting on the reporter for more information |
| `ready-for-agent` (`labels.ready`) | state (Pocock) | a fully specified issue, an approved spec, every ticket | once its gate passed: any agent may claim it |
| `ready-for-human` | state (Pocock) | an issue or PR | a person must build it (for a PR: merge it), with the reason in its brief |
| `wontfix` | state (Pocock) | an issue or PR | it will not be done; closed with his comment |
| `decision-needed` (`labels.waiting_on_owner`) | ours | a spec, or any issue that waits on the owner | until the owner's yes; it sits beside the state role, and never stands in for `needs-info` |
| `area:<umbrella>/<area>` (`labels.area_prefix`) | ours | every spec and ticket | always; the name is the area page's `area:` |
| `docs-only` (`labels.docs_only`) | ours | a pull request | every changed file is a text doc |

His states move as he says: an unlabelled issue goes to `needs-triage`, then to `needs-info`, `ready-for-agent`, `ready-for-human` or `wontfix`; `needs-info` goes back to `needs-triage` once the reporter answers. His steps stay too: gather the context (with his already-built and already-rejected checks), recommend, verify the claim, grill if needed, then apply the outcome; a quick override is done as the owner says, and earlier triage notes are read first.

What needs attention: his three lists, oldest first, each line tagged `[issue]` or `[PR]`:

<!-- pocock: triage/attention -->
```text
1. **Unlabeled**: <n>, never triaged
   - [issue] <title> (#<n>): <one line>
2. **`needs-triage`**: <n>, evaluation in progress
3. **`needs-info` with reporter activity since the last triage notes**: <n>, to look at again
```

Every triage comment starts with his disclaimer line; ours adds the comment line under it. `needs-info` posts his triage notes:

<!-- pocock: triage/needs-info -->
```markdown
> *This was generated by AI during triage.*

<agent> (<session>) · stage <n> · triage: needs-info

## Triage Notes

**What we've established so far:**

- <a point>

**What we still need from you (@<reporter>):**

- <a specific question>
```

`ready-for-agent` posts his agent brief; `ready-for-human` posts the same brief and says why a person must do it:

<!-- pocock: triage/agent-brief -->
```markdown
> *This was generated by AI during triage.*

<agent> (<session>) · stage <n> · triage: ready-for-agent

## Agent Brief

**Category:** <bug or enhancement>
**Summary:** <one line>

**Current behavior:**
<what happens now>

**Desired behavior:**
<what should happen, with its edge cases>

**Key interfaces:**
- `<a type, function or config shape>`: <what changes and why>

**Acceptance criteria:**
- [ ] <a testable criterion>

**Out of scope:**
- <what this does not change>
```

`wontfix` closes the issue with a comment: already built (where it lives), a rejected bug (a polite reason), or a rejected enhancement, which also gets his file `.out-of-scope/<concept>.md`:

<!-- pocock: triage/out-of-scope -->
```markdown
# <Concept>

<what this project does not do>

## Why this is out of scope

<the lasting reason>

## Prior requests

- #<n>: "<the request's title>"
```

**What ours adds:** `decision-needed`, the area label and `docs-only` beside his roles; the comment line under his disclaimer; the owner as his maintainer, asked through `owner.channel`.

## 6. Handoff comment (any stage, `issue-handoff`)

Pocock's `handoff` steps stay: the handoff is saved in the system's temp folder (`$TMPDIR`, else `/tmp`), it names the skills the next agent should load in his suggested skills part, it links what other records already hold instead of copying it, it leaves out secrets and personal data, and it fits what the next session will do. Whoever stops before the job is done also posts the same text on the job's issue; in the same step the stage block says `Working now: none` and its `Next:` matches. `**Waits on:**` is there only when something waits; `**Suggested skills:**` is always there, `none` when no skill applies. Links and paths only, at most 25 lines, no email addresses.

<!-- pocock: handoff/handoff -->
```text
<agent> (<session>) · stage <n> · handoff

**Done:** <what is finished>
**Next:** <the next agent's first step>
**Waits on:** <who or what>
**Read:**
- <a URL>
- `<a repo path>`
**Suggested skills:** <skill>, <skill>
```

**What ours adds:** the same text posted as a comment on the job's issue, so a bot on another machine can read it; the comment line, the Done, Next, Waits on and Read parts; the stage block and the claim's release in the same step; a 25-line limit.

The sample talk's handoff, from the agent building its ticket:

<!-- pocock: handoff/handoff -->
<!-- golden: house-rules/handoff/expected.txt -->
```text
Claude Code (sample) · stage 4 · handoff

**Done:** the timeout and its test, on a local branch
**Next:** open the PR with its areas: line
**Read:**
- https://github.com/example-org/app/issues/43
- `app/queue/timeout.py`
**Suggested skills:** build-ticket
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

Six of Matt Pocock's skills join the flow (the owner's ruling, 30 Nov 2026). Each has a plain rule below that gives the same output, his parts and steps kept and ours added, so an agent without the skill writes the same text. Three of them (`to-questionnaire`, `chief-of-staff`, `wait-what`) are user-only, so an agent always follows its section here. `python3 <chotu-flow's folder>/shapes.py check <skill> <file>` prints `ok` on a text in the shape, whoever wrote it.

## 8. Question for the owner (any stage, `to-questionnaire`)

Every question for the owner is one form in Pocock's questionnaire structure, kept whole. His steps stay: who it goes to (the owner, who holds the decision), what is needed back (the one decision), then the form, written to `to-questionnaire-<slug>.md` with its path reported. It also goes to `owner.channel`, one question at a time, and on the decision's issue, which carries the `decision-needed` label until the answer.

- Line 1 names the decision. `**Purpose:**` says why it is asked and what rides on it. The `**From:**` line says who asks, to whom and how the answer is used, then links the issue and says what waits on the answer.
- `## Context`: one to three lines, enough to answer without opening anything. `## How to answer`: by when, and that "I don't know" is a useful answer.
- `## The question` is his theme heading: one `### ` question, one idea, ending with `?`; his `_Why this matters:_` line where the question could be misread; the options, each saying what follows and what it costs, exactly one `(recommended)`; then his answer stub, `> **Answer:**`.
- `## Anything else?` is his closing catch-all.
- Name things, never bare numbers: "the stuck-jobs ruling", with a number only inside a link.
- At most 30 lines.

**What ours adds:** one decision per form, so the owner answers one question at a time; two to four options under the question, one recommended; the issue link and what waits on the answer on his `**From:**` line; the post to `owner.channel` and on the decision's issue.

<!-- pocock: to-questionnaire/questionnaire -->
````markdown
# Question for the owner: <the decision in a few words>

**Purpose:** <why this is asked, and the decision that rides on it>

**From:** <agent> (<session>), **To:** the owner, **How your answers will be used:** <where the answer goes> · **Issue:** [#<n>](https://github.com/<owner>/<repo>/issues/<n>) · **Waits on it:** <what waits on the answer>

## Context

<one to three lines>

## How to answer

<by when, and how long it takes>. "I don't know" is a useful answer.

## The question

### <the one question>?

_Why this matters: <only where the question could be misread>_

1. **<option>** (recommended): <what follows, and its cost>
2. **<option>**: <what follows, and its cost>

> **Answer:**

## Anything else?

<anything we did not ask that we should know?>
````

The sample talk's open question:

<!-- pocock: to-questionnaire/questionnaire -->
<!-- golden: house-rules/to-questionnaire/form.md -->
```markdown
# Question for the owner: does a timed-out job retry?

**Purpose:** the stuck-jobs spec cannot say how a timeout ends until this is decided.

**From:** Claude Code (sample), **To:** the owner, **How your answers will be used:** the stuck-jobs spec quotes it · **Issue:** [#41](https://github.com/example-org/docs/issues/41) · **Waits on it:** the stuck-jobs spec

## Context

A job with no progress for ten minutes now fails, under the stuck-jobs ruling. Every job retries twice, under the retries ruling. Nobody has said whether a timeout uses those retries.

## How to answer

Today, in one line. "I don't know" is a useful answer.

## The question

### Does a job that times out use its retries?

_Why this matters: it decides whether the user hears in ten minutes or in thirty._

1. **No, it fails at once** (recommended): the user hears within ten minutes.
2. **Yes, it retries**: a slow job gets more tries, but the user may wait thirty minutes.

> **Answer:**

## Anything else?

Anything about stuck jobs we did not ask that we should know?
```

## 9. Brief to a subagent (a long goal, `chief-of-staff`)

One session holds a long goal and gets it done through subagents, each with one brief.

- The coordinating session keeps the goal and its decisions; the work happens in subagents, so its own context stays free.
- A brief points, it never pastes: links and repo paths only. The subagent reads what they point to.
- A report comes back in the shape `Report:` names. The coordinator records reports without relaying them, and asks the owner one question at a time (section 8).
- Two tracks at once: finish this job, and after each report make one change that helps the next job (a check, a lint rule, a line in a doc).
- Pocock's stance stays whole: subagents run in the background, so the coordinator stays in the talk; where the harness allows, it suggests recurring schedules that help the goal; before any work it improves the agents' world (narrow functions, lint rules that force correctness, a coding-standards file, data sources such as logs, test databases and a browser), and it allows no workarounds.
- No secrets and no email addresses; at most 25 lines.

**What ours adds:** the brief's fixed labels, so every subagent starts the same way; the report shape; the coordinator recording reports without relaying them.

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

Research comes first: a decision or a build that depends on looking something up waits for its note. Pocock's steps stay: a background agent does the reading, so the session keeps working; it reads primary sources and follows each claim back to the source that owns it; it writes one Markdown file that cites each claim's source, saved where the repo keeps such notes: `research/<YYYY-MM-DD>-<slug>.md`, or the folder the repo already keeps research in. The note is linked from the talk's issue.

- Primary sources first: the vendor's docs, the source code, the spec.
- Each finding ends with its label and source: `(research: [<title>](<url>), updated <YYYY-MM-DD>, read <YYYY-MM-DD>)`, `(measured: <command>, run <YYYY-MM-DD>)` or `(seen: <where>, <YYYY-MM-DD>)`. A page that shows no date says `no date shown`.
- Two or three options in a table, then the pick and why.
- `## Not checked` lists every source that failed or was left out, or `- none`. A failed source is "not checked", never "nothing found".
- Cite only links you opened; never guess a URL.

**What ours adds:** his note has no fixed shape, so ours adds one: the header every doc carries, the question and answer lines, a label and dates on each finding's source, options and a pick, and `## Not checked`.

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
- `## Evidence`: before and after, as a run or its output: `- **Before:** <...>`, with `**After:** <...>` on the next line, under it.
- `## Merge Danger`: `**Door:** <one-way or two-way>`, then `**Blast Radius:** <one word>`, each on its own line, each with an optional line under it. A one-way door cannot be walked back (deleted data, a public promise); a two-way door can.
- The `areas:` line on a code PR, the `invalidates:` line on a docs PR. The repo's own template, such as the definition of done, follows.
- At most 30 lines before the definition of done. No Co-Authored-By or "Generated with" lines.

**What ours adds:** his three sections stay with his headings and lines; ours adds the What and Why lines and the issue link before them, and after them the `areas:` line the gates check reads and the repo's own template.

<!-- pocock: pr/body -->
````markdown
**What:** <what changed, one plain line>
**Why:** <why, one plain line>. Closes #<n>

## Summary

```<diff or text>
<the smallest picture>
```

## Evidence

- **Before:** <a run or its output>
  **After:** <a run or its output>

## Merge Danger

**Door:** <one-way or two-way>

<optional: why>

**Blast Radius:** <one word>

<optional: what could break>

areas: <umbrella>/<area> (<sections>)
````

The sample talk's code PR:

<!-- pocock: pr/body -->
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
  **After:** the same command passes: the job fails at ten minutes with its message.

## Merge Danger

**Door:** two-way

**Blast Radius:** queue

areas: backend/generation-queue (1. What the user gets, 2. How it works)
````

## 12. Code review (stage 4, `code-review`)

The review a Claude agent gives every code PR, in addition to its breaker rounds, never in place of them (the owner's ruling, 1 Dec 2026: code PRs still get breaker rounds). Pocock's `code-review` steps and his two reports stay, in his format: pin the fixed point (the PR's base), find the spec (the ticket) and the standards files, run the Standards and Spec reviews as two parallel subagents, then show the two reports under his headings, `## Standards` and `## Spec`, with his one-line summary under them, in the session as he does. The same result is then posted on the PR, with the `Reviewer:` line the gates check counts as the Claude review above it; a breaker round never counts as it.

- A Claude agent that did not write the PR reviews it at its current head; a new head needs a new review.
- Two lists, kept apart: Standards (the repo's written rules, and his code smells as judgement calls) and Spec (what the ticket asked for: missing, extra or wrong). Never merge or rerank them.
- One line per finding: where, what, and the rule or the spec line it breaks. A clean list says `- none: <why>`; a PR with no spec says `- no spec available` under `## Spec`.
- `**Summary:**` is his one-line summary: the findings per list and the worst in each. `**Decision:**` is `approve` or `changes`, bare.

**What ours adds:** the same result also posted as a comment on the PR, with the `Reviewer:` line and its head above his reports and a bare `**Decision:**` under them, so the gates check can read it; on a code PR, in addition to the breaker rounds.

<!-- pocock: code-review/review -->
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

<!-- pocock: code-review/review -->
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

- Pocock's three asks stay: a little context, ASD-STE100 Simplified Technical English, and the words of the repo's `GLOSSARY.md` (through `GLOSSARY-MAP.md` when it has more than one).
- The point in one line first. Then where we are, then one example with real values, before and after. Last, what you need from the owner: one question, or nothing.
- Short sentences: at most 20 words, one idea each, plain words.
- Name things, never bare numbers: a PR, issue or ruling by what it is, its number only inside a link.
- Nothing new: the same message, said simply. At most 12 lines.

**What ours adds:** four fixed parts, so every re-explanation has the same shape; the 20-word and 12-line limits.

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
2. Split the discussion into points. For each, check for a duplicate by reading (section 1): the area page, the talk's issue (body and comments) and the area's rulings (`RUL-<nn>` files). A point already recorded in other words is a duplicate too.
3. Sort each point (section 1) into its route: `python3 <chotu-flow's folder>/flow.py sync --root <docs repo> --area <umbrella>/<area, or none> --kind <kind> --said '"<the words>"' [--issue-json issue.json] [--duplicate <where>]`. Pass `--duplicate` when step 2 found the point: the area page's path, the issue's URL (a comment's URL for one comment) or `RUL-<nn>`. `--kind research` is a point to look up first; the other kinds are section 1's.
4. Write what the route says. Every record links its issue and its PR with numbers.
5. Reply to whoever said it with one report line per point, in the order the points were said, each `<...>` filled in.

| Route | The sort says | Written | Report line |
|---|---|---|---|
| research | `knowledge`, kind `research` | a research note (section 10) in the area's `research/` folder, or `areas/lab/research/` when no area fits, in one docs PR; its 3-line summary on an issue | `research · <issue> · <PR>` |
| decision | `decision` | a ruling (section 2) or a facts entry, in the owner's exact words, in one docs PR | `decision · <issue> · <PR> · RUL-<nn>` |
| work | `work` | a spec issue (section 3, `to-spec`), then its tickets (section 4, `to-tickets`) once the owner approves the spec | `work · <issue> · spec <the spec issue>` |
| knowledge | `knowledge` | a comment on the talk's issue | `knowledge · <the comment's link>` |
| chit-chat | `none`, or already recorded | nothing, and no log line | `chit-chat · nothing written`, and for a duplicate `; already recorded <where>` |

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

For chit-chat, only three lines follow the duplicate check: `route: chit-chat`, `write: nothing, and no log line` and `report: chit-chat · nothing written`. A point already recorded makes the bucket `none (4, not for docs: already recorded)` and the duplicate check `found <where>`, and adds `; link to it instead of copying it` to the second and `; already recorded <where>` to the third. `<where>` is written one way for each place:

| Found in | `--duplicate` | `<where>` |
|---|---|---|
| an area page | `areas/<umbrella>/<area>/README.md` | `on the area page areas/<umbrella>/<area>/README.md` |
| an issue | its URL, or `#<n>` for an issue in the docs repo | `in [#<n>](https://github.com/<owner>/<repo>/issues/<n>)` |
| one comment on an issue | the comment's URL | `in a comment on [#<n>](https://github.com/<owner>/<repo>/issues/<n>#issuecomment-<id>)` |
| a ruling | `RUL-<nn>` | `in the ruling RUL-<nn> (decisions/rulings/RUL-<nn>-<slug>.md)` |

A pull request, a path that is not an area page, or a ruling with no file (or two files) is refused, so no point is dropped on a wrong claim.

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

Already recorded: "let's keep 3 videos at once per user on every plan", when the area page already says a user runs at most 3 jobs at the same time, whatever their plan (`[F:jobs.at_once]`, set by RUL-13). The words differ, so the sort alone finds nothing; the agent read the page first and passed `--duplicate areas/backend/generation-queue/README.md`:

<!-- golden: house-rules/sync-duplicate/expected.txt -->
```text
guard: example-org/docs, so the chotu flow applies
bucket: none (4, not for docs: already recorded)
duplicate check: found on the area page areas/backend/generation-queue/README.md
route: chit-chat
write: nothing, and no log line; link to it instead of copying it
report: chit-chat · nothing written; already recorded on the area page areas/backend/generation-queue/README.md
```
