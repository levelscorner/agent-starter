"""issue-handoff helper: write a handoff comment, and check one before posting it.

Standard library only, Python 3.11+. Settings come from the docs repo's docs/agents/flow.toml
(defaults: chotu-flow/config.example.toml).

  python3 handoff.py write --agent "Claude Code (session)" --stage 4 --done "..." --next "..." \
      --read <url or path> [--read ...] [--skill <name> ...] [--waits "..."]
  python3 handoff.py check comment.md

Matt Pocock's handoff part, its suggested skills, is always there ("none" when no skill applies); ours only adds.
"""
import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ beside a synced skill
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chotu-flow"))
import flowconf  # noqa: E402

FIRST = re.compile(r"^.+? · stage \d+ · handoff$")
# A name like GITHUB_TOKEN or client_secret has no word boundary before the keyword.
# Quoted keys, Bearer, Cookie and the shapes scripts/check.sh already rejects are caught too.
SECRET = re.compile(
    r"""(?i:(?:^|[^A-Za-z0-9])\w*(?:password|passwd|secret|token|api[_-]?key)\w*['"]?\s*[:=]\s*['"]?\S{6,}"""
    r"|authorization:\s*bearer\s+\S{6,}|cookie:\s*\S{6,})"
    r"|sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{6,}"
    r"|nvapi-\S{6,}|xox[baprs]-[A-Za-z0-9-]{6,}|AIza[0-9A-Za-z_-]{8,}"
    r"|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY"
)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
LINKISH = re.compile(r"^(https?://\S+|`[^`]+`|\[[^\]]+\]\(https?://[^)]+\))$")


def cmd_write(args, conf):
    lines = [f"{args.agent} · stage {args.stage} · handoff", "",
             f"**Done:** {args.done}", f"**Next:** {args.next}"]
    if args.waits:
        lines.append(f"**Waits on:** {args.waits}")
    lines.append("**Read:**")
    lines += [f"- {r if r.startswith('http') else '`' + r + '`'}" for r in args.read]
    lines.append(f"**Suggested skills:** {', '.join(args.skill) if args.skill else 'none'}")  # Pocock's handoff part
    print("\n".join(lines))
    return 0


def cmd_check(args, conf):
    text = Path(args.comment).read_text(encoding="utf-8")
    lines = text.strip().splitlines()
    problems = []
    if not lines or not FIRST.match(lines[0]):
        problems.append("first line: '<agent> (<session>) · stage <n> · handoff'")
    if not re.search(r"^\*\*Next:\*\* \S", text, re.M):
        problems.append("no '**Next:**' line: the next agent's first step")
    read = re.search(r"^\*\*Read:\*\*\s*\n((?:- .*\n?)+)", text, re.M)
    if not read:
        problems.append("no '**Read:**' list: link the spec, ticket, PR or notes instead of pasting them")
    else:
        for item in re.findall(r"^- (.+)$", read.group(1), re.M):
            if not LINKISH.match(item.strip()):
                problems.append(f"Read item is not a link or path: {item.strip()[:50]}")
    if not re.search(r"^\*\*Suggested skills:\*\* \S", text, re.M):
        problems.append("no '**Suggested skills:**' line: the skills the next agent should load, or none (Pocock's handoff part)")
    if len(lines) > conf["handoff"]["max_lines"]:
        problems.append(f"{len(lines)} lines (most {conf['handoff']['max_lines']}): the content belongs in what you link")
    for n, ln in enumerate(lines, 1):
        if SECRET.search(ln):
            problems.append(f"line {n}: looks like a secret; remove it")
        for addr in EMAIL.findall(ln):
            if "noreply" not in addr:
                problems.append(f"line {n}: an email address is personal data; remove it")
    for p in problems:
        print(f"- {p}")
    print("ok" if not problems else f"BLOCK: {len(problems)} problem{'s' if len(problems) > 1 else ''}")
    return 1 if problems else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="path to the docs repo's flow.toml")
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("write")
    for name in ("agent", "stage", "done", "next"):
        w.add_argument(f"--{name}", required=True)
    w.add_argument("--read", action="append", required=True, help="a URL or repo path; repeat")
    w.add_argument("--skill", action="append"); w.add_argument("--waits")
    c = sub.add_parser("check"); c.add_argument("comment")
    args = ap.parse_args(argv)
    return {"write": cmd_write, "check": cmd_check}[args.cmd](args, flowconf.load(args.config))


if __name__ == "__main__":
    sys.exit(main())
