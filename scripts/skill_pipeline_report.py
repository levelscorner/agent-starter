"""Text report for the skill pipeline."""
from __future__ import annotations

from pathlib import Path


def render_report(root: Path, library: Path, judge, notes: list[str],
                  outcomes: list, existing_failed: list[str],
                  existing_ran: int, touched_areas: set[str], wrote: bool,
                  drift: list[str], existing_collisions: list[str] | None = None) -> str:
    lines = [
        "Skill pipeline",
        judge.mode_line(),
        f"Root: {root}",
        f"Library: {library}",
        f"Changed: {', '.join(o.name for o in outcomes) or '(none)'}",
        "",
    ]
    lines.extend(notes)
    if notes:
        lines.append("")
    for outcome in outcomes:
        lines.extend(render_outcome(outcome))
        lines.append("")
    lines.append(f"Existing trigger tests: {existing_ran} ran, {len(existing_failed)} failed")
    for line in existing_failed:
        lines.append(f"  {line}")
    collisions = existing_collisions or []
    if collisions:
        lines.append(f"Existing skills also matched a changed skill: {len(collisions)}")
        for line in collisions:
            lines.append(f"  {line}")
    if wrote:
        shown = ", ".join(sorted(touched_areas)) or "(none)"
        lines.append(f"Index: updated {shown}")
    else:
        lines.append("Index: not written")
    if drift:
        lines.append("Drift:")
        lines.extend(f"  {line}" for line in drift)
    else:
        lines.append("Drift: none")
    return "\n".join(lines).rstrip() + "\n"


def render_outcome(outcome: Outcome) -> list[str]:
    review = ", ".join(outcome.review) + " (human review)" if outcome.review else "none"
    split = "yes, body is over about 5k tokens" if outcome.split else "no"
    lines = [
        outcome.name,
        f"  area: {outcome.area_title}",
        f"  when to use: {outcome.when_to_use}",
        f"  proposer: {outcome.proposer}",
        f"  tokens: {outcome.tokens}",
        f"  split: {split}",
        f"  review: {review}",
        f"  keywords: {', '.join(outcome.keywords) or '(none)'}",
        f"  triggers: {trigger_line(outcome)}",
        "  collisions: " + (collision_line(outcome) if outcome.collisions else "none"),
    ]
    if outcome.note:
        lines.append(f"  note: {outcome.note}")
    return lines


def trigger_line(outcome: Outcome) -> str:
    if outcome.note and not (outcome.positive_failed or outcome.negative_failed):
        return outcome.note
    failed = len(outcome.positive_failed) + len(outcome.negative_failed)
    if failed == 0:
        return "passed (keyword check or language model)"
    bits = []
    if outcome.positive_failed:
        bits.append("positive failed: " + " | ".join(outcome.positive_failed))
    if outcome.negative_failed:
        bits.append("negative failed: " + " | ".join(outcome.negative_failed))
    return "; ".join(bits)


def collision_line(outcome: Outcome) -> str:
    shown = []
    for other, prompt in outcome.collisions[:5]:
        shown.append(f"{other} on \"{prompt}\"")
    extra = len(outcome.collisions) - len(shown)
    if extra > 0:
        shown.append(f"{extra} more")
    return "; ".join(shown)

