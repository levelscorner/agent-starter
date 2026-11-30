---
type: Plan
title: Skill pipeline requirements
description: What a person gets when a skill changes, and what the pipeline leaves out.
status: draft
page: plan.html
---

# Skill pipeline requirements

Proposed. Approval waits for Abhinav to merge the pull request.

## What a person gets

When a pull request adds or changes `skills/<name>/SKILL.md` or `skills/<name>/triggers.yaml`, GitHub Actions:

1. Proposes a one-line when-to-use description, about 60 characters or fewer, with the trigger words first. The original `SKILL.md` is not edited and the body is not deleted.
2. Flags a body over about 5,000 tokens and says it should be split.
3. Runs that skill's trigger tests: 3 to 5 positive prompts and 2 to 3 negative prompts, stored in `triggers.yaml`. It also runs the other skills' trigger tests, so a near duplicate shows up as a collision.
4. Updates the area index (`skills/INDEX.md` and `skills/index.json`). Only the area that changed is rewritten.
5. Flags a money, payment, security, or safety skill for a person to review, and adds the label `needs-human-review` on the pull request.

The same program runs on any skills folder. An hourly job on another machine can point `--root` at that folder.

A weekly job re-runs every trigger test and reports drift. It does not commit and it does not merge.

Results are committed back to the pull request branch when the index changed, and posted as a pull request comment. The workflow never merges. Abhinav approves every merge, including a green one.

If `XAI_API_KEY` or `ANTHROPIC_API_KEY` is missing, trigger tests use a keyword check and the report says so. No key is stored in the repo.

Skills named in `skill-pipeline.toml`, or whose source or plugin matches the exclude list, are ignored. Both lists ship empty, with a commented example.

## Out of scope

- Editing the body of an existing skill.
- Merging a pull request, or turning on auto-merge.
- Prices, budgets, or any charge. Flagging a money skill is a review mark, not a payment.
- Choosing a model in the product. The workflow only reads a repository secret when one is set.
- Installing the fixture skills. They live under `fixtures/skill-pipeline/`, not `skills/`.
