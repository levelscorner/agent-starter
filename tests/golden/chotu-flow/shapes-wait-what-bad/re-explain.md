**In one line:** RUL-08 and PR 44 together mean that the queue worker now wraps every job in a deadline that it moves forward on each progress tick, so a job fails only when it stops moving for ten minutes.

**Where we are:** see #41.

**What I need from you:** nothing.
