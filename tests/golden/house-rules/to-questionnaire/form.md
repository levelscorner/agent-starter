# Question for the owner: does a timed-out job retry?

**Purpose:** the stuck-jobs spec cannot say how a timeout ends until this is decided.

**From:** Claude Code (sample), **To:** the owner, **How your answers will be used:** the stuck-jobs spec quotes it · **Issue:** [#41](https://github.com/example-org/docs/issues/41) · **Waits on it:** the stuck-jobs spec

## Context

A job with no progress for ten minutes now fails, under the stuck-jobs ruling. Every job retries twice, under the retries ruling. Nobody has said whether a timeout uses those retries.

## How to answer

Today, in one line. "I don't know" is a useful answer.

## The question

### Does a job that times out use its retries?

_Why this matters: it decides whether the user hears in ten minutes or in thirty._

1. **No, it fails at once** (recommended): the user hears within ten minutes.
2. **Yes, it retries**: a slow job gets more tries, but the user may wait thirty minutes.

> **Answer:**

## Anything else?

Anything about stuck jobs we did not ask that we should know?
