"""record-decision helper: the next free ruling number, a new ruling file, and marking an old one replaced.

Standard library only, Python 3.11+. Rulings are files named RUL-NN-<slug>.md in paths.rulings, with
front matter number:, date:, status: (stands or replaced), area:, replaces:, replaced_by:, source:, confirmed:.
Settings come from the docs repo's docs/agents/flow.toml (defaults: chotu-flow/config.example.toml).

  python3 ruling.py next --root <docs repo>
  python3 ruling.py new --root <docs repo> --number 34 --title "..." --date 2026-11-28 --area <umbrella>/<area> \
      --words "the owner's exact words" [--words ...] --source "where they said it" [--replaces "RUL-04 (...)"]
  python3 ruling.py replace --root <docs repo> --number 4 --by "RUL-09, 28 Nov 2026"
"""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ beside a synced skill
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chotu-flow"))
import flowconf  # noqa: E402

FILE = re.compile(r"^RUL-(\d+)-[a-z0-9-]+\.md$")


def slug(title):
    words = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-").split("-")
    return "-".join(words[:8])


def rulings(folder):
    """{number: [file names]} from file names and number: keys."""
    seen = defaultdict(list)
    for f in sorted(folder.glob("*.md")):
        m = FILE.match(f.name)
        key = re.search(r"^number:\s*(\d+)\s*$", f.read_text(encoding="utf-8"), re.M)
        if m or key:
            seen[int(key.group(1) if key else m.group(1))].append(f.name)
    return seen


def cmd_next(args, conf):
    folder = Path(args.root) / conf["paths"]["rulings"]
    if not folder.is_dir():
        print(f"next: RUL-01 (no {conf['paths']['rulings']} folder yet; see 'No ruling home yet' in record-decision)")
        return 0
    seen = rulings(folder)
    odd = sorted(f.name for f in folder.glob("RUL-*.md") if not FILE.match(f.name))
    nxt = max(seen, default=0) + 1
    files = sum(len(v) for v in seen.values())
    print(f"next: RUL-{nxt:02d} ({files} ruling files in {conf['paths']['rulings']}); file: RUL-{nxt:02d}-<slug>.md")
    problems = 0
    for n, files in sorted(seen.items()):
        if len(files) > 1:
            print(f"duplicate: RUL-{n:02d} is used by {', '.join(files)}; give one of them a new number in this PR")
            problems += 1
    for name in odd:
        print(f"misnamed: {name}; ruling files are RUL-NN-<slug>.md")
        problems += 1
    return 1 if problems else 0


def cmd_new(args, conf):
    errors = []
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", args.date):
        errors.append("--date is YYYY-MM-DD")
    if not re.match(r"^[a-z0-9-]+/[a-z0-9-]+$", args.area):
        errors.append("--area is <umbrella>/<area>")
    if args.replaces and re.search(rf"\bRUL-0*{args.number}\b", args.replaces):
        errors.append("a ruling cannot replace itself")
    words = [w.strip().strip('"') for w in args.words if w.strip().strip('"')]
    if not words:
        errors.append("--words holds the owner's exact words, quoted at the moment of the ruling")
    if args.root:
        taken = rulings(Path(args.root) / conf["paths"]["rulings"]).get(args.number)
        if taken:
            errors.append(f"RUL-{args.number:02d} is taken by {', '.join(taken)}; run ruling.py next")
    if errors:
        sys.exit("error: " + "; ".join(errors))
    rid = f"RUL-{args.number:02d}"
    replaces = args.replaces or "none"
    q = lambda s: '"' + s.replace('"', '\\"') + '"'
    print(f"file: {conf['paths']['rulings']}/{rid}-{slug(args.title)}.md")
    print("\n".join([
        "---", "type: Ruling", f"title: {q(f'{rid}: {args.title}')}", f"description: {q(args.title + '.')}",
        f"number: {args.number}", f"date: {args.date}", "status: stands", f"area: {args.area}",
        f"replaces: {q(replaces)}", f"source: {q(args.source)}", "confirmed: false", "---",
        f"# {rid}: {args.title}", "",
        f"**Status:** stands. **Date:** {args.date}. **Area:** {args.area}.", "",
        "## The owner's words", "",
        *[f'- "{w}"' for w in words], "",
        "## Replaces", "", replaces, "",
        "## Confirmation", "", "Waiting for the owner to confirm these words on the decision's issue.",
    ]))
    return 0


def cmd_replace(args, conf):
    folder = Path(args.root) / conf["paths"]["rulings"]
    files = rulings(folder).get(args.number, [])
    if len(files) != 1:
        sys.exit(f"error: RUL-{args.number:02d} matches {len(files)} files; fix the numbering first (ruling.py next)")
    path = folder / files[0]
    text = path.read_text(encoding="utf-8")
    end = text.find("\n---", 4)
    head, body = text[:end], text[end:]
    head = re.sub(r"^status:.*$", "status: replaced", head, count=1, flags=re.M)
    by = '"' + args.by.replace('"', '\\"') + '"'
    if re.search(r"^replaced_by:", head, re.M):
        head = re.sub(r"^replaced_by:.*$", f"replaced_by: {by}", head, count=1, flags=re.M)
    else:
        head = re.sub(r"^(status: replaced)$", rf"\1\nreplaced_by: {by}", head, count=1, flags=re.M)
    body = re.sub(r"\*\*Status:\*\* stands\.", "**Status:** replaced.", body, count=1)
    print(f"file: {conf['paths']['rulings']}/{files[0]}")
    print(head + body, end="" if (head + body).endswith("\n") else "\n")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="path to the docs repo's flow.toml")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("next"); n.add_argument("--root", default=".")
    w = sub.add_parser("new")
    w.add_argument("--number", type=int, required=True)
    for name in ("title", "date", "area", "source"):
        w.add_argument(f"--{name}", required=True)
    w.add_argument("--words", action="append", required=True, help="the owner's exact words; repeat for more")
    w.add_argument("--replaces", help="what it replaces, for example 'RUL-04 (the old rule)'")
    w.add_argument("--root", help="the docs repo; when given, the number must be free there")
    r = sub.add_parser("replace"); r.add_argument("--root", default=".")
    r.add_argument("--number", type=int, required=True); r.add_argument("--by", required=True)
    args = ap.parse_args(argv)
    conf = flowconf.load(args.config, getattr(args, "root", None))
    return {"next": cmd_next, "new": cmd_new, "replace": cmd_replace}[args.cmd](args, conf)


if __name__ == "__main__":
    sys.exit(main())
