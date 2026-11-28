"""ship-fold helper: is a spec ready to fold, and what goes into the area page.

Standard library only, Python 3.11+. Settings come from the docs repo's docs/agents/flow.toml
(defaults: chotu-flow/config.example.toml).

  python3 ship.py ready spec.json tickets.json   # gh issue view <spec> --json number,title,body,state
                                                  # gh api repos/<o>/<r>/issues/<spec>/sub_issues > tickets.json
  python3 ship.py fold spec.json                  # the area page edits, one per changed section
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ beside a synced skill
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chotu-flow"))
import flowconf  # noqa: E402


def body_of(path):
    text = Path(path).read_text(encoding="utf-8")
    return json.loads(text)["body"] if path.endswith(".json") else text


def section(body, heading):
    m = re.search(rf"^## {re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", body, re.M | re.S)
    return m.group(1) if m else None


def cmd_ready(args, conf):
    body = body_of(args.spec)
    problems = []
    done = section(body, "Done when")
    checks = re.findall(r"^- \[( |x|X)\] (.+)$", done or "", re.M)
    if not checks:
        problems.append("the spec has no '## Done when' checks")
    for mark, text in checks:
        short = text[:70]
        if mark == " ":
            problems.append(f"not passed on the live app yet: {short}")
        elif not any(e.lower() in text.lower() for e in conf["ship"]["evidence"]):
            problems.append(f"ticked with no proof (a link, or 'measured' / 'seen'): {short}")
    tickets = json.loads(Path(args.tickets).read_text(encoding="utf-8")) if args.tickets else []
    still_open = [t for t in tickets if str(t.get("state", "")).lower() != "closed"]
    for t in still_open:
        problems.append(f"ticket #{t.get('number')} is still open: {t.get('title', '')[:60]}")
    for p in problems:
        print(f"- {p}")
    if problems:
        print(f"BLOCK: {len(problems)} problem{'s' if len(problems) > 1 else ''}; ship means deployed and every check passing")
        return 1
    print(f"READY: {len(checks)} Done-when checks passed with proof, {len(tickets)} tickets closed; fold it")
    return 0


def cmd_fold(args, conf):
    body = body_of(args.spec)
    head = next((h for h in re.findall(r"^## (Changes by section.*)$", body, re.M)), None)
    if not head:
        print("error: the spec has no '## Changes by section' table")
        return 1
    area = re.search(r"\(area: ([^)]+)\)", head)
    print(f"area: {area.group(1) if area else 'not named'}")
    edits = 0
    for ln in section(body, head).splitlines():
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if not ln.startswith("|") or len(cells) < 3 or cells[0] in {"Section", ""} or set(cells[0]) <= {"-"}:
            continue
        after = cells[2]
        if after.lower() in {"no change", "none", "-"} or after.lower().startswith("none, because"):
            continue
        edits += 1
        if cells[0] == "Now":
            print(f"- [ ] Now: move the spec's 'Decided, not live' line to 'Live': {after}")
        else:
            print(f"- [ ] {cells[0]}: write as plain current text: {after}")
    print("- [ ] Changelog: one line with the date and a link to the spec")
    print("- [ ] Close the spec and its tickets, each with a link to the area page commit")
    print(f"edits: {edits} sections")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="path to the docs repo's flow.toml")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("ready"); r.add_argument("spec"); r.add_argument("tickets", nargs="?")
    f = sub.add_parser("fold"); f.add_argument("spec")
    args = ap.parse_args(argv)
    return {"ready": cmd_ready, "fold": cmd_fold}[args.cmd](args, flowconf.load(args.config))


if __name__ == "__main__":
    sys.exit(main())
