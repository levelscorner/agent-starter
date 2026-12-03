---
type: Note
title: "Timeouts"
---
# Timeouts

**Question:** how do we fail a stuck job?

## Findings

1. `asyncio.wait_for` cancels the job. (research: the Python docs)
2. Workers usually poll. (guess)

## Options

| Option | For | Against |
|---|---|---|
| `asyncio.wait_for` | one call | counts the whole run |

## Pick

`asyncio.wait_for`.
