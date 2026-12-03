---
type: Research
title: "How a Python worker fails a job with no progress"
description: "asyncio.timeout(), moved forward on each progress tick, fails only a job that stopped moving."
date: 2026-11-30
---
# How a Python worker fails a job with no progress

**Question:** how does the queue's Python worker fail a job that shows no progress for ten minutes?
**Answer:** wrap the job in `asyncio.timeout()` and move its deadline forward on each progress tick.

## Findings

1. `asyncio.wait_for` cancels the job and raises `TimeoutError` when its timeout passes; the timeout counts the whole run. (research: [Python docs, Coroutines and Tasks](https://docs.python.org/3/library/asyncio-task.html), updated 2026-11-30, read 2026-11-30)
2. `asyncio.timeout()`, added in Python 3.11, does the same for a block of code, and its `reschedule()` moves the deadline. (research: [Python docs, Coroutines and Tasks](https://docs.python.org/3/library/asyncio-task.html), updated 2026-11-30, read 2026-11-30)

## Options

| Option | For | Against |
|---|---|---|
| `asyncio.wait_for` | one call | a slow job that is still moving fails too |
| `asyncio.timeout()`, rescheduled on each tick | fails only a job that stopped moving | every job must report progress |
| a sweep every minute | works for any worker | one more scheduled task to run |

## Pick

`asyncio.timeout()`, rescheduled on each progress tick: it fails only a job that stopped moving, which is what the ruling asks.

## Not checked

- Celery's time limits: the app does not use Celery.
