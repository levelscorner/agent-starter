"""log-talk helper: find a talk's area, write its 3-line log entry, check a day's log.

Every entry links the GitHub issue where its talk lives; an entry with no issue link is refused.

Standard library only, Python 3.11+. Settings come from the docs repo's docs/agents/flow.toml
(defaults: chotu-flow/config.example.toml).

  python3 talk.py area --root <docs repo> "words from the talk"
  python3 talk.py line --time 14:05 --who owner --source "chat, docs session" \
      --area money/plans-and-prices --said '"the owner's words"' --outcome "decision needed: what" \
      --issue <issue URL, or #<n> for an issue in repos.docs>
  python3 talk.py header --date 2026-11-28        # a new day's file starts with this agent header
  python3 talk.py check <docs repo>/log/2026-11-28.md
"""
import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ beside a synced skill
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chotu-flow"))
import flowconf  # noqa: E402
import flowlinks  # noqa: E402

BASE = r"^- ((?:[01]\d|2[0-3]):[0-5]\d) · ([^·]+?) · ([^·]+?) · area: (\S+)"
NO_ISSUE = re.compile(BASE + r"$")
LINE1 = re.compile(BASE + r" · issue: \[#(\d+)\]\(https://github\.com/[\w.-]+/[\w.-]+/issues/\5\)$")
ISSUE_SHAPE = "' · issue: [#<n>](https://github.com/<owner>/<repo>/issues/<n>)'"
LINE2 = re.compile(r"^  - said: \S.*$")
LINE3 = re.compile(r"^  - outcome: (decision needed: \S.*|no decision|ruled: \S+.*)$")


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}
    block = text[4:text.find("\n---", 4)]
    out = {}
    for ln in block.splitlines():
        m = re.match(r"^(\w+):\s*(.*)$", ln)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val.startswith("[") and val.endswith("]"):
                out[key] = [v.strip().strip("\"'") for v in val[1:-1].split(",") if v.strip()]
            else:
                out[key] = val.strip("\"'")
    return out


def area_terms(fm):
    terms = set(fm.get("aliases", []))
    for part in re.split(r"\s*›\s*", fm.get("title", "")):
        if part:
            terms.add(part)
    terms.add(fm["area"].split("/")[-1].replace("-", " "))
    return {t.lower() for t in terms if t}


def cmd_area(args, conf):
    root = Path(args.root)
    areas_dir = root / conf["paths"]["areas"]
    text = " ".join(args.words).lower()
    scored = []
    for readme in sorted(areas_dir.rglob("README.md")):
        fm = front_matter(readme)
        if "area" not in fm:
            continue
        hits = sorted(t for t in area_terms(fm) if re.search(rf"(?<!\w){re.escape(t)}(?!\w)", text))
        if hits:
            scored.append((len(hits), fm["area"], hits))
    if not scored:
        print(f"area: none (no alias matched); use {conf['paths']['no_home']}")
        return 0
    best = max(s[0] for s in scored)
    top = sorted((s for s in scored if s[0] == best), key=lambda s: s[1])
    if len(top) == 1:
        print(f"area: {top[0][1]} (matched: {', '.join(top[0][2])})")
        return 0
    print("areas: tie; pick by the talk's main subject and name the others in the outcome line")
    for _, area, hits in top:
        print(f"- {area} (matched: {', '.join(hits)})")
    return 0


def cmd_line(args, conf):
    fields = {"who": args.who, "source": args.source, "area": args.area, "said": args.said, "outcome": args.outcome,
              "issue": args.issue or ""}
    for name, val in fields.items():
        if "·" in val or "\n" in val:
            sys.exit(f"error: --{name} must be one line with no '·'")
    entry = [f"- {args.time} · {args.who} · {args.source} · area: {args.area}",
             f"  - said: {args.said}",
             f"  - outcome: {args.outcome}"]
    for regex, ln in zip((NO_ISSUE, LINE2, LINE3), entry):
        if not regex.match(ln):
            sys.exit(f"error: not a valid log line: {ln}\n"
                     "outcome is 'decision needed: <what>', 'no decision' or 'ruled: <ruling id>'; time is HH:MM")
    if not args.issue:
        sys.exit("error: no issue link: every log line links the GitHub issue where its talk lives. "
                 "Pass --issue <issue URL or #<n>>; if the talk has no issue yet, open one first: "
                 "its body is the summary, its comments the history.")
    try:
        kind, link = flowlinks.parse(args.issue, conf["repos"]["docs"])
    except ValueError as e:
        sys.exit(f"error: --issue: {e}")
    if kind != "issue":
        sys.exit(f"error: --issue: a log line links the issue where its talk lives, not a "
                 f"{'pull request' if kind == 'pr' else 'ruling'}")
    entry[0] += f" · issue: {link}"
    print("\n".join(entry))
    return 0


def header(date):
    return "\n".join(["---", "type: Log", f'title: "Log: {date}"',
                      f'description: "What was said on {date}: one 3-line entry per talk, with its source, area and issue link."',
                      "---", f"# {date}"])


def cmd_header(args, conf):
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", args.date):
        sys.exit("error: --date is YYYY-MM-DD")
    print(header(args.date))
    return 0


def entry_problems(block, first):
    """One problem per bad line of the entry starting at line number `first`; none for a good entry."""
    block = (block + ["", "", ""])[:3]
    shape = "not a 3-line entry (time · who · source · area · issue, said, outcome)"
    line1 = block[0]
    if LINE1.match(line1):
        found = []
    elif NO_ISSUE.match(line1):
        found = [f"line {first}: no issue link; line 1 ends with {ISSUE_SHAPE}, the issue where the talk lives"]
    elif " · issue: " in line1 and NO_ISSUE.match(line1.split(" · issue: ")[0]):
        found = [f"line {first}: the issue link is {ISSUE_SHAPE}, with the same number in both places"]
    else:
        return [f"line {first}: {shape}"]
    found += [f"line {first + n}: {shape}" for n, rx in ((1, LINE2), (2, LINE3)) if not rx.match(block[n])]
    return found


def cmd_check(args, conf):
    path = Path(args.log)
    lines = path.read_text(encoding="utf-8").splitlines()
    problems = []
    start = 0
    if lines and lines[0] == "---" and "---" in lines[1:]:
        end = lines.index("---", 1)
        keys = {ln.split(":", 1)[0] for ln in lines[1:end] if ":" in ln}
        missing = [k for k in ("type", "title", "description") if k not in keys]
        if missing:
            problems.append(f"line 1: the header lacks {', '.join(missing)}")
        start = end + 1
    else:
        problems.append(f"line 1: no agent header; start the file with: talk.py header --date {path.stem}")
    if not re.match(rf"^# {re.escape(path.stem)}$", lines[start] if start < len(lines) else ""):
        problems.append(f"line {start + 1}: the day's heading is '# {path.stem}'")
    i, entries = start + 1, 0
    while i < len(lines):
        if not lines[i].strip():
            i += 1
            continue
        found = entry_problems(lines[i:i + 3], i + 1)
        if found:
            problems += found
            i += 1
            while i < len(lines) and not lines[i].startswith("- "):
                i += 1
            continue
        entries += 1
        i += 3
    for p in problems:
        print(p)
    if problems:
        print(f"problems: {len(problems)}; good entries: {entries}, in {path.name}")
    else:
        print(f"ok: {entries} entries in {path.name}")
    return 1 if problems else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="path to the docs repo's flow.toml")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("area"); a.add_argument("--root", default="."); a.add_argument("words", nargs="+")
    ln = sub.add_parser("line")
    for name in ("time", "who", "source", "area", "said", "outcome"):
        ln.add_argument(f"--{name}", required=True)
    ln.add_argument("--issue", help="the issue where the talk lives: its URL, or #<n> for an issue in repos.docs")
    c = sub.add_parser("check"); c.add_argument("log")
    h = sub.add_parser("header"); h.add_argument("--date", required=True)
    args = ap.parse_args(argv)
    conf = flowconf.load(args.config, getattr(args, "root", None))
    return {"area": cmd_area, "line": cmd_line, "check": cmd_check, "header": cmd_header}[args.cmd](args, conf)


if __name__ == "__main__":
    sys.exit(main())
