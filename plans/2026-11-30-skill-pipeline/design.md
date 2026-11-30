---
type: Design
title: Skill pipeline design
description: The parts of the skill pipeline, the files they touch, and the choices that should last.
status: draft
page: plan.html
---

# Skill pipeline design

Proposed. Seen in this repo on 2026-11-30: skills are folders with `SKILL.md`, and `scripts/check.sh` is the gate before a commit.

## High level

```text
pull request or local run
  skill_pipeline.py
    read skill-pipeline.toml
    read each skill (SKILL.md is never written)
    propose a when-to-use line
    run trigger tests, and the other skills' tests
    splice the touched area in INDEX.md and index.json
    print a report
  GitHub Actions
    comment, commit the index if it changed, label a review skill
    never merge
```

The local script and the workflow call the same program. The workflow adds the comment, the commit, and the label.

## Files

| File | Role |
|---|---|
| `scripts/skill_pipeline.py` | The command. Reads a skills folder, writes the report and the index |
| `scripts/skill_index.py` | Rewrites one area and leaves the other areas byte for byte |
| `scripts/skill_pipeline_model.py` | The language-model call. Falls back when no key is set |
| `scripts/skill_pipeline_report.py` | The text report |
| `scripts/skill_pipeline_test.py` | Tests, including the three fixture skills |
| `skill-pipeline.toml` | Exclude lists and the 20 area routers |
| `skills/<name>/triggers.yaml` | 3 to 5 positive prompts and 2 to 3 negative prompts |
| `skills/<name>/when-to-use.txt` | The proposed line. Not a replacement for `SKILL.md` |
| `skills/INDEX.md`, `skills/index.json` | Area, then skills |
| `skills/.pipeline/trigger-audit.json` | The last trigger results the weekly job compares |
| `fixtures/skill-pipeline/` | Three skills used to prove the report |

## Choices that should last

1. **Do not write `SKILL.md`.** The proposal is a sidecar and an index line. Proposed.
2. **Keyword check when no key is set.** The report's first lines say `offline keyword check` and `No API key is set.` A failed model call uses the same keyword check and says the model check failed. Proposed.
3. **A hit needs two distinctive words.** Words shared by many skill names are not enough, so two skills about the same product do not collide on the product name alone. A near copy that shares the rare words still collides. Proposed.
4. **Review flags read the name and the description.** A long copied skill that mentions those words once in an example is not marked. Proposed, because the copied skills do that.
5. **Trigger failures and collisions fail `--check`.** A split flag or a review flag is reported and does not fail the run. Proposed.
6. **Token size is `file bytes / 4`.** Shortcut: about 4 characters per token, upgrade when a tokenizer is already in the repo. The flag fires above about 5,000. Proposed.
7. **The index splices one area.** Empty areas stay byte for byte. Proposed.
8. **Caps at the door.** 500 skill folders, 80,000 characters read from a skill, 400 characters per prompt, no YAML aliases. Proposed.

## Speed

The input that grows is the number of skills. Each prompt looks up skills through a word index, so a prompt does not scan every skill.

Measured on 2026-11-30, median of 3 runs, keyword check, temporary skills: n=20 in 0.0027s, n=40 in 0.0052s, n=80 in 0.0103s. Doubling the skills about doubled the time (about 1.9x, then 2.0x). A second run of the same test was 0.0028s, 0.0052s, 0.0103s.

## What is not decided here

Branch protection that requires Abhinav's review is a GitHub setting, not a file. `CODEOWNERS` requests the review. The workflow has no merge step. Whether the setting is on is not known from this repo.
