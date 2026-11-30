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

## 1. Log line (stage 0, `log-talk`)

Find or open the talk's issue first: a log line with no issue link is refused. Append one entry per talk to `log/<YYYY-MM-DD>.md`. No field holds a `·` or a line break.

```text
- <HH:MM> · <who spoke> · <source> · area: <umbrella>/<area> · issue: [#<n>](https://github.com/<owner>/<repo>/issues/<n>)
  - said: "<the exact words>"
  - outcome: <one of: decision needed: <what> | no decision | ruled: RUL-<nn>>
```

A new day's file starts with this header:

```text
---
type: Log
title: "Log: <YYYY-MM-DD>"
description: "What was said on <YYYY-MM-DD>: one 3-line entry per talk, with its source, area and issue link."
---
# <YYYY-MM-DD>
```

The sample talk:

<!-- golden: house-rules/log-line/expected.txt -->
```text
- 09:30 · owner · chat, planning session · area: backend/generation-queue · issue: [#41](https://github.com/example-org/docs/issues/41)
  - said: "a job stuck for ten minutes should fail and tell the user"
  - outcome: decision needed: when a stuck job fails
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
