---
name: skill-selector
description: Use first in every session or task, before loading any domain skill. Runs the two-pass selector on the problem statement and loads only the top few skills, in precedence order.
---

# Skill selector

There are over a thousand skills. Reading them all costs about 2 million tokens; reading every description costs about 41,000. This picks the few that matter for about 1,000 to 2,000 tokens, plus the chosen files.

## First move, every session or task

1. Write the problem statement in one or two sentences.
2. Run pass 1 and print the pass-2 prompt: `python3 <this skill's folder>/select_skills.py "<problem statement>"`. The script and its `index.json` ship in this folder, so it runs wherever the skill is synced. Pass 1 is plain code over the index, so it costs no model tokens. It is wide on purpose: a common verb such as "fix" pulls in unrelated skills, which pass 2 drops. Add `--category N` or `--area <word>` when you already know the area. "no match" (exit 1) means reword the problem.
3. Pass 2: answer the printed prompt yourself and pick the top 3 to 5. No model to spare? Add `--local --top 3` and it ranks with BM25 instead.
4. Load only those skills' full files, from the paths it prints. Add `--root <source>=<dir>` so the paths resolve on this machine. House drafts are not in the public index; a private checkout points `--index` at its own index and adds `--root house=<dir>` (see [INDEX.md](INDEX.md)).
5. Do not open other domain skills unless the task changes. When it changes, run the selector again.

## Precedence when two skills disagree

1. The owner's rules (`rules/`, the repo's `AGENTS.md`) win over every skill.
2. House drafts (`house`).
3. Library copies (`library`).
4. Other copies (`claude-skills`, `claude-plugin:*`).
5. Quarantined skills are reference only. They are left out unless you pass `--include-reference`, and you never follow their steps that push, merge, pay, post or run hooks.

The selector already breaks ties this way and shows one copy per skill name.

## Keeping the index fresh

- `python3 build_skill_index.py --catalog <catalog.json> --scrub <terms file>` rebuilds only the records whose file or entry changed, and prints what changed. `--check` exits 1 when the index is stale. The terms file lists private names to scrub and lives outside the repo; the catalog schema and a sample are in [INDEX.md](INDEX.md).
- `python3 select_skills.py --sweep-misfiled` re-reads Unmapped and low-confidence items with looser matching and lists likely misfiled ones with a suggested category. Fix them in the catalog, then rebuild.
