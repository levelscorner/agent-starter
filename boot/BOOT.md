# BOOT: read first, every session (any model)
Updated: 2026-11-30 · Owner: Abhinav Rana · Source of truth: this file (a synced copy lives in the shared agent folder; see README)
If anything else disagrees, this file wins. Apply it; don't paste it back or re-discuss it.

## Skills: current state
- Catalog: 228 skills (137 shared, 73 managed, 18 plugin). ElevenLabs plugin removed 30 Nov.
- Index first: search the catalog (e.g. Skill query / skills/INDEX.md) and load only the 1–3 bodies you need. Never load all bodies.
- Descriptions: the first 60 chars carry the trigger ("when to use"), boilerplate after. New and changed skills must follow this.
- Excluded from compaction/indexing: see skills/pipeline.config (exclude list).
- Status: 60-char rewrite of the existing 137 is NOT done yet; pending the A/B/C/D test.

## Context and compaction
- Start lean: read only this file + the task's issue. Budget ~3,200 tokens at session start.
- Record decisions when they're made, not at the end: as a GitHub issue comment or RUL-n in chotu-docs, with a link.
- Before compacting or ending: write a handoff of 50 lines or fewer with links only (issues, PRs, RUL-n), no pasted content.
- After compacting: re-read this file + the handoff links. Never trust a summary over a linked ruling.
- Long work: start a fresh session per task rather than one endless thread.

## Talking to other agents
- Bot-to-bot messages only for an action or a decision. No acks, no FYIs.
- Keep replies short. Link, don't paste.

## Hard rules (always)
- Nothing merges without Abhinav's approval. No auto-merge, even green.
- MONEY ON HOLD: no pricing, credit, payment or cost-guard changes.
- Public repos commit as Abhinav Rana <10918569+levelscorner@users.noreply.github.com>.
- Never name providers or costs in creator-facing copy.
- Team comms: chotu-docs GitHub issues. Email is only for outside people.
