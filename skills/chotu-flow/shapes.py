"""Checks a text against the plain-rule shape of one of the six Matt Pocock skills the flow uses (owner, 30 Nov 2026).

Each shape is written out in house-rules.md with a filled example. A text a skill wrote and a text an agent wrote
by hand are held to the same rules, so either one passes or both fail. Each shape keeps every heading and fixed line
of Pocock's skill, in his order, and ours only adds (the owner's ruling, 1 Dec 2026).

  python3 shapes.py check to-questionnaire form.md    # a question for the owner: one decision, one form
  python3 shapes.py check chief-of-staff brief.md     # a coordinating session's brief to a subagent
  python3 shapes.py check research research/2026-11-30-<slug>.md
  python3 shapes.py check pr body.md                  # a short, plain PR body
  python3 shapes.py check code-review review.md       # the light Claude review on a code PR
  python3 shapes.py check wait-what re-explain.md     # the re-explanation when a message did not land

Prints ok, or one line per problem and exits 1. Standard library only, Python 3.11+.
"""
import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ beside a synced skill

LINK = re.compile(r"\[([^\]]*)\]\([^)\s]*\)")
BARE = re.compile(r"(?<![\w/\[])#\d+\b|\bPR #?\d+\b|\b(?:RUL|ADR)-\d+\b|\bR\d+\b")
LINKISH = re.compile(r"^(https?://\S+|`[^`]+`|\[[^\]]+\]\(https?://[^)]+\))$")
SECRET = re.compile(r"(?i)\b(password|passwd|secret|token|api[_-]?key)\b\s*[:=]\s*\S{6,}|-----BEGIN [A-Z ]*PRIVATE KEY")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
DATE = r"\d{4}-\d{2}-\d{2}"


# ---------- shared rules ----------

def sections(text):
    """{heading: [lines]} for each '## ' heading, in the order they appear."""
    out, cur = {}, None
    for ln in text.splitlines():
        if ln.startswith("## "):
            cur = ln[3:].strip()
            out[cur] = []
        elif cur is not None:
            out[cur].append(ln)
    return out


def need_sections(secs, names):
    problems = [f"missing section: ## {n}" for n in names if n not in secs]
    if not problems and [n for n in secs if n in names] != names:
        problems.append("sections out of order: " + ", ".join(f"## {n}" for n in names))
    return problems


def filled(lines):
    return [ln for ln in lines if ln.strip()]


def bare_numbers(lines):
    """A number the owner reads with no name: '#41', 'PR 44', 'RUL-08'. Inside a link it is fine."""
    return [f"line {n}: '{m.group(0)}' is a bare number; name the thing, with the number only in a link after it"
            for n, ln in enumerate(lines, 1) for m in BARE.finditer(LINK.sub("", ln))]


def no_secrets(lines):
    out = []
    for n, ln in enumerate(lines, 1):
        if SECRET.search(ln):
            out.append(f"line {n}: looks like a secret; remove it")
        if any("noreply" not in a for a in EMAIL.findall(ln)):
            out.append(f"line {n}: an email address is personal data; remove it")
    return out


def most_lines(lines, most, why):
    n = len("\n".join(lines).strip().splitlines())
    return [f"{n} lines (most {most}): {why}"] if n > most else []


# ---------- to-questionnaire ----------

FROM = re.compile(r"^\*\*From:\*\* .+ \([^()]+\), \*\*To:\*\* .+, \*\*How your answers will be used:\*\* .+ · "
                  r"\*\*Issue:\*\* \[[^\]]+\]\(https?://\S+\) · \*\*Waits on it:\*\* \S")
# Pocock's questionnaire sections, in his order; "The question" fills his one theme heading.
FORM_SECTIONS = ["Context", "How to answer", "The question", "Anything else?"]


def question_part(lines):
    out = []
    questions = [ln for ln in lines if ln.startswith("### ")]
    if len(questions) != 1:
        out.append(f"## The question: one question, not {len(questions)}")
    out += [f"{q}: end the question with '?'" for q in questions if not q.rstrip().endswith("?")]
    options = [ln for ln in lines if re.match(r"^\d+\. \*\*[^*]+\*\*", ln)]
    if not 2 <= len(options) <= 4:
        out.append("## The question: 2 to 4 numbered options, '1. **<option>**: <what follows>'")
    if sum("(recommended)" in o for o in options) != 1:
        out.append("## The question: mark exactly one option '(recommended)'")
    if not any(re.match(r"^> \*\*Answer:\*\*", ln) for ln in lines):
        out.append("## The question: end with Pocock's answer stub, '> **Answer:**'")
    return out


def check_questionnaire(text, path):
    lines = text.splitlines()
    out = []
    if not re.match(r"^# Question for the owner: \S", lines[0] if lines else ""):
        out.append("first line: '# Question for the owner: <the decision in a few words>'")
    if not any(re.match(r"^\*\*Purpose:\*\* \S", ln) for ln in lines):
        out.append("no '**Purpose:** <why it is asked, and the decision that rides on it>' line")
    if not any(FROM.match(ln) for ln in lines):
        out.append("no '**From:** <agent> (<session>), **To:** the owner, **How your answers will be used:** <where> · "
                   "**Issue:** <link> · **Waits on it:** <what waits on the answer>' line")
    secs = sections(text)
    out += need_sections(secs, FORM_SECTIONS)
    if "Context" in secs and not 1 <= len(filled(secs["Context"])) <= 3:
        out.append("## Context: one to three lines")
    out += [f"## {n}: say something" for n in ("How to answer", "Anything else?") if n in secs and not filled(secs[n])]
    if "The question" in secs:
        out += question_part(secs["The question"])
    return out + bare_numbers(lines) + most_lines(lines, 30, "one decision, one form")


# ---------- chief-of-staff ----------

LABELS = ["Goal", "Task", "Where", "Read first", "Rules", "Done when", "Report"]


def check_brief(text, path):
    lines = text.strip().splitlines()
    at = {}
    for i, ln in enumerate(lines):
        m = re.match(r"^(Goal|Task|Where|Read first|Rules|Done when|Report):(.*)$", ln)
        if m and m.group(1) not in at:
            at[m.group(1)] = (i, m.group(2).strip())
    out = [f"no '{name}:' line" for name in LABELS if name not in at]
    if [n for n in LABELS if n in at] != sorted(at, key=lambda n: at[n][0]):
        out.append("labels out of order; the order is " + ", ".join(LABELS))
    out += [f"'{n}:' is empty" for n, (_, val) in at.items() if n != "Read first" and not val]
    if "Read first" in at:
        start = at["Read first"][0] + 1
        items = []
        for ln in lines[start:]:
            if not ln.startswith("- "):
                break
            items.append(ln[2:].strip())
        if not items:
            out.append("'Read first:' lists no link or path")
        out += [f"Read first item is not a link or path: {it[:50]}" for it in items if not LINKISH.match(it)]
    return out + no_secrets(lines) + most_lines(lines, 25, "point to what the agent reads; do not paste it")


# ---------- research ----------

def research_header(text):
    if not text.startswith("---\n") or "\n---" not in text[4:]:
        return ["no header: '---', type: Research, title, description, date, '---'"], text
    end = text.index("\n---", 4)
    keys = dict(re.findall(r"^(\w+):\s*(.*)$", text[4:end], re.M))
    out = [] if keys.get("type", "").strip("\"'") == "Research" else ["header: 'type: Research'"]
    out += [f"header: no '{k}:'" for k in ("title", "description") if not keys.get(k)]
    if not re.fullmatch(DATE, keys.get("date", "").strip("\"'")):
        out.append("header: 'date: <YYYY-MM-DD>'")
    return out, text[end + 4:]


def finding_problems(n, item):
    m = re.search(r"\((research|measured|seen): (.+)\)\s*$", item)
    if not m:
        return [f"## Findings {n}: end with '(research, measured or seen: <source>, <dates>)'"]
    label, source = m.groups()
    if label == "research":
        dated = re.search(rf"\b(updated|published) {DATE}|\bno date shown\b", source)
        if "](https://" not in source or not dated or not re.search(rf"\bread {DATE}", source):
            return [f"## Findings {n}: a research source is a link, its date (updated <date>, published <date> "
                    "or no date shown) and read <date>"]
    elif not re.search(DATE, source):
        return [f"## Findings {n}: give the date it was {label}"]
    return []


def check_research(text, path):
    out = [] if re.fullmatch(rf"{DATE}-[a-z0-9]+(?:-[a-z0-9]+)*\.md", path.name) else \
        ["file name: research/<YYYY-MM-DD>-<slug>.md"]
    problems, body = research_header(text)
    out += problems
    if not re.search(r"^# \S", body, re.M):
        out.append("no '# <title>' heading")
    if not re.search(r"^\*\*Question:\*\* \S", body, re.M):
        out.append("no '**Question:** <the question>' line")
    if not re.search(r"^\*\*Answer:\*\* \S", body, re.M):
        out.append("no '**Answer:** <the answer and the pick, in one line>' line")
    secs = sections(body)
    out += need_sections(secs, ["Findings", "Options", "Pick", "Not checked"])
    items = [re.sub(r"^\d+\. ", "", ln) for ln in secs.get("Findings", []) if re.match(r"^\d+\. ", ln)]
    if "Findings" in secs and not items:
        out.append("## Findings: no numbered finding")
    for n, item in enumerate(items, 1):
        out += finding_problems(n, item)
    if "Options" in secs and not 2 <= len([ln for ln in secs["Options"] if ln.startswith("|")]) - 2 <= 3:
        out.append("## Options: 2 or 3 options in a table (| Option | For | Against |)")
    if "Pick" in secs and not filled(secs["Pick"]):
        out.append("## Pick: the pick and why")
    if "Not checked" in secs and not any(ln.startswith("- ") for ln in secs["Not checked"]):
        out.append("## Not checked: a '- ' line per source that failed or was left out, or '- none'")
    return out


# ---------- pr ----------

def pr_sections(secs):
    out = []
    if "Summary" in secs and not any(ln.startswith("```") for ln in secs["Summary"]):
        out.append("## Summary: the smallest picture in a fenced block (a diff sketch, a call tree or a file tree)")
    ev = secs.get("Evidence")
    if ev is not None and not (any(re.match(r"^- \*\*Before:\*\* \S", ln) for ln in ev)
                               and any(re.match(r"^(- |\s+)\*\*After:\*\* \S", ln) for ln in ev)):
        out.append("## Evidence: '- **Before:** <run or output>', then '  **After:** <run or output>' under it")
    danger = secs.get("Merge Danger")
    if danger is not None and not (any(re.match(r"^\*\*Door:\*\* (one-way|two-way)\.?$", ln) for ln in danger)
                                   and any(re.match(r"^\*\*Blast Radius:\*\* [\w-]+\.?$", ln) for ln in danger)):
        out.append("## Merge Danger: '**Door:** <one-way or two-way>', then '**Blast Radius:** <one word>', each on its own line")
    return out


def check_pr(text, path):
    lines = text.splitlines()
    out = []
    if not re.match(r"^\*\*What:\*\* \S", lines[0] if lines else ""):
        out.append("first line: '**What:** <what changed, one plain line>'")
    if not re.match(r"^\*\*Why:\*\* \S", lines[1] if len(lines) > 1 else ""):
        out.append("second line: '**Why:** <why, one plain line>'")
    if not re.search(r"\b(Closes|Fixes|Part of) (#\d+|https://github\.com/[\w.-]+/[\w.-]+/issues/\d+)", text):
        out.append("no issue link: 'Closes #<n>' or 'Part of #<n>'")
    secs = sections(text)
    out += need_sections(secs, ["Summary", "Evidence", "Merge Danger"]) + pr_sections(secs)  # Pocock's, in his order
    if not re.search(r"^(areas|invalidates): \S", text, re.M):
        out.append("no 'areas: <umbrella>/<area> (<sections>)', 'areas: none' or 'invalidates: <docs>' line")
    out += [f"line {n}: no agent authorship lines (Co-Authored-By, Generated with)"
            for n, ln in enumerate(lines, 1) if re.search(r"(?i)^co-authored-by:|generated with", ln)]
    head = text.split("\n## Definition of done", 1)[0].strip().splitlines()
    if len(head) > 30:
        out.append(f"{len(head)} lines before the definition of done (most 30): keep it short, link the plan for depth")
    return out


# ---------- code-review ----------

def check_review(text, path):
    lines = text.strip().splitlines()
    out = []
    if not re.match(r"^Reviewer: [^·]*Claude[^·]* · head [0-9a-f]{40}$", lines[0] if lines else ""):
        out.append("first line: 'Reviewer: <Claude agent> (<session>) · head <full 40-character sha>'")
    secs = sections(text)
    out += need_sections(secs, ["Standards", "Spec"])
    out += [f"## {n}: one '- ' line per finding, or '- none: <why>'"
            for n in ("Standards", "Spec") if n in secs and not any(ln.startswith("- ") for ln in secs[n])]
    if not re.search(r"^\*\*Summary:\*\* \S", text, re.M):
        out.append("no '**Summary:** <findings per axis, and the worst in each>' line")
    if not re.fullmatch(r"\*\*Decision:\*\* (approve|changes)", lines[-1].strip() if lines else ""):
        out.append("last line: '**Decision:** approve' or '**Decision:** changes', with nothing after it")
    return out


# ---------- wait-what ----------

PARTS = ["In one line", "Where we are", "Example", "What I need from you"]


def long_sentences(lines, most=20):
    out = []
    for n, ln in enumerate(lines, 1):
        plain = re.sub(r"^(- )?(\*\*[^*]+:\*\*|Before:|After:)\s*", "", LINK.sub(r"\1", ln))
        for sentence in re.split(r"(?<=[.!?])\s+", plain.strip()):
            if len(sentence.split()) > most:
                out.append(f"line {n}: a sentence of {len(sentence.split())} words (most {most}): split it")
    return out


def check_reexplain(text, path):
    lines = text.strip().splitlines()
    at = {}
    for i, ln in enumerate(lines):
        m = re.match(r"^\*\*(In one line|Where we are|Example|What I need from you):\*\*(.*)$", ln)
        if m:
            at.setdefault(m.group(1), (i, m.group(2).strip()))
    out = [f"no '**{p}:**' part" for p in PARTS if p not in at]
    if [p for p in PARTS if p in at] != sorted(at, key=lambda p: at[p][0]):
        out.append("parts out of order: " + ", ".join(PARTS))
    out += [f"'**{p}:**' is empty" for p, (_, val) in at.items() if p != "Example" and not val]
    if "Example" in at:
        rest = lines[at["Example"][0] + 1:at["Example"][0] + 3]
        if len(rest) < 2 or not re.match(r"^- Before: \S", rest[0]) or not re.match(r"^- After: \S", rest[1]):
            out.append("'**Example:**' is followed by '- Before: <a real case>' and '- After: <the same case now>'")
    return out + long_sentences(lines) + bare_numbers(lines) + most_lines(lines, 12, "say less; link the rest")


CHECKS = {"to-questionnaire": check_questionnaire, "chief-of-staff": check_brief, "research": check_research,
          "pr": check_pr, "code-review": check_review, "wait-what": check_reexplain}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("skill", choices=list(CHECKS))
    c.add_argument("file")
    args = ap.parse_args(argv)
    path = Path(args.file)
    problems = CHECKS[args.skill](path.read_text(encoding="utf-8"), path)
    if not problems:
        print("ok")
        return 0
    for p in problems:
        print(f"- {p}")
    print(f"{len(problems)} problem{'s' if len(problems) > 1 else ''}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
