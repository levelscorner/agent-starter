---
type: Plan
title: Skill pipeline flow
description: What a person sees when the skill pipeline succeeds, fails, or does not apply.
status: draft
page: plan.html
---

# Skill pipeline flow

Proposed. The person in this flow is the one who opens the pull request. The operator who approves a merge is Abhinav. The pipeline does not charge anyone. A money flag is a review mark, not a payment.

```text
person pushes a skill change
  workflow starts
    key set?  -- no --> keyword check, and the report says so
              -- yes -> language model check
                        call fails or times out after 20s
                          --> keyword check, and the report says the model check failed
    tests
      positive missed, negative hit, or collision --> comment, exit 1, no merge
      review flag or split flag --> comment, label when it is a real skill, exit 0
    index
      area bytes changed --> commit that area back to the branch
      nothing changed --> no commit
    comment on the pull request
  stop
Abhinav reads the pull request and merges it, or does not
```

## What the person sees

| Case | Who decides | Evidence | What happens next |
|---|---|---|---|
| Success | The script, then Abhinav | Report says triggers passed. Index diff is one area | Comment, maybe a commit. No merge |
| Trigger failure | The script | Report names the prompt | Job fails. Comment stays. No merge |
| Collision | The script | Report names both skills and the prompt | Job fails. No merge |
| Review flag | The script flags, a person reviews | `human review` in the report, label on the pull request | Job can stay green. No merge |
| Split flag | The script | `over about 5k tokens` | Reported. The body is not deleted. No merge |
| No API key | The script | First lines name the keyword check | Tests still run. No merge |
| Model timeout | The script, after 20s | Report says the model check failed | Keyword check finishes the run. A late reply is ignored |
| Excluded skill | The script, from the config | Report says `ignored` | That skill is not indexed and not tested |
| Weekly drift | The script | Audit job lists the skill whose results changed | Job fails. Nothing is committed |
| Second run, same input | The script | Index bytes match | No commit. The token push does not start another run |

## Cases that do not apply

- **Cancellation.** Closing the pull request stops nothing in flight beyond GitHub cancelling the job. The script has no cancel button. A cancelled job writes no commit.
- **Retry.** There is no automatic retry. The person re-runs the workflow.
- **Duplicate request.** Two runs of the same tree write the same index. The second run does not open a second pull request.
- **Partial completion.** If the model call fails on one prompt, later prompts use the keyword check. The report says so. The index is written only after the run finishes.
- **Recovery.** The next run reads the index that is on the branch and rewrites only the areas it touches.
- **Customer charge.** There is no charge and no credit. The pipeline does not call a payment service.

A fork pull request is not given a push credential. The comment still runs. Pushing the index back from a fork is unresolved: this token cannot write to someone else's fork.
