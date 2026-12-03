> **Stage:** 2 Spec · waiting on the owner · **Working now:** none · **Area:** Backend › Generation queue · **Touches:** the area page · **Next:** the owner approves

## Problem Statement

A stuck job waits with no end, and the user is never told. Made from the talk on [#41](https://github.com/example-org/docs/issues/41).

## Solution

A job with no progress for ten minutes fails, and the user sees why.

## Decisions so far

- RUL-08: "a job stuck for ten minutes should fail and tell the user" (owner, 30 Nov 2026, [#41](https://github.com/example-org/docs/issues/41))

## User Stories

1. As a user, I want a stuck job to fail with a message, so that I am not left waiting.
2. As the owner, I want one timeout for every job, so that support can explain it.

## Changes by section

### Now

- **Today:** Live: jobs retry twice. Decided, not live: none.
- **After:** Live: jobs retry twice. Decided, not live: stuck jobs fail after ten minutes.

### 1. What the user gets

- **Today:** a stuck job spins with no end
- **After:** a stuck job fails after ten minutes, with a message

### 2. How it works

- **Today:** no timeout
- **After:** the queue fails a job with no progress for ten minutes

### 9. In flight

- **Today:** none
- **After:** generated from the issues

## Implementation Decisions

- One timeout for every job, set by RUL-08.

## Testing Decisions

- A good test runs a job through the queue and checks only what the user sees: the job's state and its message.
- Tested: the queue. Tests already like it: the queue's retry tests.
- The seam the owner confirmed: a test job that never finishes fails at ten minutes.

## Tickets

## Done when

- [ ] A job stuck for ten minutes fails and shows its message on the live app.

## Gates

- The gates check prints ALLOW.

## Out of Scope

- How many times a job retries.

## Further Notes

- The ten minutes count from the job's last progress tick.

## Open questions for the owner

1. None, because RUL-08 settles the timeout.
