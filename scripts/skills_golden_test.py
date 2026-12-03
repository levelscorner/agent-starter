"""Golden tests for the skills' helper scripts: a sample input goes in, the expected output must come out.

Each case is a folder tests/golden/<skill>/<case>/ holding:
  case.toml     script = "<skill>/<file>.py" (under skills/), args = [...]
  inputs        any files the args name (paths are relative to the case folder)
  expected.txt  the exact stdout, then "--- stderr" and stderr if any, then "exit: <code>"

Runs offline with the standard library (Python 3.11+); no model and no network.

  python3 scripts/skills_golden_test.py            # run every case
  python3 scripts/skills_golden_test.py log-talk   # only cases whose path contains this text
  python3 scripts/skills_golden_test.py --write    # create expected.txt for new cases only; review it before committing
"""
import difflib
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "tests" / "golden"


def run(case_dir):
    with (case_dir / "case.toml").open("rb") as f:
        case = tomllib.load(f)
    script = ROOT / "skills" / case["script"]
    proc = subprocess.run([sys.executable, "-I", str(script), *case["args"]], cwd=case_dir,
                          capture_output=True, text=True, timeout=60)
    out = proc.stdout
    if proc.stderr:
        out += "--- stderr\n" + proc.stderr
    return out + f"exit: {proc.returncode}\n"


def main(argv):
    write = "--write" in argv
    filters = [a for a in argv if not a.startswith("--")]
    cases = sorted(p.parent for p in CASES.glob("*/*/case.toml"))
    cases = [c for c in cases if not filters or any(f in str(c.relative_to(CASES)) for f in filters)]
    if not cases:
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
    print(f"golden: {len(cases) - failed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
