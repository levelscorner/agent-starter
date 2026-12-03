---
type: Rule
title: "How we write docs"
root: false
targets: ["*"]
description: "Every doc gets an agent header and an index line (OKF v0.2); every plan gets an HTML page"
globs: ["**/*.md"]
cursor:
  alwaysApply: true
---

# How we write docs

Every doc has two readers: an agent and the owner. The agent needs a short header and an index it can read in one step. The owner needs a visual page. This applies to every repo and every new or changed `.md` file in a docs folder: plans, designs, research, decisions, notes, teaching notes, memory notes.

The agent format is Google Cloud's Open Knowledge Format (OKF) v0.2: https://github.com/GoogleCloudPlatform/open-knowledge-format/blob/main/SPEC.md

## 1. Every doc starts with a header

```markdown
---
type: Plan
title: Never lose data
description: How every saved file gets a second copy within an hour, and how we prove it.
status: stable
---
# Never lose data
```

- `type`, `title` and `description` are required. `description` is one sentence: what the doc is, in plain words.
- `type` is a short noun people would use: Plan, Decision, Research, Design, Design Note, Teaching Note, Audit, Memory, Folder Guide. Use the type the folder already uses.
- `status` is `draft`, `stable` or `deprecated`. Leave it out for `stable`. Mark a replaced doc `deprecated`; do not delete it.
- The header keys must be at the top level. A `type` nested under another key does not count.
- Extra keys are allowed. Two we use:
  - `page:` the link to the owner's HTML page for this doc (section 3).
  - `verified: { by: human:<github-name>, at: 2026-11-17T12:00:00Z }` when the owner has read and approved it.

## 2. Every folder has an index.md

- `index.md` lists every doc in the folder as `* [Title](file.md) - description`, grouped by `type`, then the sub-folders. Agents read it first and open only what they need.
- Never edit `index.md` by hand. Run `python3 scripts/okf_index.py` after adding or changing a doc, and commit the index with the doc.
- `python3 scripts/okf_index.py --check` fails on a missing header or an out-of-date index. Every repo runs it in its checks and CI.
- `python3 scripts/okf_index.py --add-headers` fills missing headers from the folder, first heading and first line. Read what it wrote before you commit.
- A repo says which folders are docs in `okf.toml` (`bundles`, `skip`, `exempt`, `[types]`). `also_read_under = "metadata"` is only for folders whose header a tool rewrites (Claude Code's memory writer moves extra keys under `metadata:`); such a folder may also set `required = ["type", "description"]` so the title comes from the file name. The script is `scripts/okf_index.py` in agent-starter; copy it, do not fork it.
- `README.md` stays the human front page of a folder. `index.md` is the agent list. Both can exist.
- `AGENTS.md` points agents to the root `index.md`.

## 3. Every plan, idea and discussion gets an HTML page

- The `.md` is for agents and for the record. The owner reads the HTML page.
- A plan, design, research summary or decision also gets a visual page (a private Artifact or a kit page), linked in the doc's `page:` key and in its PR.
- A whole docs folder can be seen as one map: OKF's `visualize` command turns a folder into one HTML file with every doc and its links.

## 4. Done means

- The header is there, the index is current, `--check` passes.
- A plan, design or decision has its `page:` link.
- The PR description says which docs it added or changed.

## 5. Discussions get captured

- A decision made in a call or a chat is not a record until it is written down. Add one line to the inbox of the owner's docs hub: calls, local Claude sessions and bot completions all use the same inbox.
- Each line has a time, a source, a kind (decision, question, task, fact), a project and one sentence of text.
- Weekly: a digest accounts for every note from the week. Each one is rolled in or carried forward with a reason. The no-loss check fails if one is missing or counted twice.
- Monthly: a review compares active decisions with newer notes and flags contradictions. The owner settles them. A new decision supersedes the old one; the old one is marked `deprecated`, never deleted.
- Agents add notes and draft digests. Of the inbox notes, only the owner's approved digest changes `STATE.md` or an ADR. A repo's sync after a docs merge may still add its one timeline line per merge to `STATE.md`, through the sync PR the owner merges.
- The sync opens a PR and never pushes to the main branch. It opens that PR with a token that starts workflows (the repo's `DOCS_SYNC_TOKEN` secret, which the owner adds), never the workflow's built-in `GITHUB_TOKEN`, so the required checks run on it. Without the secret the job stops with a clear message and changes nothing (owner rule, 1 Dec 2026).

## 6. Area first

In a repo with an `areas/` map (one living page per topic):

- Sort a talk first. A talk goes to its GitHub issue (the body is the summary, the comments are the history) and is sorted into one of four buckets: a decision or a number, work to do, lasting knowledge, or not for docs. Not for docs writes nothing. The steps are in the chotu-flow skill's house rules, section 1.
- A decision or a shipped change updates that topic's area page and adds one changelog line. Edit the area page, never a new dated file.
- A topic with no area yet goes to the map's scouting area until it has one. A new umbrella needs the owner's yes.
- A code PR names the area sections it changes as `areas: <umbrella>/<area> (<sections>)`, or writes `areas: none` after checking. A docs PR keeps its `invalidates:` line.
