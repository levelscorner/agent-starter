**What:** a job with no progress for ten minutes fails and tells the user.
**Why:** the owner's stuck-jobs ruling. Closes #43

## Summary

```diff
 on(tick)
   for job in running
+    if job.no_progress_for >= 10 minutes
+      fail(job, "timed out")
+      tell(job.user)
```

## Evidence

- **Before:** `pytest tests/test_timeout.py` fails: the stuck test job is still running at ten minutes.
- **After:** the same command passes: the job fails at ten minutes with its message.

## Merge danger

**Door:** two-way. **Blast radius:** queue.

areas: backend/generation-queue (1. What the user gets, 2. How it works)
