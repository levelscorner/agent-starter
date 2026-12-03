---
name: log-talk
description: Stage 0 of chotu-flow. Use when a discussion, an owner message or an idea about the product might be kept: sorts the talk into one of four buckets first, links instead of copying when the point is already recorded, then puts the talk on its GitHub issue and writes one log line linking that issue.
---

# log-talk

A talk is sorted before anything is written (the owner's ruling, 30 Nov 2026): a decision or a number, work to do, lasting knowledge, or not for docs. A point that is already recorded is linked, never copied. A kept talk lives in a GitHub issue, its body the summary and its comments the history, and the day's log keeps one line per talk: the source, the area that is its home, the bucket and the link to that issue. Decisions wait for `record-decision`. Stage map, comment format and settings: `chotu-flow`; the same text by hand: section 1 of `chotu-flow`'s [house-rules.md](../chotu-flow/house-rules.md).

**Wraps:** nothing in Matt Pocock's set. His `grill-with-docs` may run during the talk; this skill runs after it. **What ours adds:** `grill-with-docs` still writes the glossary and ADRs as it goes; after it, the talk is sorted into a bucket and writes that bucket's record and one log line, and every decision also goes through `record-decision`, so it gets a ruling and a `replaces:` link.

**Who:** any agent or bot that heard the talk. Logging claims nothing.

## The four buckets

| Bucket | The talk holds | Written | `--kind` |
|---|---|---|---|
| 1 `decision` | a decision or a number | a ruling (`record-decision`) and/or a facts entry | `ruling`, `number` |
| 2 `work` | work to do | an issue: a spec (`area-spec`, `to-spec`) or tickets (`area-tickets`, `to-tickets`) | `work` |
| 3 `knowledge` | a technical why, a lesson, a trade-off, or a point to look up first | a comment on the talk's issue, or a line on the area page; for research, a research note and its summary (`chotu-flow`'s sync karo) | `why`, `lesson`, `trade-off`, `research` |
| 4 `none` | status, chit-chat, a one-off question, or a point already recorded | nothing and no log line; at most a link to where it already lives | `status`, `chit-chat`, `question` |

Not sure which? Ask yourself one line: "will someone need this in 6 months?" Yes is bucket 3, no is bucket 4. Never ask the owner.

**Guard first.** This skill is a stage of `chotu-flow`, so its guard applies: before writing anything, run `python3 <chotu-flow's folder>/flow.py guard` in the repo where the talk happens. Outside a repo under `guard.org` it prints `not a example-org repo: using the plain Pocock flow; nothing is written to example-docs`; then write nothing to the docs repo. On "sync karo", `chotu-flow` runs this sort for every point and routes it (`flow.py sync`, house rules section 14).

## Steps

1. **Find the area and the issue, writing nothing.** `python3 <this skill's folder>/talk.py area --root <docs repo> "<the talk's key words>"` matches the words against each area page's `area:`, title and `aliases:`. One match is the home. A tie: pick by the talk's main subject and name the others in the talk's comment on its issue. No match: the `paths.no_home` area; the weekly sweep places it later. Then search the open issues of the repos in `repos` for the topic; one that covers it is the talk's issue: `gh issue view <n> --json number,url,body,comments > issue.json`.
2. **Sort.** `python3 talk.py sort --root <docs repo> --area <area id> --kind <kind> --said '"<the words>"' [--issue-json issue.json]`, with `--kind unsure --six-months yes|no` when you are not sure. It checks the area page and the issue (body and comments) for the same words, in any script, so a sentence does not shrink to its digits. Then it prints the bucket, the duplicate check and what to write. A point that is already there is bucket 4: give its link instead of copying it. A point said there in other words is a duplicate too.
3. **Write what the bucket says.** Bucket 4 stops here. Otherwise, put the talk on its issue: one issue covers it, the talk is a comment there; none, open one in the docs repo, its body the summary so far. The comment starts with `chotu-flow`'s comment line, quotes the owner's exact words inside quotes (your own summary stays outside them) and says the outcome. Then write the bucket's record.
4. **Write the log line.** One line per talk:

   ```
   python3 talk.py line --time HH:MM --who <who spoke> --source "<chat, call, issue or PR link>" \
     --area <area id> --bucket <decision | work | knowledge> --issue <the issue's URL, or #<n> for an issue in repos.docs>
   ```

   Append its output to `<paths.log>/<YYYY-MM-DD>.md`. `talk.py line` refuses a line with no issue link, and a bucket other than the three that are kept. A new day's file starts with `python3 talk.py header --date <YYYY-MM-DD>`: the docs repo's agent header (with `area:` when `paths.log_area` is set), then `# <YYYY-MM-DD>`.
5. **Check the file.** `python3 talk.py check <the day's file>` prints `ok`. Then run `commands.check`, which also writes the log folder's index.
6. **Act on the bucket.** A decision the owner has not ruled yet waits on its issue with `decision-needed`, asked in the `to-questionnaire` form (house rules section 8), then `record-decision`. Work on a topic that already has an open spec is a comment on that spec.

Done when the talk is sorted; for buckets 1 to 3, the talk is on its issue, the line links that issue, `talk.py check` prints ok, and the log change is in the day's docs PR; for bucket 4, nothing was written.

## With the shared docs rule's inbox

The shared docs rule (`how-we-write-docs`) puts each discussion in one inbox line. In a docs repo with area pages, this day log is that inbox: point `paths.log` at it. Each line carries the rule's fields: the time and the source, the kind as the bucket (`decision` is a decision, `work` a task, `knowledge` a fact), and the area as the topic; the text is on the linked issue. The weekly digest reads it.

## When the log does not exist yet

Until the docs repo has its log folder, the talk is a comment on its spec issue: first line `<agent> (<session>) · stage 0 (talk) · <topic>`, then the same log line.

## Rules

- Sort before writing anything, and write only what the bucket says.
- One line per talk, however long the talk was, and every line links its issue with the number. The talk itself goes on the issue, never in the log.
- The source is where a reader can find the talk again: a link, or the place and the date.
- Secrets and personal data stay out of the log.
