"""log-talk helper: sort a talk into its bucket, find its area, write its one log line, check a day's log.

A talk is sorted before anything is written (owner, 30 Nov 2026): decision, work, knowledge, or none (not for
docs). A point already on the area page or the talk's issue is linked, never copied. Every log line links the
GitHub issue where its talk lives; a line with no issue link is refused.

Standard library only, Python 3.11+. Settings come from the docs repo's docs/agents/flow.toml
(defaults: chotu-flow/config.example.toml).

  python3 talk.py sort --root <docs repo> --area backend/generation-queue --kind ruling \
      --said '"the owner's words"' [--issue-json issue.json] [--six-months yes|no]
                                            # issue.json: gh issue view N --json number,url,body,comments
  python3 talk.py area --root <docs repo> "words from the talk"
  python3 talk.py line --time 14:05 --who owner --source "chat, docs session" \
      --area money/plans-and-prices --bucket decision --issue <issue URL, or #<n> for an issue in repos.docs>
  python3 talk.py header --date 2026-11-28        # a new day's file starts with this agent header
  python3 talk.py check <docs repo>/log/2026-11-28.md
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ beside a synced skill
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chotu-flow"))
import flowconf  # noqa: E402
import flowlinks  # noqa: E402

LOGGED = ("decision", "work", "knowledge")
BASE = re.compile(r"^- ((?:[01]\d|2[0-3]):[0-5]\d) · ([^·]+?) · ([^·]+?) · area: (\S+)")
LINE = re.compile(BASE.pattern + r" · bucket: (decision|work|knowledge)"
                  r" · issue: \[#(\d+)\]\(https://github\.com/[\w.-]+/[\w.-]+/issues/\6\)$")
SHAPE = "- <HH:MM> · <who spoke> · <source> · area: <area> · bucket: <bucket> · issue: <link>"
ISSUE_SHAPE = "' · issue: [#<n>](https://github.com/<owner>/<repo>/issues/<n>)'"

# bucket: (its number and name, what it writes). The fourth bucket writes nothing, not even a log line.
BUCKETS = {
    "decision": ("1, decision or number", "a ruling with record-decision, and a facts entry for a decided number"),
    "work": ("2, work to do", "the work's issue: a spec (area-spec, to-spec) or tickets (area-tickets, to-tickets)"),
    "knowledge": ("3, lasting knowledge", "a comment on the talk's issue, or a line on the area page"),
    "none": ("4, not for docs", "nothing"),
}
KINDS = {"ruling": "decision", "number": "decision", "work": "work", "why": "knowledge", "lesson": "knowledge",
         "trade-off": "knowledge", "research": "knowledge", "status": "none", "chit-chat": "none", "question": "none",
         "unsure": None}
# a kind whose record is not its bucket's usual one (sync karo, the owner's ruling, 1 Dec 2026)
WRITES = {"research": "a research note (chotu-flow house rules section 10) in the area's research/ folder, in one "
                      "docs PR, and its 3-line summary on an issue (section 14)"}
MIN_WORDS = 3  # fewer words than this match too much to call anything a duplicate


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
    print("areas: tie; pick by the talk's main subject and name the others in the talk's comment on its issue")
    for _, area, hits in top:
        print(f"- {area} (matched: {', '.join(hits)})")
    return 0


# ---------- sort ----------

def words(text):
    """Words for the duplicate check, in any script. Digits alone must not be the whole sentence."""
    return re.findall(r"\w+", text.casefold().replace("’", "'"))


def places(args, conf):
    """(label, where, text) for each place the point may already live: the area page, the issue body, its comments.

    label names a place for the 'not found in' line; a comment has none, since its issue is named already."""
    out = []
    page = Path(args.root) / conf["paths"]["areas"] / args.area / "README.md"
    if page.is_file():
        rel = page.relative_to(args.root).as_posix()
        out.append((rel, f"on the area page {rel}", page.read_text(encoding="utf-8")))
    if args.issue_json:
        issue = json.loads(Path(args.issue_json).read_text(encoding="utf-8"))
        url = issue.get("url")
        if not url:
            sys.exit("error: --issue-json needs url: gh issue view <n> --json number,url,body,comments")
        num = issue.get("number") or url.rsplit("/", 1)[-1]
        out.append((f"[#{num}]({url})", f"in the body of [#{num}]({url})", issue.get("body") or ""))
        for c in issue.get("comments", []):
            out.append((None, f"in a comment on [#{num}]({c.get('url') or url})", c.get("body") or ""))
    return out


def duplicate(said, found_in):
    """(found, the duplicate check line): the said words, as words, against each place in order."""
    needle = words(said)
    if len(needle) < MIN_WORDS:
        return False, f"skipped, fewer than {MIN_WORDS} words to compare"
    joined = " " + " ".join(needle) + " "
    for _, where, text in found_in:
        if joined in " " + " ".join(words(text)) + " ":
            return True, f"found {where}"
    checked = [label for label, _, _ in found_in if label]
    if not checked:
        return False, "nothing to check yet: no area page and no issue"
    return False, "not found in " + " or ".join(checked)


def sort(args, conf):
    """(bucket, why, found, the duplicate check line) for one talk; chotu-flow's sync karo runs it too."""
    bucket, why = KINDS[args.kind], ""
    if bucket is None:
        if not args.six_months:
            sys.exit('error: --kind unsure: ask yourself one line, "will someone need this in 6 months?", '
                     "and pass --six-months yes or no; never ask the owner")
        bucket = "knowledge" if args.six_months == "yes" else "none"
        why = ": someone will need it in 6 months" if bucket == "knowledge" else ": nobody will need it in 6 months"
    elif args.six_months:
        sys.exit("error: --six-months answers --kind unsure only")
    found, check = duplicate(args.said, places(args, conf))
    if found:
        bucket, why = "none", ": already recorded"
    return bucket, why, found, check


def sort_lines(bucket, why, check):
    return [f"bucket: {bucket} ({BUCKETS[bucket][0]}{why})", f"duplicate check: {check}"]


def cmd_sort(args, conf):
    bucket, why, found, check = sort(args, conf)
    print("\n".join(sort_lines(bucket, why, check)))
    if found:
        print("write: nothing, and no log line; link to it instead of copying it")
    elif bucket == "none":
        print("write: nothing, and no log line")
    else:
        print(f"write: {WRITES.get(args.kind, BUCKETS[bucket][1])}; then the log line with --bucket {bucket}")
    return 0


# ---------- line, header, check ----------

def cmd_line(args, conf):
    fields = {"who": args.who, "source": args.source, "area": args.area, "issue": args.issue or ""}
    for name, val in fields.items():
        if "·" in val or "\n" in val:
            sys.exit(f"error: --{name} must be one line with no '·'")
    if not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", args.time):
        sys.exit("error: --time is HH:MM, from 00:00 to 23:59")
    if args.bucket not in LOGGED:
        sys.exit("error: --bucket is decision, work or knowledge, from talk.py sort; a talk sorted none writes no log line")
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
    line = f"- {args.time} · {args.who} · {args.source} · area: {args.area} · bucket: {args.bucket} · issue: {link}"
    if not LINE.match(line):
        sys.exit(f"error: not a valid log line: {line}\nthe shape is: {SHAPE}")
    print(line)
    return 0


def header(date, area=""):
    lines = ["---", "type: Log", f'title: "Log: {date}"',
             f'description: "What was said on {date}: one line per talk, with its source, area, bucket and issue link."']
    if area:
        lines.append(f"area: {area}")
    return "\n".join(lines + ["---", f"# {date}"])


def cmd_header(args, conf):
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", args.date):
        sys.exit("error: --date is YYYY-MM-DD")
    print(header(args.date, conf["paths"].get("log_area", "")))
    return 0


def line_problem(line, n):
    """None for a good log line; otherwise its one problem."""
    if LINE.match(line):
        return None
    if line.startswith("  - "):
        return f"line {n}: one line per talk; the said words and the outcome go in the talk's issue, not the log"
    m = BASE.match(line)
    if not m:
        return f"line {n}: not a log line ({SHAPE})"
    rest = line[m.end():]
    if " · issue: " not in rest:
        return f"line {n}: no issue link; the line ends with {ISSUE_SHAPE}, the issue where the talk lives"
    if not re.match(r" · bucket: (decision|work|knowledge) · issue: ", rest):
        return f"line {n}: no bucket; after the area comes ' · bucket: <decision, work or knowledge>', from talk.py sort"
    return f"line {n}: the issue link is {ISSUE_SHAPE}, with the same number in both places"


def header_problems(lines, stem):
    """(problems, index of the first line after the header)."""
    if not (lines and lines[0] == "---" and "---" in lines[1:]):
        return [f"line 1: no agent header; start the file with: talk.py header --date {stem}"], 0
    end = lines.index("---", 1)
    keys = {ln.split(":", 1)[0] for ln in lines[1:end] if ":" in ln}
    missing = [k for k in ("type", "title", "description") if k not in keys]
    return ([f"line 1: the header lacks {', '.join(missing)}"] if missing else []), end + 1


def cmd_check(args, conf):
    path = Path(args.log)
    lines = path.read_text(encoding="utf-8").splitlines()
    problems, start = header_problems(lines, path.stem)
    if not re.match(rf"^# {re.escape(path.stem)}$", lines[start] if start < len(lines) else ""):
        problems.append(f"line {start + 1}: the day's heading is '# {path.stem}'")
    entries = 0
    for i in range(start + 1, len(lines)):
        ln = lines[i]
        if not ln.strip() or (ln.startswith("  - ") and lines[i - 1].startswith("  - ")):
            continue  # a blank line, or the rest of an old entry, already reported
        problem = line_problem(ln, i + 1)
        if problem:
            problems.append(problem)
        else:
            entries += 1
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
    s = sub.add_parser("sort")
    s.add_argument("--root", default=".")
    s.add_argument("--area", required=True, help="the talk's area, from talk.py area")
    s.add_argument("--kind", required=True, choices=list(KINDS))
    s.add_argument("--said", required=True, help="the talk's words, as said")
    s.add_argument("--issue-json", help="the talk's issue, if it has one: gh issue view N --json number,url,body,comments")
    s.add_argument("--six-months", choices=["yes", "no"], help='with --kind unsure: "will someone need this in 6 months?"')
    a = sub.add_parser("area"); a.add_argument("--root", default="."); a.add_argument("words", nargs="+")
    ln = sub.add_parser("line")
    for name in ("time", "who", "source", "area", "bucket"):
        ln.add_argument(f"--{name}", required=True)
    ln.add_argument("--issue", help="the issue where the talk lives: its URL, or #<n> for an issue in repos.docs")
    c = sub.add_parser("check"); c.add_argument("log")
    h = sub.add_parser("header"); h.add_argument("--date", required=True)
    args = ap.parse_args(argv)
    conf = flowconf.load(args.config, getattr(args, "root", None))
    return {"sort": cmd_sort, "area": cmd_area, "line": cmd_line, "check": cmd_check,
            "header": cmd_header}[args.cmd](args, conf)


if __name__ == "__main__":
    sys.exit(main())
