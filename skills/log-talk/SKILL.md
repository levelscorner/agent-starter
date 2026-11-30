---
name: log-talk
description: Stage 0 of chotu-flow. Use when a discussion, an owner message or an idea about the product should be kept: finds or opens the talk's GitHub issue, writes a 3-line log entry with its source and that issue's link, and finds the topic's area page.
---

# log-talk

A talk lives in a GitHub issue: its body is the summary, its comments are the history. The day's log keeps three short lines per talk, with the source, the area that is its home and the link to that issue. Decisions wait for `record-decision`. Stage map, comment format and settings: `chotu-flow`; the same text by hand: `chotu-flow`'s [house-rules.md](../chotu-flow/house-rules.md).

**Wraps:** nothing in Matt Pocock's set. His `grill-with-docs` may run during the talk; this skill runs after it. **Where ours differs:** `grill-with-docs` writes the glossary and ADRs as it goes; here a talk only writes its issue and the log, and every decision goes through `record-decision` so it gets a ruling and a `replaces:` link.

**Who:** any agent or bot that heard the talk. Logging claims nothing.

## Steps

1. **Find or open the issue.** Search the open issues of the repos in `repos` for the topic. One covers it: the talk is a comment there. None: open one in the docs repo, its body the summary so far. Every log line links that issue; `talk.py line` refuses a line with no issue link.
2. **Find the area.** `python3 <this skill's folder>/talk.py area --root <docs repo> "<the talk's key words>"`. It matches the words against each area page's `area:`, title and `aliases:`. One match is the home. A tie: pick by the talk's main subject and name the others in the outcome. No match: the `paths.no_home` area; the weekly sweep places it later.
3. **Write the entry.** Quote the owner's exact words inside quotes; your own summary stays outside them.

   ```
   python3 talk.py line --time HH:MM --who <who spoke> --source "<chat, call, issue or PR link>" \
     --area <area id> --said '"<the words>"' --outcome "<decision needed: what | no decision | ruled: <ruling id>>" \
     --issue <the issue's URL, or #<n> for an issue in repos.docs>
   ```

   Append its output to `<paths.log>/<YYYY-MM-DD>.md`. A new day's file starts with `python3 talk.py header --date <YYYY-MM-DD>`: the docs repo's agent header, then `# <YYYY-MM-DD>`.
4. **Check the file.** `python3 talk.py check <the day's file>` prints `ok`. Then run `commands.check`, which also writes the log folder's index.
5. **Act on the outcome.** `decision needed` waits for the owner, then `record-decision`. Work on a topic that already has an open spec is a comment on that spec. `no decision` ends here.

Done when the talk is on its issue, the entry links that issue, `talk.py check` prints ok, and the log change is in the day's docs PR.

## With the shared docs rule's inbox

The shared docs rule (`how-we-write-docs`) puts each discussion in one inbox line. In a docs repo with area pages, this day log is that inbox: point `paths.log` at it. Each entry carries the rule's fields: the time and source on line 1, the kind in the outcome (decision needed is a question, ruled is a decision, no decision is a fact), and the area as the topic. The weekly digest reads it.

## When the log does not exist yet

Until the docs repo has its log folder, the talk is a comment on its spec issue: first line `<agent> (<session>) · stage 0 (talk) · <topic>`, then the same three lines.

## Rules

- One entry per talk, however long the talk was, and every entry links its issue with the number.
- The source is where a reader can find the talk again: a link, or the place and the date.
- Secrets and personal data stay out of the log.
