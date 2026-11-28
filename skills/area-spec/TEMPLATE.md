# Spec body template

The body of a spec issue, in this order. `spec.py check` reads these headings. A section that does not apply says "None, because ..." in one line; it is never left out.

```markdown
> **Stage:** 2 Spec · waiting on the owner · **Working now:** none · **Area:** <Umbrella › Area> · **Size:** <Medium | Large> · **Next:** the owner approves

## Problem Statement

The problem, from the user's side, with measured numbers where they exist.

## Solution

The change, from the user's side.

## Decisions so far

- <the owner's words, quoted, with the date and the ruling id if one exists>

## User Stories

1. As a <actor>, I want <feature>, so that <benefit>

## Changes by section (area: <Umbrella › Area>)

| Section | Today | After this spec |
|---|---|---|
| Now | | |
| 1. What the user gets | | |
| 2. How it works | | |
| 3. Flow | | |
| 4. Look | | |
| 5. Stored data | | |
| 6. Tests | | |
| 7. Run it | | |
| 8. Risks and cost | | |
| 9. In flight | | |

## Implementation Decisions

The modules, interfaces, schema and API contracts decided. File and folder names appear only when the name is itself a decision.

## Testing Decisions

What a good test checks (external behaviour only), the seams (highest seam, fewest seams), and prior art in the repo. End with "Seams to confirm with the owner".

## Done when (the epic's acceptance test)

- [ ] <a check that runs on the live app, measured>

## Gates

The decision check, signed review, breaker rounds and definition-of-done categories that apply.

## Out of Scope

## Open questions for the owner

1. <one question per line>

## Further Notes

Links: the area page, rulings, the visual page, sources with the date read.
```

Optional, added later: `## Tickets` (written by `area-tickets`) and `## Lessons from this run` (one line per lesson, added as stages happen).
