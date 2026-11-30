---
type: Plan
title: Skill pipeline implementation
description: The one pull request for the skill pipeline, how it is tested, and the speed check.
status: draft
page: plan.html
---

# Skill pipeline implementation

Proposed. One pull request, because the proof is a single workflow run on the fixture skills. Splitting it would hide that run.

## This pull request

1. The six documents in this folder, plus `plan.html`.
2. The script, the index writer, the model caller, the report, and the tests.
3. `skill-pipeline.toml`, trigger files, the index, and the audit baseline.
4. Three fixture skills under `fixtures/skill-pipeline/`.
5. `.github/workflows/skill-pipeline.yml` and `.github/CODEOWNERS`.
6. `scripts/check.sh` runs the new tests. It also lists one published commit that already had a personal author address, so the existing history check can pass. History was not rewritten.

## Tests

`python3 scripts/skill_pipeline_test.py` must print OK.

- The fixture report contains `money (human review)`, `over about 5k tokens`, and a collision with `find-skills`.
- `SKILL.md` bytes do not change.
- A second run keeps the index. A one-skill change leaves the other areas byte for byte.
- An excluded name and an excluded source or plugin are ignored.
- The audit file matches a fresh keyword run, and a gutted file is reported as drift.
- Time from 20 to 80 skills stays under 10x. Measured medians are in the design doc.

`python3 scripts/skill_pipeline.py --root skills --all --no-write --check` exits 0.

`python3 scripts/skill_pipeline.py --root fixtures/skill-pipeline --library skills --all --no-write` exits 0 and prints the three findings. The same command with `--check` exits 1, because the near duplicate is a real collision.

## Speed check

See the design doc. The growing input is the number of skills. The measured time about doubled when the skill count doubled.

## After merge

Abhinav merges it, or does not. The workflow will not merge it. If branch protection does not require his review, `CODEOWNERS` only requests it. That setting is outside this pull request.
