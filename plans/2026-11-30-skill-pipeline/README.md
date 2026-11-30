---
type: Folder Guide
title: Skill pipeline
description: Triage, checklist, and status for the skill pipeline.
status: draft
page: plan.html
---

# Skill pipeline

Status: proposed. The assignment asked for the draft pull request in the same turn, so these documents and the code are reviewed together. Nothing here is approved until Abhinav merges. A green check does not approve it.

| Document | Before | What changed |
|---|---|---|
| [Product requirements](requirements.md) | none | What a person gets, and what is out of scope |
| [Technical design](design.md) | none | Parts, files, and the choices that should outlive the feature |
| [App flow](flow.md) | none | What a person sees on success, failure, and the cases that do not apply |
| [Design brief](design-brief.md) | none | The one HTML page, because the pipeline has no product screen |
| [Backend schema](schema.md) | none | The files the pipeline stores. There is no database |
| [Implementation plan](implementation.md) | none | This pull request, the tests, and the speed check |

## Checklist

- [x] Write the six documents in this folder. Done when each file has a header and this list links it.
- [x] Add `scripts/skill_pipeline.py` so the same checks run on any skills folder. Done when `python3 scripts/skill_pipeline_test.py` prints OK.
- [x] Add `skill-pipeline.toml` with empty exclude lists and a commented example. Done when the file has both lists.
- [x] Add three fixture skills and show the report. Done when the fixture run flags money, a long body, and a near duplicate.
- [x] Add `triggers.yaml` for the skills already in `skills/`. Done when `bash` check of those skills exits 0. The skill bodies stay as they were.
- [x] Write `skills/INDEX.md` and `skills/index.json`, and the same pair under the fixtures. Done when a second run does not change an untouched area.
- [x] Add the GitHub Actions workflow and the weekly audit. Done when the workflow has no merge step.
- [x] Teach `scripts/check.sh` to run the pipeline tests. Done when `SKIP_SYNC=1 bash scripts/check.sh` prints PASS.

There is no separate GitHub issue. The assignment is this pull request, and this checklist is the list.
