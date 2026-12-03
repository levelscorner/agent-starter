---
name: issue-handoff
description: Use when you stop before a job is done and another agent or session will continue it: writes the handoff as a comment on the job's issue, updates its top block, and releases the claim.
---

# issue-handoff

A handoff lives on the issue, where every agent, every bot and the owner can read it: what is done, the next step, what it waits on, and links. Stage map and claim rules: `chotu-flow`.

**Wraps:** Matt Pocock's `handoff`. His steps stay: the document is saved in the system's temp folder (`$TMPDIR`, else `/tmp`), it always has his suggested skills part (`**Suggested skills:**`, `none` when no skill applies), it links what other records hold instead of copying it, it leaves out secrets and personal data, and it fits what the next session will do. **What ours adds:**

- The same text is also posted as a comment on the job's issue, so a bot on another machine can read it.
- It rewrites the issue's top block and releases the claim; the next agent claims again.
- Fixed parts (Done, Next, Waits on, Read) and a length limit (`handoff.max_lines`) that keeps the content in what it links.
- A cross-session message only pings with the comment's link.

**Who:** whoever holds the claim.

## Steps

1. **Write** it to the temp folder, as his skill does. `python3 <this skill's folder>/handoff.py write --agent "<agent> (<session>)" --stage <n> --done "<what is finished>" --next "<the next agent's first step>" --read <link or path> [--read ...] [--skill <name> ...] [--waits "<who or what>"] > "${TMPDIR:-/tmp}/handoff-<issue>.md"`
2. **Check.** `python3 handoff.py check "${TMPDIR:-/tmp}/handoff-<issue>.md"` prints ok: the first line, a next step, links only, his suggested skills part, short, no secrets (a token, a key or a password, including a quoted key, `GITHUB_TOKEN`, `github_pat_`, a Bearer line or a `Cookie:` line), no email addresses.
3. **Post** the same file on the issue. In the same step, `flow.py release ... --status "<status>"`, and write that top line, with its `Next:` matching the comment.
4. **Ping** whoever waits, if anyone: "see <comment link>", and nothing more. When that is the owner, the ping goes to `owner.channel`.

Done when the comment is on the issue, the top line says `Working now: none` and the next step, and the next agent can continue from the issue alone.
