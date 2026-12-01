"""area-tickets helper: turn an approved breakdown into ticket bodies and a publish script.

Standard library only, Python 3.11+. Settings come from the docs repo's docs/agents/flow.toml
(defaults: chotu-flow/config.example.toml).

  python3 tickets.py plan breakdown.json --root <docs repo> --out <dir>   # writes <dir>/publish.sh and <dir>/<key>.md
  python3 tickets.py plan breakdown.json --root <docs repo> --stdout      # prints the same files, for review

Each body fills the repo's own ticket template (paths.ticket_template); this skill keeps no copy. The template keeps
Matt Pocock's four to-tickets headings, in his order; ours only adds (owner, 1 Dec 2026). A ticket's blockers are set
twice: as native links (--blocked-by) and in his "## Blocked by", whose numbers publish.sh fills in as it goes.
A ticket's "kind" is "code" (the default: its PR carries an areas: line) or "docs" (its PR keeps invalidates:).

breakdown.json:
  {"repo": "OWNER/REPO", "parent": 12, "area": "how-we-build/docs-system", "area_name": "How we build › Docs system",
   "tickets": [{"key": "t1", "title": "...", "type": "AFK", "estimate": "3 h", "dod": ["T", "R"], "touches": ["scripts/x.py"],
                "what": "...", "criteria": ["..."], "blocked_by": ["t0", "https://github.com/o/r/pull/7"]}]}
"""
import argparse
import json
import re
import shlex
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ beside a synced skill
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chotu-flow"))
import flowconf  # noqa: E402

PR_RE = re.compile(r"^https://github\.com/[^/]+/[^/]+/pull/\d+$")
FIELDS = ("key", "title", "type", "estimate", "dod", "touches", "what", "criteria")
POCOCK = ["Parent", "What to build", "Acceptance criteria", "Blocked by"]  # his issue template (1.3.1), in his order


def var(key):
    return "t_" + re.sub(r"\W", "_", key)


def slot(key):
    """Where a blocker's number goes in a body until publish.sh knows it."""
    return f"@{var(key)}@"


def ticket_blockers(t):
    return [b for b in t.get("blocked_by", []) if not PR_RE.match(b)]


def blocked_by(t, plan, prs):
    """Pocock's "## Blocked by": each blocking ticket, or his line for none."""
    titles = {x["key"]: x["title"] for x in plan["tickets"]}
    blockers = ticket_blockers(t)
    if blockers:
        return "\n".join(f"- {titles[b]} (#{slot(b)})" for b in blockers)
    if prs:
        return "None among the tickets; it waits for the pull requests under Also waits for."
    return "None (can start immediately)"


def ref(parent):
    return f"#{parent}" if isinstance(parent, int) or str(parent).isdigit() else str(parent)


def validate(plan):
    errors = []
    for top in ("repo", "parent", "area", "area_name", "tickets"):
        if top not in plan:
            errors.append(f"breakdown has no '{top}'")
    keys = [t.get("key") for t in plan.get("tickets", [])]
    shell = {}
    for k in keys:
        if k and var(k) in shell and shell[var(k)] != k:
            errors.append(f"keys '{shell[var(k)]}' and '{k}' give the same shell name; rename one")
        elif k and not re.fullmatch(r"[A-Za-z0-9_-]+", str(k)):
            errors.append(f"ticket {k}: key is letters, digits, - and _ only")
        elif k:
            shell[var(k)] = k
    if len(set(keys)) != len(keys):
        errors.append("two tickets share a key")
    for t in plan.get("tickets", []):
        for f in FIELDS:
            if not t.get(f):
                errors.append(f"ticket {t.get('key', '?')}: no '{f}'")
        if t.get("kind", "code") not in {"code", "docs"}:
            errors.append(f"ticket {t.get('key', '?')}: kind is 'code' or 'docs'")
        for b in t.get("blocked_by", []):
            if b not in keys and not PR_RE.match(b):
                errors.append(f"ticket {t.get('key', '?')}: blocker '{b}' is neither a ticket key nor a pull request URL")
    return errors


def order(tickets):
    """Blockers first, keeping the breakdown's order among equals; error on a cycle."""
    by_key = {t["key"]: t for t in tickets}
    done, out, visiting = set(), [], set()

    def visit(key, path):
        if key in done:
            return
        if key in visiting:
            sys.exit(f"error: blocking cycle: {' -> '.join(path + [key])}")
        visiting.add(key)
        for b in by_key[key].get("blocked_by", []):
            if b in by_key:
                visit(b, path + [key])
        visiting.discard(key)
        done.add(key)
        out.append(by_key[key])

    for t in tickets:
        visit(t["key"], [])
    return out


def body(t, plan, conf, template):
    """The repo's ticket template with its top line and sections filled; its hidden notes stay."""
    if template.startswith("---\n"):
        template = template[template.find("\n---", 4) + 4:].lstrip("\n")
    paths = ", ".join(f"`{p}`" for p in t["touches"])
    top = (f"> **Stage:** 3 Tickets · ready · **Working now:** none · **Area:** {plan['area_name']} · "
           f"**Type:** {t['type']} · **Estimate:** {t['estimate']} · **Touches:** {paths}")
    pr_line = ("The PR's `invalidates:` line names the docs it changes or makes stale" if t.get("kind") == "docs"
               else "The PR's `areas:` line names the area sections it changes")
    prs = [b for b in t.get("blocked_by", []) if PR_RE.match(b)]
    fill = {
        "Parent": ref(plan["parent"]),
        "What to build": t["what"],
        "Acceptance criteria": "\n".join([f"- [ ] {c}" for c in t["criteria"]] + [
            f"- [ ] Definition of done: categories {', '.join(t['dod'])} apply; every line ticked or `n/a: reason`",
            f"- [ ] {pr_line}"]),
        "Blocked by": blocked_by(t, plan, prs),
        "Also waits for": "\n".join(f"- {p} merged (a pull request cannot be a native blocker)" for p in prs) or "none",
    }
    parts = re.split(r"^(## .+)$", template, flags=re.M)
    head, out = parts[0], []
    head_lines = head.split("\n")
    if head_lines and head_lines[0].startswith("> **Stage:**"):
        head_lines[0] = top
    else:
        head_lines = [top, ""] + head_lines
    out.append("\n".join(head_lines).rstrip("\n") + "\n")
    for heading, text in zip(parts[1::2], parts[2::2]):
        name = heading[3:].strip()
        content = fill.get(name, re.sub(r"<!--.*?-->", "", text, flags=re.S).strip())
        out.append(f"\n{heading}\n\n{content}\n")
    names = [h[3:].strip() for h in parts[1::2]]
    missing = [n for n in fill if n not in names]
    if missing:
        sys.exit(f"error: the ticket template has no section {', '.join(missing)}")
    if [n for n in names if n in POCOCK] != POCOCK:
        sys.exit("error: the ticket template has Pocock's to-tickets headings out of his order: "
                 + ", ".join(f"## {n}" for n in POCOCK))
    return "".join(out)


def script(ordered, plan, conf):
    label = f"{conf['labels']['area_prefix']}{plan['area']}"
    q = shlex.quote
    out = ["#!/usr/bin/env bash",
           f"# Publishes {len(ordered)} ticket{'' if len(ordered) == 1 else 's'} under {ref(plan['parent'])}, blockers first. Generated by tickets.py; read it before running.",
           "set -euo pipefail", 'cd "$(dirname "$0")"', f"REPO={q(plan['repo'])}", "",
           "# The area label first: publishing with a missing label fails.",
           "labels=$(gh label list --repo \"$REPO\" --limit 1000 --json name --jq '.[].name')",
           f"grep -qxF {q(label)} <<<\"$labels\" || gh label create {q(label)} --repo \"$REPO\" --description {q('Area: ' + plan['area_name'])}", ""]
    if any(ticket_blockers(t) for t in ordered):
        out += ["# A body's '## Blocked by' gets each blocker's number as that blocker is made; --blocked-by sets the same links natively."]
    for t in ordered:
        blockers = ticket_blockers(t)
        v = var(t["key"])
        source = q(t["key"] + ".md")
        if blockers:
            fills = " ".join(f"-e \"s/{slot(b)}/${var(b)}/g\"" for b in blockers)
            cmd = f"{v}=$(sed {fills} {source} | gh issue create --repo \"$REPO\""
            body_file = "-"
        else:
            cmd = f"{v}=$(gh issue create --repo \"$REPO\""
            body_file = source
        cmd += (f" --parent {q(str(plan['parent']))} --title {q(t['title'])} "
                f"--body-file {body_file} --label {q(conf['labels']['ready'])} --label {q(label)}")
        if blockers:
            cmd += " --blocked-by \"" + ",".join(f"${var(b)}" for b in blockers) + "\""
        out += [cmd + ")", f"{v}=${{{v}##*/}}", f"echo {q(t['key'] + ': #')}\"${v}\""]
    return "\n".join(out) + "\n"


def cmd_plan(args, conf):
    plan = json.loads(Path(args.breakdown).read_text(encoding="utf-8"))
    errors = validate(plan)
    if errors:
        for e in errors:
            print(f"error: {e}")
        return 1
    tpath = Path(args.template) if args.template else Path(args.root) / conf["paths"]["ticket_template"]
    if not tpath.is_file():
        print(f"error: no ticket template at {tpath}; the docs repo provides it (paths.ticket_template)")
        return 2
    template = tpath.read_text(encoding="utf-8")
    ordered = order(plan["tickets"])
    files = {"publish.sh": script(ordered, plan, conf)}
    for t in ordered:
        files[f"{t['key']}.md"] = body(t, plan, conf, template)
    print(f"order: {' -> '.join(t['key'] for t in ordered)}")
    if args.stdout:
        for name, text in files.items():
            print(f"==> {name} <==")
            print(text, end="")
        return 0
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (out / name).write_text(text, encoding="utf-8")
    print(f"wrote: {out / 'publish.sh'} and {len(ordered)} bodies; read them, then run: bash {out / 'publish.sh'}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="path to the docs repo's flow.toml")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("breakdown"); p.add_argument("--root", default=".")
    p.add_argument("--template", help="the ticket template, if not at paths.ticket_template under --root")
    dest = p.add_mutually_exclusive_group(required=True)
    dest.add_argument("--out"); dest.add_argument("--stdout", action="store_true")
    args = ap.parse_args(argv)
    return cmd_plan(args, flowconf.load(args.config, args.root))


if __name__ == "__main__":
    sys.exit(main())
