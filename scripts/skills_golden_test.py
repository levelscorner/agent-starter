"""Golden tests for the skills' helper scripts: a sample input goes in, the expected output must come out.

Each case is a folder tests/golden/<skill>/<case>/ holding:
  case.toml     script = "<skill>/<file>.py" (under skills/), args = [...], and optionally origin = "<url>" or outside = true
  inputs        any files the args name (paths are relative to the case folder)
  expected.txt  the exact stdout, then "--- stderr" and stderr if any, then "exit: <code>"

With origin, the script runs in a fresh git repo whose origin remote is that URL ("" for a repo with no
origin), since chotu-flow's guard reads the remote of the folder it runs in; {case} in an arg is the case folder.
With outside = true, the script is copied outside the repo and run from there, while the case folder stays the
working directory, so an installed copy is tested against the repo it was pointed at.

A doc can show a case's text: a fenced block right after the line <!-- golden: <case>/<file> --> must equal
that file (for expected.txt, the stdout; a run that exits 0 is shown without its exit line, any other run
with it, so a reader sees it stop). Every case under tests/golden/house-rules/ is shown in
skills/chotu-flow/house-rules.md this way, so the plain rules and the skills write the same text.
A file that holds a ``` block of its own is shown in a longer fence (````), which ends at the same fence.

Our flow is a strict superset of Matt Pocock's skills (the owner's ruling, 1 Dec 2026): ours only adds.
tests/golden/pocock-1.3.1-parts.toml lists the output parts of each of his skills we wrap, in his order. Every
block in house-rules.md tagged <!-- pocock: <skill>/<shape> --> (a fenced block, or the lines up to a blank
line), and every sample the snapshot names, must hold each of his parts in his order; a shape no block shows
fails, and so does a "Where ours differs" line left in a skill.

Runs offline with the standard library (Python 3.11+); no model and no network.

  python3 scripts/skills_golden_test.py            # run every case
  python3 scripts/skills_golden_test.py log-talk   # only cases whose path contains this text
  python3 scripts/skills_golden_test.py --write    # create expected.txt for new cases only; review it before committing
"""
import datetime
import difflib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "tests" / "golden"
DOCS = [ROOT / "skills" / "chotu-flow" / "house-rules.md"]
SHOWN = "house-rules"  # every case in this folder must be shown in a doc
TAG = re.compile(r"^<!-- golden: (\S+) -->\n(`{3,})[^`\n]*\n(.*?)^\2$", re.M | re.S)
POCOCK = CASES / "pocock-1.3.1-parts.toml"  # his parts; CI has no plugin installed, so this copy is checked in
POCOCK_TAG = re.compile(r"^<!-- pocock: (\S+) -->$")


def execute(script, args, cwd):
    proc = subprocess.run([sys.executable, "-I", str(script), *args], cwd=cwd,
                          capture_output=True, text=True, timeout=60)
    out = proc.stdout
    if proc.stderr:
        out += "--- stderr\n" + proc.stderr
    return out + f"exit: {proc.returncode}\n"


def run(case_dir):
    with (case_dir / "case.toml").open("rb") as f:
        case = tomllib.load(f)
    script = ROOT / "skills" / case["script"]
    outside = None
    if case.get("outside"):
        # An installed copy sits outside the repo. The case's cwd stays inside it.
        outside = Path(tempfile.mkdtemp(prefix="skill-"))
        dest = outside / script.parent.name
        shutil.copytree(script.parent, dest)
        script = dest / script.name
    try:
        if "origin" not in case:
            return execute(script, case["args"], case_dir)
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}  # nothing points git elsewhere
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], env=env, check=True, capture_output=True)
            if case["origin"]:
                subprocess.run(["git", "-C", str(repo), "remote", "add", "origin", case["origin"]],
                               env=env, check=True, capture_output=True)
            return execute(script, [a.replace("{case}", str(case_dir)) for a in case["args"]], repo)
    finally:
        if outside:
            shutil.rmtree(outside, ignore_errors=True)


def doc_blocks():
    """(doc, target, block) for every fenced block tagged <!-- golden: <case>/<file> --> in DOCS."""
    out = []
    for doc in DOCS:
        if doc.is_file():
            for m in TAG.finditer(doc.read_text(encoding="utf-8")):
                out.append((doc.relative_to(ROOT).as_posix(), m.group(1), m.group(3)))
    return out


def check_block(target, block):
    """None when the block is the file's text; otherwise why not."""
    path = CASES / target
    if not path.is_file():
        return f"no file tests/golden/{target}"
    want = path.read_text(encoding="utf-8")
    if path.name == "expected.txt":
        if "--- stderr\n" in want:
            return "a doc shows a run's stdout, and this expected.txt has stderr"
        if want.endswith("exit: 0\n"):
            want = want[:-len("exit: 0\n")]  # a run that stops keeps its exit line
    if block == want:
        return None
    return "".join(difflib.unified_diff(want.splitlines(True), block.splitlines(True), target, "doc block"))


def check_docs(filters):
    """Each tagged block equals its file, and each case in SHOWN is shown; returns (checked, failed)."""
    blocks = doc_blocks()
    shown = {Path(t).parts[0] + "/" + Path(t).parts[1] for _, t, _ in blocks if len(Path(t).parts) > 2}
    checked = failed = 0
    for case in sorted(p.parent for p in (CASES / SHOWN).glob("*/case.toml")):
        name = case.relative_to(CASES).as_posix()
        if filters and not any(f in name for f in filters):
            continue
        checked += 1
        if name not in shown:
            failed += 1
            print(f"FAIL {name}: no doc shows it (tag a block <!-- golden: {name}/expected.txt --> in {DOCS[0].name})")
    for doc, target, block in blocks:
        if filters and not any(f in target for f in filters):
            continue
        checked += 1
        why = check_block(target, block)
        if why is None:
            print(f"PASS doc {doc} › {target}")
            continue
        failed += 1
        print(f"FAIL doc {doc} › {target}")
        print(why if why.endswith("\n") else why + "\n", end="")
    return checked, failed


def pocock_blocks(text):
    """(shape, block) for each block tagged <!-- pocock: <skill>/<shape> -->: a fenced block (a golden tag may
    sit between), or else the lines up to the next blank line, such as a table."""
    lines = text.splitlines(keepends=True)
    out = []
    for i, ln in enumerate(lines):
        m = POCOCK_TAG.match(ln.rstrip("\n"))
        if not m:
            continue
        j = i + 1
        if j < len(lines) and lines[j].startswith("<!-- golden: "):
            j += 1
        fence = re.match(r"^(`{3,})", lines[j]) if j < len(lines) else None
        if fence:
            end = next((k for k in range(j + 1, len(lines)) if lines[k].rstrip("\n") == fence.group(1)), len(lines))
            out.append((m.group(1), "".join(lines[j + 1:end])))
        else:
            end = next((k for k in range(j, len(lines)) if not lines[k].strip()), len(lines))
            out.append((m.group(1), "".join(lines[j:end])))
    return out


def part_pattern(part):
    want = part.get("line", part.get("text", ""))
    rx = (r"^[ \t]*" if "line" in part else "") + re.escape(want)
    return want, re.compile(rx, re.M | (re.I if part.get("nocase") else 0))


def missing_parts(text, parts):
    """Each of his parts that is missing from the text or out of his order; [] when all are there in order."""
    out, pos = [], 0
    for part in parts:
        want, rx = part_pattern(part)
        m = rx.search(text, pos)
        if m:
            pos = m.end()
        elif rx.search(text):
            out.append(f"'{want}' is out of his order")
        elif not part.get("optional"):
            out.append(f"no '{want}'")
    return out


def snapshot_problems(snap):
    """{<skill>/<shape>: shape} from the snapshot, and what is wrong with the snapshot itself."""
    shapes, problems = {}, []
    for skill in snap.get("skill", []):
        name = skill.get("name", "?")
        if not skill.get("shape"):
            if not skill.get("fixed_parts"):
                problems.append(f"{name}: no [[skill.shape]] and no fixed_parts note")
            if not str(skill.get("source", "")).startswith("skills/") or not isinstance(skill.get("read"), datetime.date):
                problems.append(f"{name}: a source path under skills/ and a read date")
        for shape in skill.get("shape", []):
            key = f"{name}/{shape.get('name', '?')}"
            shapes[key] = shape
            if not shape.get("parts"):
                problems.append(f"{key}: no parts")
            for part in shape.get("parts", []):
                source, read = part.get("source", shape.get("source", "")), part.get("read", shape.get("read"))
                if not str(source).startswith("skills/") or not isinstance(read, datetime.date):
                    problems.append(f"{key}: part '{part_pattern(part)[0]}' has no source path under skills/ or no read date")
    return shapes, problems


def check_pocock(filters):
    """Every shape keeps Pocock's parts in his order, and no skill says "Where ours differs"; (checked, failed)."""
    if filters and not any(f in "pocock" for f in filters):
        return 0, 0
    with POCOCK.open("rb") as f:
        shapes, problems = snapshot_problems(tomllib.load(f))
    checked = failed = 0
    for p in problems:
        checked, failed = checked + 1, failed + 1
        print(f"FAIL pocock snapshot: {p}")
    shown = set()
    for doc in DOCS:
        rel = doc.relative_to(ROOT).as_posix()
        for key, block in pocock_blocks(doc.read_text(encoding="utf-8")):
            checked += 1
            shown.add(key)
            why = [f"no shape {key} in {POCOCK.name}"] if key not in shapes else missing_parts(block, shapes[key]["parts"])
            failed += bool(why)
            print(f"{'FAIL' if why else 'PASS'} pocock {key} › {rel}" + "".join(f"\n  - {w}" for w in why))
    for key, shape in shapes.items():
        checked += 1
        if key not in shown:
            failed += 1
            print(f"FAIL pocock {key}: no block in {DOCS[0].name} shows it (tag one <!-- pocock: {key} -->)")
        for sample in shape.get("samples", []):
            checked += 1
            path = CASES / sample
            why = [f"no file tests/golden/{sample}"] if not path.is_file() else \
                missing_parts(path.read_text(encoding="utf-8"), shape["parts"])
            failed += bool(why)
            print(f"{'FAIL' if why else 'PASS'} pocock {key} › tests/golden/{sample}" + "".join(f"\n  - {w}" for w in why))
    for doc in sorted((ROOT / "skills").glob("*/SKILL.md")) + DOCS:
        checked += 1
        if "Where ours differs" in doc.read_text(encoding="utf-8"):
            failed += 1
            print(f"FAIL pocock {doc.relative_to(ROOT).as_posix()}: says \"Where ours differs\"; ours only adds, so say \"What ours adds\"")
    return checked, failed


def main(argv):
    write = "--write" in argv
    filters = [a for a in argv if not a.startswith("--")]
    cases = sorted(p.parent for p in CASES.glob("*/*/case.toml"))
    cases = [c for c in cases if not filters or any(f in str(c.relative_to(CASES)) for f in filters)]
    if not cases and not any(f in "pocock" for f in filters):
        print("golden: no cases found")
        return 1
    failed = 0
    for case_dir in cases:
        name = case_dir.relative_to(CASES)
        got = run(case_dir)
        expected_file = case_dir / "expected.txt"
        if not expected_file.exists():
            if write:
                expected_file.write_text(got, encoding="utf-8")
                print(f"WROTE {name} (review it)")
                continue
            print(f"FAIL {name}: no expected.txt (run with --write, then review it)")
            failed += 1
            continue
        want = expected_file.read_text(encoding="utf-8")
        if got == want:
            print(f"PASS {name}")
            continue
        failed += 1
        print(f"FAIL {name}")
        sys.stdout.writelines(difflib.unified_diff(want.splitlines(True), got.splitlines(True), "expected", "got"))
    doc_checked, doc_failed = check_docs(filters)
    pocock_checked, pocock_failed = check_pocock(filters)
    total, failed = len(cases) + doc_checked + pocock_checked, failed + doc_failed + pocock_failed
    print(f"golden: {total - failed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
