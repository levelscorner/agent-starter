## What changed

Retries back off.

## Why

Closes #36

areas: backend/generation-queue (3. Flow, 6. Tests, 7. Run it)

## Definition of done

Tick each line, or write `n/a: reason`.

### D. Decide (every PR)
- [x] **D1. Decided first.** The decision note is linked.
- [x] **D3. Design.** One-sentence change: the retry timer waits twice as long each time.

### B. Build (every PR)
- [x] **B1. Optimized.** No extra hop.

### A. Agents
A: n/a, no agent change
- [ ] **A1. Prompt versioned.**

### O. Operate
- [x] **O1. Alert.** The retry counter has an alert at 5 a minute.

### T. Tests
- [x] **T1. Failing test first.** `TestRetryBackoff` went red, then green.
- [ ] **T3. Screenshots.** n/a: no screen changes.
- [x] **T5. Speed.** n / 2n / 4n: 1.0 / 2.1 / 4.0 ms.

### R. Release
- [x] **R2. Docs and to-dos.** The area page twin is linked.
