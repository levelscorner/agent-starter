> **Stage:** 2 Spec · waiting on the owner · **Working now:** none · **Area:** Money › Plans and prices · **Touches:** the area page · **Next:** the owner approves

## Problem Statement

Prices are written in seven places.

## Solution

One price list, quoted by tag.

## Decisions so far

- "keep one price page" (owner, 28 Nov 2026)

## User Stories

1. As the owner, I want one price list, so that no copy goes stale.
2. As an agent, I want to pause... and pick up later, so that a long check survives a restart.

## Changes by section

### Now

- **Today:** Live: two lists. Decided, not live: none.
- **After:** Live: one list. Decided, not live: yearly prices.

### 1. What the user gets

- **Today:** two price pages
- **After:** one price page

### 2. How it works

- **Today:** prices typed by hand
- **After:** prices quoted by tag from the facts file

### 9. In flight

- **Today:** none
- **After:** generated from the issues

## Implementation Decisions

- The facts file holds each price once.

## Testing Decisions

- The check fails on a stale copy.

## Tickets


## Done when

- [ ] Changing one price updates every tagged copy, shown on the area page.

## Gates

- Docs PR: CI green and a signed review at its head, then the owner's yes; only the owner merges it.

## Out of Scope

- Changing the prices themselves.

## Further Notes

None.

## Open questions for the owner

1. None, because the owner ruled on all of them.
