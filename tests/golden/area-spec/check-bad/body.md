**Stage:** 2 Spec · **Working now:** none · **Area:** Money › Plans and prices · **Size:** Medium

## Problem Statement

Prices are written in seven places.

## Solution

One price list, quoted by tag.

## Decisions so far

- "one list everywhere" (owner, 28 Nov 2026)

## User Stories

1. As the owner, I want one price list, so that no copy goes stale.
2. As an agent, I want each price tagged, so that a check finds stale copies.

## Changes by section (area: Money › Plans and prices)

| Section | Today | After this spec |
|---|---|---|
| Now | today 0 | after 0 |
| 1. What the user gets | today 1 | after 1 |
| 2. How it works | today 2 | after 2 |
| 3. Flow | today 3 |  |
| 4. Look | today 4 | after 4 |
| 5. Stored data | today 5 | after 5 |
| 6. Tests | today 6 | after 6 |
| 8. Risks and cost | today 8 | after 8 |
| 9. In flight | today 9 | after 9 |

## Implementation Decisions

- The facts file holds each price once.

## Testing Decisions

- The check fails on a stale copy. Seams to confirm with the owner: the check script.

## Done when (the epic's acceptance test)

- Changing one price updates every tagged copy, shown on the area page.

## Out of Scope

- Changing the prices themselves.

## Open questions for the owner

1. None, because the owner ruled on all of them.

## Further Notes

- Area page: areas/money/plans-and-prices/README.md
