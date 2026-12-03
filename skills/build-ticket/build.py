"""build-ticket helper: check a PR body before asking for review, and say where its definition-of-done answers land.

Standard library only, Python 3.11+. Settings come from the docs repo's docs/agents/flow.toml
(defaults: chotu-flow/config.example.toml).

  python3 build.py check pr-body.md [--code]    # the ticket link, the areas: line, every DoD line answered
  python3 build.py land pr-body.md              # which area sections the ticked answers go to
"""
import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ beside a synced skill
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chotu-flow"))
import flowconf  # noqa: E402

ISSUE_LINK = re.compile(r"\b(?:Closes|Fixes|Resolves|Part of)\s+(?:#\d+|https://github\.com/\S+/issues/\d+)"
                        r"|https://github\.com/[^/\s]+/[^/\s]+/issues/\d+", re.I)
AREAS = re.compile(r"^\s*`?(areas|invalidates):`?\s*(.*)$", re.M | re.I)
LINE = re.compile(r"^- \[( |x|X)\] \*\*([A-Z]+\d+)\.")


def dod_lines(body, heading):
    """(id, ticked, text, category_na) for each checkbox line under the DoD heading."""
    start = body.find(heading)
    if start < 0:
        return None
    rest = body[start + len(heading):]
    end = re.search(r"^## ", rest, re.M)
    section = rest[:end.start()] if end else rest
    out, cat, cat_na = [], None, False
    for ln in section.splitlines():
        h = re.match(r"^### ([A-Z]+)\.", ln)
        if h:
            cat, cat_na = h.group(1), False
            continue
        if cat and re.match(rf"^{cat}:\s*n/a\b", ln, re.I):
            cat_na = True
            continue
        m = LINE.match(ln)
        if m:
            out.append((m.group(2), m.group(1).lower() == "x", ln, cat_na))
    return out


def cmd_check(args, conf):
    body = Path(args.body).read_text(encoding="utf-8")
    problems, notes = [], []
    if not ISSUE_LINK.search(body):
        problems.append("no ticket link: write 'Closes #<n>' or the ticket's URL, so the generated lists reach this PR")
    lines_found = {m.group(1).lower() for m in AREAS.finditer(body)}
    # An areas: line is the code path even when --code was left off. The flag cannot hide it.
    code = args.code or "areas" in lines_found
    if code and "areas" not in lines_found:
        problems.append("no areas: line: a code PR carries 'areas: <umbrella>/<area> (<sections>)', or 'areas: none' after checking"
                        + ("; invalidates: is for docs PRs" if "invalidates" in lines_found else ""))
    if not code and "invalidates" not in lines_found:
        problems.append("no invalidates: line: a docs PR names the docs it changes or makes stale, or 'invalidates: none'")
    lines = dod_lines(body, conf["dod"]["heading"])
    if lines is None:
        problems.append(f"no '{conf['dod']['heading']}' section: paste the PR template's checklist")
        lines = []
    never = set(conf["dod"]["never_na"]) if code else set()
    for lid, ticked, text, cat_na in lines:
        na = bool(re.search(r"\bn/a:\s*\S", text, re.I))
        if lid in never and (na or cat_na) and not ticked:
            problems.append(f"{lid}: a code PR never marks this line n/a")
        elif not ticked and not na and not cat_na:
            problems.append(f"{lid}: blank; tick it or write 'n/a: <reason>'")
    for n in notes:
        print(f"note: {n}")
    for p in problems:
        print(f"- {p}")
    answered = sum(1 for _, t, x, c in lines if t or c or re.search(r"\bn/a:\s*\S", x, re.I))
    if lines:
        print(f"{'ok' if not problems else 'BLOCK'}: {answered} of {len(lines)} definition-of-done lines answered")
    else:
        print("BLOCK: no definition-of-done lines to check")
    return 1 if problems else 0


def cmd_land(args, conf):
    body = Path(args.body).read_text(encoding="utf-8")
    lands = conf["dod"]["lands"]
    lines = dod_lines(body, conf["dod"]["heading"]) or []
    by_section, unmapped = {}, []
    for lid, ticked, _, _ in lines:
        if not ticked:
            continue
        cat = re.match(r"[A-Z]+", lid).group(0)
        if cat in lands:
            by_section.setdefault(lands[cat], []).append(lid)
        else:
            unmapped.append(lid)
    areas = next((m for m in AREAS.finditer(body) if m.group(1).lower() == "areas"), None)
    named = set(re.findall(r"(?<![\w/-])([1-9])(?![\w/-])", areas.group(2))) if areas else set()
    for section in sorted(by_section, key=lambda s: s.split(".")[0]):
        num = section.split(".")[0]
        mark = "" if num in named else "  (not in the areas: line; add it, or say why it does not change)"
        print(f"{section}: {', '.join(by_section[section])}{mark}")
    if unmapped:
        print(f"stay in the PR (no area section): {', '.join(unmapped)}")
    if not by_section and not unmapped:
        print("nothing ticked yet")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="path to the docs repo's flow.toml")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("body"); c.add_argument("--code", action="store_true")
    la = sub.add_parser("land"); la.add_argument("body")
    args = ap.parse_args(argv)
    return {"check": cmd_check, "land": cmd_land}[args.cmd](args, flowconf.load(args.config))


if __name__ == "__main__":
    sys.exit(main())
