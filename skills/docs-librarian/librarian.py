"""docs-librarian helper: docs with no home, merged PRs missing from an area changelog, the state line.

Standard library only, Python 3.11+. Settings come from the docs repo's docs/agents/flow.toml
(defaults: chotu-flow/config.example.toml).

  python3 librarian.py orphans --root <docs repo>
  python3 librarian.py gaps merged.json --root <docs repo>   # gh pr list --state merged --json number,url,title,body
  python3 librarian.py state-line --date 2026-11-28 --what "..." [--link <url>]
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ beside a synced skill
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chotu-flow"))
import flowconf  # noqa: E402

LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")


def has_area(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("---\n"):
        return False
    return bool(re.search(r"^area:\s*\S", text[4:text.find("\n---", 4)], re.M))


def skipped(rel, skip):
    for s in skip:
        if s.endswith("/") and (rel + "/").startswith(s):
            return True
        if not s.endswith("/") and Path(rel).name == s:
            return True
    return False


def markdown_files(root):
    """The repo's own Markdown files: what git tracks or would track (other worktrees and ignored files left out).
    Outside git: every .md file, skipping dot folders and node_modules."""
    try:
        out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", "*.md"],
                             cwd=root, capture_output=True, text=True, check=True).stdout
        return sorted({root / ln for ln in out.splitlines() if ln and (root / ln).is_file()})
    except (OSError, subprocess.CalledProcessError):
        return sorted(p for p in root.rglob("*.md")
                      if not any(part.startswith(".") or part == "node_modules" for part in p.relative_to(root).parts))


def cmd_orphans(args, conf):
    root = Path(args.root).resolve()
    areas = root / conf["paths"]["areas"]
    linked = set()
    for readme in areas.rglob("README.md"):
        for target in LINK.findall(readme.read_text(encoding="utf-8")):
            if not target.startswith(("http://", "https://", "mailto:")):
                linked.add((readme.parent / target).resolve())
    orphans = []
    for doc in markdown_files(root):
        rel = doc.relative_to(root).as_posix()
        if skipped(rel, conf["librarian"]["skip"]) or doc.resolve() in linked or has_area(doc):
            continue
        orphans.append(rel)
    print(f"orphans: {len(orphans)}")
    for rel in orphans:
        print(f"- {rel}: no area: header and no link from an area page; place it, or move it to {conf['paths']['no_home']}")
    return 1 if orphans else 0


def cmd_gaps(args, conf):
    root = Path(args.root)
    prs = json.loads(Path(args.merged).read_text(encoding="utf-8"))
    gaps = []
    for pr in prs:
        m = re.search(r"^\s*`?areas:`?\s*(.+)$", pr.get("body", ""), re.M | re.I)
        if not m or m.group(1).strip().lower().startswith("none"):
            continue
        for area in sorted(set(re.findall(r"\b([a-z0-9-]+/[a-z0-9-]+)\b", m.group(1)))):
            page = root / conf["paths"]["areas"] / area / "README.md"
            if not page.is_file():
                gaps.append(f"{pr['url']} names {area}, which has no area page")
                continue
            log = re.search(r"^## Changelog\s*\n(.*?)(?=^## |\Z)", page.read_text(encoding="utf-8"), re.M | re.S)
            text = log.group(1) if log else ""
            if pr["url"] not in text and not re.search(rf"\b(PR |#){pr['number']}\b", text):
                gaps.append(f"{pr['url']} changed {area}, but its changelog does not name it")
    print(f"gaps: {len(gaps)}")
    for g in gaps:
        print(f"- {g}")
    return 1 if gaps else 0


def cmd_state_line(args, conf):
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", args.date):
        sys.exit("error: --date is YYYY-MM-DD")
    link = f" ([link]({args.link}))" if args.link else ""
    print(f"under '{conf['librarian']['state_heading']}', newest first:")
    print(f"**{args.date}:** {args.what.rstrip('.')}{link}.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="path to the docs repo's flow.toml")
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("orphans"); o.add_argument("--root", default=".")
    g = sub.add_parser("gaps"); g.add_argument("merged"); g.add_argument("--root", default=".")
    s = sub.add_parser("state-line")
    s.add_argument("--date", required=True); s.add_argument("--what", required=True); s.add_argument("--link")
    args = ap.parse_args(argv)
    conf = flowconf.load(args.config, getattr(args, "root", None))
    return {"orphans": cmd_orphans, "gaps": cmd_gaps, "state-line": cmd_state_line}[args.cmd](args, conf)


if __name__ == "__main__":
    sys.exit(main())
