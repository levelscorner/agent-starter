"""record-decision helper: the next free ruling id, and a new ruling file.

Standard library only, Python 3.11+. Settings come from the docs repo's docs/agents/flow.toml
(defaults: chotu-flow/config.example.toml).

  python3 ruling.py next --root <docs repo>
  python3 ruling.py new --id RUL-17 --title "..." --date 2026-11-28 --words "the owner's exact words" \
      --source "chat, docs session" --replaces RUL-4 --area money/plans-and-prices [--fact price.in.creator]
"""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ beside a synced skill
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chotu-flow"))
import flowconf  # noqa: E402

ID = re.compile(r"^RUL-(\d+)$")


def cmd_next(args, conf):
    folder = Path(args.root) / conf["paths"]["rulings"]
    if not folder.is_dir():
        print(f"next: RUL-1 (no {conf['paths']['rulings']} folder yet; see 'No ruling home yet' in record-decision)")
        return 0
    seen = defaultdict(list)
    for f in sorted(folder.glob("*.md")):
        m = re.search(r"^id:\s*(RUL-\d+)\s*$", f.read_text(encoding="utf-8"), re.M)
        rid = m.group(1) if m else f.stem
        if ID.match(rid):
            seen[int(ID.match(rid).group(1))].append(f.name)
    top = max(seen, default=0)
    dupes = {n: files for n, files in seen.items() if len(files) > 1}
    print(f"next: RUL-{top + 1}")
    for n, files in sorted(dupes.items()):
        print(f"duplicate: RUL-{n} is used by {', '.join(files)}; give one of them a new id in this PR")
    return 1 if dupes else 0


def cmd_new(args, conf):
    errors = []
    if not ID.match(args.id):
        errors.append("--id is RUL-<number>")
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", args.date):
        errors.append("--date is YYYY-MM-DD")
    if not re.match(r"^(none|RUL-\d+|ADR-\d+)(,\s*(RUL|ADR)-\d+)*$", args.replaces):
        errors.append("--replaces is none, or ruling and ADR ids (RUL-4, ADR-0066)")
    if args.id in re.split(r",\s*", args.replaces):
        errors.append("a ruling cannot replace itself")
    if not args.words.strip() or args.words.strip().strip('"') == "":
        errors.append("--words holds the owner's exact words")
    if errors:
        sys.exit("error: " + "; ".join(errors))
    words = args.words.strip().strip('"')
    facts = ", ".join(args.fact) if args.fact else "none"
    print("\n".join([
        "---",
        "type: Ruling",
        f'title: "{args.id}: {args.title}"',
        f'description: "{args.title}, ruled by the owner on {args.date}."',
        f"id: {args.id}",
        f"date: {args.date}",
        f"area: {args.area}",
        f"replaces: {args.replaces}",
        f"facts: [{facts if args.fact else ''}]",
        "---",
        f"# {args.id}: {args.title}",
        "",
        f'> "{words}"',
        "",
        f"- **Said:** {args.date}, {args.source}",
        f"- **Replaces:** {args.replaces}",
        f"- **Area:** {args.area}",
        f"- **Facts:** {facts}",
    ]))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="path to the docs repo's flow.toml")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("next"); n.add_argument("--root", default=".")
    w = sub.add_parser("new")
    for name in ("id", "title", "date", "words", "source", "replaces", "area"):
        w.add_argument(f"--{name}", required=True)
    w.add_argument("--fact", action="append", help="a facts key this ruling sets (repeat for more)")
    args = ap.parse_args(argv)
    conf = flowconf.load(args.config, getattr(args, "root", None))
    return {"next": cmd_next, "new": cmd_new}[args.cmd](args, conf)


if __name__ == "__main__":
    sys.exit(main())
