"""area-spec helper: check a spec issue body against the repo's own spec template before it is published.

The template must keep Matt Pocock's seven to-spec headings, in his order; ours only adds (owner, 1 Dec 2026).

Standard library only, Python 3.11+. The template is the docs repo's file at paths.spec_template
(settings: docs/agents/flow.toml, defaults in chotu-flow/config.example.toml); this skill keeps no copy.

  python3 spec.py check body.md --root <docs repo>
  python3 spec.py check body.md --template <path to spec.md>
"""
import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ beside a synced skill
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chotu-flow"))
import flowconf  # noqa: E402

CHANGES = "Changes by section"
# Matt Pocock's to-spec headings (1.3.1), in his order. The template keeps every one; ours are added between and
# after them, never in their place (the owner's ruling, 1 Dec 2026).
POCOCK = ["Problem Statement", "Solution", "User Stories", "Implementation Decisions", "Testing Decisions",
          "Out of Scope", "Further Notes"]


def pocock_gaps(headings):
    """What the template lacks of Pocock's headings, or that they are out of his order."""
    missing = [h for h in POCOCK if h not in headings]
    if missing:
        return [f"spec template: no '## {h}', a heading of Pocock's to-spec; keep all seven, in his order" for h in missing]
    if [h for h in headings if h in POCOCK] != POCOCK:
        return ["spec template: Pocock's to-spec headings are out of his order: " + ", ".join(f"## {h}" for h in POCOCK)]
    return []


def clean(text):
    """Drop the template's front matter and every <!-- hidden --> comment."""
    if text.startswith("---\n"):
        text = text[text.find("\n---", 4) + 4:]
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def section(text, level, heading):
    marks = "#" * level
    m = re.search(rf"^{marks} {re.escape(heading)}[^\n]*\n(.*?)(?=^#{{1,{level}}} |\Z)", text, re.M | re.S)
    return m.group(1) if m else None


def subsections(text):
    changes = section(text, 2, CHANGES) or ""
    return re.findall(r"^### (.+)$", changes, re.M), changes


def check(body, template):
    t, b = clean(template), clean(body)
    problems = []
    first = next((ln for ln in b.splitlines() if ln.strip()), "")
    if not re.match(r"^> \*\*Stage:\*\* [2-6] [A-Z]", first):
        problems.append("first line: the stage block, '> **Stage:** 2 Spec · ...'")
    else:
        if "**Working now:**" not in first:
            problems.append("stage block: no '**Working now:**' field (a name since a date, or none)")
        area = re.search(r"\*\*Area:\*\*\s*([^·]+?)\s*(?:·|$)", first)
        if not area or area.group(1) in {"Umbrella › Area", ""}:
            problems.append("stage block: '**Area:**' names the area page this spec changes")
    want = re.findall(r"^## (.+)$", t, re.M)
    have = re.findall(r"^## (.+)$", b, re.M)
    problems += pocock_gaps([w.strip() for w in want])
    for w in want:
        if not any(h.startswith(w) for h in have):
            problems.append(f"missing section: ## {w}")
    order = [w for h in have for w in want if h.startswith(w)]
    if order != [w for w in want if w in order]:
        problems.append("sections are out of the template's order")
    want3, _ = subsections(t)
    have3, changes = subsections(b)
    for w in want3:
        if w not in have3:
            problems.append(f"{CHANGES}: no '### {w}'")
            continue
        part = section(changes, 3, w) or ""
        for side in ("Today", "After"):
            if not re.search(rf"^- \*\*{side}:\*\*\s*\S", part, re.M):
                problems.append(f"{CHANGES} › {w}: '{side}' is empty (write 'No change.' or 'None, because ...')")
    stories = section(b, 2, "User Stories")
    if stories is not None and (not re.search(r"^\d+\. As an? ", stories, re.M)
                                or re.search(r"I want \.\.\.,? so that \.\.\.", stories)):
        problems.append("## User Stories: numbered 'As a <who>, I want <what>, so that <why>' lines, filled in")
    done = next((h for h in have if h.startswith("Done when")), None)
    if done and not re.search(r"^- \[ \] \S", section(b, 2, done) or "", re.M):
        problems.append("## Done when: at least one '- [ ] <check>' line")
    gates = next((h for h in have if h.startswith("Gates")), None)
    # "no decision check" is the rule. Any other use of the phrase still asks for one.
    gates_text = section(b, 2, gates) or "" if gates else ""
    asked = re.sub(r"\bno\s+decision[ -]check", "", gates_text, flags=re.I)
    if re.search(r"decision[ -]check", asked, re.I):
        problems.append("## Gates: no PR gets a decision check; a docs PR gets CI and a signed review, then the owner's yes")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="path to the docs repo's flow.toml")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("body"); c.add_argument("--root", default=".")
    c.add_argument("--template", help="the spec template, if not at paths.spec_template under --root")
    args = ap.parse_args(argv)
    conf = flowconf.load(args.config, args.root)
    tpath = Path(args.template) if args.template else Path(args.root) / conf["paths"]["spec_template"]
    if not tpath.is_file():
        print(f"error: no spec template at {tpath}; the docs repo provides it (paths.spec_template)")
        return 2
    problems = check(Path(args.body).read_text(encoding="utf-8"), tpath.read_text(encoding="utf-8"))
    for p in problems:
        print(f"- {p}")
    print("ok" if not problems else f"{len(problems)} problem{'s' if len(problems) > 1 else ''}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
