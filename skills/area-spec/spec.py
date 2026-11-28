"""area-spec helper: check a spec issue body before it is published.

Standard library only, Python 3.11+.

  python3 spec.py check body.md
"""
import argparse
import re
import sys
from pathlib import Path

REQUIRED = [
    "Problem Statement", "Solution", "Decisions so far", "User Stories", "Changes by section",
    "Implementation Decisions", "Testing Decisions", "Done when", "Gates", "Out of Scope",
    "Open questions for the owner", "Further Notes",
]
ROWS = ["Now", "1. What the user gets", "2. How it works", "3. Flow", "4. Look", "5. Stored data",
        "6. Tests", "7. Run it", "8. Risks and cost", "9. In flight"]


def section(text, heading):
    m = re.search(rf"^## {re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else None


def check(text):
    problems = []
    first = text.lstrip().splitlines()[0] if text.strip() else ""
    if not re.match(r"^> \*\*Stage:\*\* [2-6] [A-Z]", first):
        problems.append("first line: the stage block, '> **Stage:** 2 Spec · ...'")
    elif "**Working now:**" not in first:
        problems.append("stage block: no '**Working now:**' field (a name since a date, or none)")
    headings = re.findall(r"^## (.+)$", text, re.M)
    for want in REQUIRED:
        if not any(h.startswith(want) for h in headings):
            problems.append(f"missing section: ## {want}")
    order = [h for h in headings if any(h.startswith(w) for w in REQUIRED)]
    expected = [h for w in REQUIRED for h in order if h.startswith(w)]
    if order != expected:
        problems.append("sections are out of the template's order")
    changes_head = next((h for h in headings if h.startswith("Changes by section")), None)
    if changes_head:
        if not re.search(r"\(area: [^)]+\)", changes_head):
            problems.append("## Changes by section names its area: '(area: Umbrella › Area)'")
        rows = {}
        for ln in section(text, changes_head).splitlines():
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if ln.startswith("|") and cells[0] in ROWS:
                if cells[0] in rows:
                    problems.append(f"changes table: row '{cells[0]}' appears twice")
                rows[cells[0]] = cells[1:]
        for row in ROWS:
            if row not in rows:
                problems.append(f"changes table: no row '{row}'")
            elif len(rows[row]) < 2 or not rows[row][0] or not rows[row][1]:
                problems.append(f"changes table: row '{row}' needs both Today and After (write 'no change' or 'None, because ...')")
    stories = section(text, "User Stories")
    if stories is not None and not re.search(r"^\d+\. As an? ", stories, re.M):
        problems.append("## User Stories: numbered 'As a <actor>, I want ..., so that ...' lines")
    done = next((h for h in headings if h.startswith("Done when")), None)
    if done and not re.search(r"^- \[ \] \S", section(text, done), re.M):
        problems.append("## Done when: at least one '- [ ]' check")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("body")
    args = ap.parse_args(argv)
    problems = check(Path(args.body).read_text(encoding="utf-8"))
    for p in problems:
        print(f"- {p}")
    print("ok" if not problems else f"{len(problems)} problem{'s' if len(problems) > 1 else ''}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
