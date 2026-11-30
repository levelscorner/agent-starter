"""Tests for the skill pipeline. Run: python3 scripts/skill_pipeline_test.py"""
import hashlib
import os
import statistics
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import skill_index  # noqa: E402
import skill_pipeline as pipe  # noqa: E402

REPO = HERE.parent
CONFIG = REPO / "skill-pipeline.toml"
FIXTURES = REPO / "fixtures" / "skill-pipeline"
SKILLS = REPO / "skills"
KEYS = ("XAI_API_KEY", "ANTHROPIC_API_KEY", "SKILL_PIPELINE_API_URL", "SKILL_PIPELINE_API_KEY")


def skill_md(name, description, body="Body.\n", extra=""):
    return (
        f"---\nname: {name}\ndescription: {description}\n{extra}---\n"
        f"# {name}\n\n{body}"
    )


def triggers(positive, negative):
    lines = ["positive:"]
    lines += [f"  - {p}" for p in positive]
    lines += ["negative:"]
    lines += [f"  - {p}" for p in negative]
    return "\n".join(lines) + "\n"


class Env(unittest.TestCase):
    def setUp(self):
        self.saved = {key: os.environ.pop(key, None) for key in KEYS}

    def tearDown(self):
        for key, value in self.saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


class FixtureProof(Env):
    def test_fixtures_flag_money_length_and_a_near_duplicate(self):
        report, code = pipe.run(FIXTURES, SKILLS, pipe.load_config(CONFIG), None, False, None, None)
        self.assertIn("offline keyword check", report)
        self.assertIn("No API key is set.", report)
        self.assertIn("payment-review", report)
        self.assertIn("review: money (human review)", report)
        self.assertIn("long-handbook", report)
        self.assertIn("split: yes, body is over about 5k tokens", report)
        self.assertIn("skill-finder-copy", report)
        self.assertIn("find-skills", report)
        self.assertIn("Existing trigger tests: 14 ran, 0 failed", report)
        self.assertGreaterEqual(report.count("collides with"), 1)
        self.assertEqual(code, 1)
        for line in report.splitlines():
            if "when to use:" in line:
                text = line.split("when to use:", 1)[1].strip()
                self.assertLessEqual(len(text), 60)
        self.assertNotRegex(report.lower(), r"anthropic|openai|claude|grok|gpt-|x\.ai")

    def test_check_flag_exits_nonzero_and_a_plain_run_does_not(self):
        checked = subprocess.run(
            [sys.executable, str(HERE / "skill_pipeline.py"), "--root", str(FIXTURES),
             "--library", str(SKILLS), "--all", "--no-write", "--check"],
            capture_output=True, text=True, env=self._clean_env(),
        )
        plain = subprocess.run(
            [sys.executable, str(HERE / "skill_pipeline.py"), "--root", str(FIXTURES),
             "--library", str(SKILLS), "--all", "--no-write"],
            capture_output=True, text=True, env=self._clean_env(),
        )
        self.assertEqual(checked.returncode, 1)
        self.assertEqual(plain.returncode, 0)
        self.assertIn("human review", plain.stdout)

    def _clean_env(self):
        env = os.environ.copy()
        for key in KEYS:
            env.pop(key, None)
        return env


class IndexAndExcludes(Env):
    def test_a_second_run_keeps_the_index_and_leaves_skill_md_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_pair(root)
            config = pipe.load_config(CONFIG)
            pipe.run(root, root, config, None, True, None, None)
            first = (root / "index.json").read_text()
            before = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in root.glob("*/SKILL.md")}
            pipe.run(root, root, config, None, True, None, None)
            self.assertEqual(first, (root / "index.json").read_text())
            after = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in root.glob("*/SKILL.md")}
            self.assertEqual(before, after)
            self.assertEqual(len(config.areas), 20)

    def test_only_the_touched_area_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_pair(root)
            config = pipe.load_config(CONFIG)
            pipe.run(root, root, config, None, True, None, None)
            before_json = (root / "index.json").read_text()
            before_md = (root / "INDEX.md").read_text()
            skill = root / "long-handbook" / "SKILL.md"
            skill.write_text(skill.read_text().replace(
                "Handbook for filing",
                "Handbook for sorting filing",
            ))
            pipe.run(root, root, config, {"long-handbook"}, True, None, None)
            after_json = (root / "index.json").read_text()
            after_md = (root / "INDEX.md").read_text()
            self.assertNotEqual(before_json, after_json)
            for area in ("money", "discovery"):
                self.assertEqual(self._slice(before_json, area), self._slice(after_json, area))
            for title in ("Money", "Discovery"):
                self.assertEqual(self._section(before_md, title), self._section(after_md, title))
            self.assertNotEqual(self._section(before_md, "Docs"), self._section(after_md, "Docs"))

    def test_json_splice_keeps_braces_inside_strings(self):
        text = '{\n  "version": 1,\n  "areas": {\n    "docs": {\n      "title": "Docs",\n      "skills": []\n    }\n  }\n}\n'
        updated = skill_index.replace_area_json(text, "docs", {"title": "Docs", "skills": [
            {"name": "box", "when_to_use": 'keep {braces} and "quotes"'},
        ]})
        self.assertIn("keep {braces}", updated)
        parsed = __import__("json").loads(updated)
        self.assertEqual(parsed["areas"]["docs"]["skills"][0]["when_to_use"], 'keep {braces} and "quotes"')

    def test_name_and_source_excludes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._one(root / "payment-review", "payment-review", "Review an invoice payout and refund.")
            self._one(root / "plugin-skill", "plugin-skill", "Label a filing cabinet.", extra="plugin: example-plugin\n")
            self._one(root / "credited", "credited", "Label a records cabinet.")
            (root / "CREDITS.md").write_text("| Skill | Source |\n|---|---|\n| credited | https://example-plugin.example/credited |\n")
            config = pipe.load_config(CONFIG)
            config.exclude_names.add("payment-review")
            config.exclude_sources.append("example-plugin")
            report, code = pipe.run(root, root, config, None, False, None, None)
            self.assertIn("ignored payment-review by name", report)
            self.assertIn("ignored plugin-skill by source", report)
            self.assertIn("ignored credited by source", report)
            self.assertNotIn("when to use: payment review", report)
            self.assertEqual(code, 0)

    def _write_pair(self, root: Path):
        self._one(root / "payment-review", "payment-review", "Review a customer payment, invoice, payout, or refund before the money is sent.")
        self._one(root / "long-handbook", "long-handbook", "Handbook for filing cabinet labels, folder tabs, and archive box codes in a records room.")
        self._one(root / "skill-finder-copy", "skill-finder-copy", "Helps users discover and install agent skills when they ask how to find a skill.")

    def _one(self, folder: Path, name: str, description: str, extra: str = ""):
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(skill_md(name, description, extra=extra))
        (folder / "triggers.yaml").write_text(triggers(
            [f"Use {name} for the task now", f"Open {name} and continue", f"Run {name} on this job"],
            ["Do something unrelated here", "Another unrelated request"],
        ))

    def _slice(self, text: str, area_id: str) -> str:
        root = skill_index.skip_ws(text, 0)
        items, _end = skill_index.object_items(text, root)
        areas = next(start for key, start, _stop in items if key == "areas")
        inner, _end = skill_index.object_items(text, areas)
        for key, start, stop in inner:
            if key == area_id:
                return text[start:stop]
        raise AssertionError(area_id)

    def _section(self, text: str, title: str) -> str:
        lines = text.splitlines(keepends=True)
        start = next(i for i, line in enumerate(lines) if line.strip() == f"## {title}")
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
        return "".join(lines[start:end])


class TriggersAndAudit(Env):
    def test_trigger_counts_and_aliases_are_rejected(self):
        self.assertIn("3 to 5", pipe.trigger_count_error(["only"], ["no", "nope"]))
        self.assertEqual(pipe.trigger_count_error(["a", "b", "c"], ["d", "e"]), "")
        with self.assertRaises(ValueError):
            pipe.parse_triggers("positive:\n  - one\n  &anchor: bad\n")

    def test_audit_reports_drift_and_a_matching_file_does_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            IndexAndExcludes._one(self, root / "payment-review", "payment-review",
                                   "Review a customer payment, invoice, payout, or refund.")
            config = pipe.load_config(CONFIG)
            audit = root / "audit.json"
            report, code = pipe.run(root, root, config, None, False, None, audit)
            self.assertEqual(code, 0)
            self.assertIn("Drift: none", report)
            again, code = pipe.run(root, root, config, None, False, audit, None)
            self.assertEqual(code, 0, again)
            audit.write_text('{"skills": {}}\n')
            drifted, code = pipe.run(root, root, config, None, False, audit, None)
            self.assertEqual(code, 1)
            self.assertIn("Drift:", drifted)
            self.assertIn("trigger results changed", drifted)


class Speed(Env):
    def test_time_grows_about_linearly(self):
        config = pipe.load_config(CONFIG)
        medians = {}
        for count in (20, 40, 80):
            samples = []
            for _ in range(3):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    for i in range(count):
                        IndexAndExcludes._one(
                            self, root / f"sample-{i}", f"sample-{i}",
                            f"Sample {i} sorts widgets and labels drawers in room {i}.",
                        )
                    start = time.perf_counter()
                    pipe.run(root, root, config, None, False, None, None)
                    samples.append(time.perf_counter() - start)
            medians[count] = statistics.median(samples)
        print(
            f"speed median seconds: n=20 {medians[20]:.4f}, n=40 {medians[40]:.4f}, n=80 {medians[80]:.4f}",
            flush=True,
        )
        # Linear would be about 4x from 20 to 80. Quadratic would be about 16x.
        self.assertLess(medians[80], medians[20] * 10)


class RealSkills(Env):
    def test_library_passes_and_the_original_body_stays(self):
        long_path = FIXTURES / "long-handbook" / "SKILL.md"
        before = long_path.read_bytes()
        report, code = pipe.run(SKILLS, SKILLS, pipe.load_config(CONFIG), None, False, None, None)
        self.assertEqual(code, 0, report)
        self.assertEqual(long_path.read_bytes(), before)
        self.assertIn("Record the box code", before.decode())
        text = CONFIG.read_text()
        self.assertIn("exclude_names = []", text)
        self.assertIn("# exclude_names = [\"example-skill\"]", text)
        self.assertIn("# exclude_sources = [\"example-plugin\"]", text)


if __name__ == "__main__":
    unittest.main()
