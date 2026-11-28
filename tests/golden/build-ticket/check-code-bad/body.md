## What changed

Retries back off.

## Why

Because retries were too fast.

invalidates: none

## Definition of done

Tick each line, or write `n/a: reason`.

### D. Decide (every PR)
- [x] **D1. Decided first.** The decision note is linked.
- [x] **D3. Design.** One-sentence change: the retry timer waits twice as long each time.

### B. Build (every PR)
- [ ] **B1. Optimized.**

### A. Agents
A: n/a, no agent change
- [ ] **A1. Prompt versioned.**

### O. Operate
- [x] **O1. Alert.** The retry counter has an alert at 5 a minute.

### T. Tests
- [ ] **T1. Failing test first.** n/a: covered by the old tests
- [ ] **T3. Screenshots.** n/a: no screen changes.
- [x] **T5. Speed.** n / 2n / 4n: 1.0 / 2.1 / 4.0 ms.

### R. Release
- [x] **R2. Docs and to-dos.** The area page twin is linked.
