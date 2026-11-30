---
type: Plan
title: Skill pipeline files
description: The files the skill pipeline reads and writes. There is no database and no migration.
status: draft
page: plan.html
---

# Skill pipeline files

Proposed. Nothing is stored in a database. There is no migration.

## Config

`skill-pipeline.toml`

- `exclude_names`: folder names to ignore. Ships as `[]`.
- `exclude_sources`: strings matched against a skill's `source` or `plugin` front matter, or the Source cell in `CREDITS.md`. Ships as `[]`.
- `areas`: 20 routers. Each has `id`, `title`, `priority`, and `words`.

The commented examples in that file are `# exclude_names = ["example-skill"]` and `# exclude_sources = ["example-plugin"]`.

## Trigger file

`skills/<name>/triggers.yaml`, and the same shape under any `--root`.

```yaml
positive:
  - prompt
negative:
  - prompt
```

Three to five positive prompts. Two to three negative prompts. Each prompt is at most 400 characters. Aliases and other YAML shapes are rejected.

## Proposal

`skills/<name>/when-to-use.txt` is one line plus a newline. It is the proposal. `SKILL.md` stays as it was.

## Index

`INDEX.md` is a heading per area, then `- name: when to use`, plus `(split)` or `(money, human review)` when those flags are set. An empty area is `- (none)`.

`index.json` is version 1, then `areas`, then each area's title and skill rows: `name`, `path`, `when_to_use`, `tokens`, `split`, `review`.

## Audit

`skills/.pipeline/trigger-audit.json` holds `mode` (`keyword` or `model`) and, per skill, the prompts that failed. The weekly job compares a fresh run with this file. It does not rewrite it.
