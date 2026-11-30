# Question for the owner: does a timed-out job retry?

**From:** Claude Code (sample) · **Issue:** [#41](https://github.com/example-org/docs/issues/41) · **Waits on it:** the stuck-jobs spec

## Context

A job with no progress for ten minutes now fails, under the stuck-jobs ruling. Every job retries twice, under the retries ruling. Nobody has said whether a timeout uses those retries.

## The question

### Does a job that times out use its retries?

1. **No, it fails at once** (recommended): the user hears within ten minutes.
2. **Yes, it retries**: a slow job gets more tries, but the user may wait thirty minutes.

**Answer:**
