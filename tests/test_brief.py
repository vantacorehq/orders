"""Regression tests for the engineering brief validator."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

import brief

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "brief.py"


class ParseTextTests(unittest.TestCase):
    def test_parses_all_required_fields(self):
        parsed = brief.parse_text(
            "title: WAL recovery review\nlanguage: Rust\n"
            "deadline: 2026-12-20\nbudget: Discuss\n"
        )
        self.assertEqual(parsed, {
            "title": "WAL recovery review",
            "language": "Rust",
            "deadline": "2026-12-20",
            "budget": "Discuss",
        })

    def test_accepts_utf8_bom(self):
        parsed = brief.parse_text(
            "\ufefftitle: Parser review\nlanguage: Python\n"
            "deadline: Friday\nbudget: 500 USD\n"
        )
        self.assertEqual(parsed["title"], "Parser review")

    def test_rejects_duplicate_fields(self):
        with self.assertRaisesRegex(ValueError, "duplicate field: title"):
            brief.parse_text(
                "title: first\ntitle: second\nlanguage: Rust\n"
                "deadline: Friday\nbudget: 10\n"
            )

    def test_rejects_unknown_fields(self):
        with self.assertRaisesRegex(ValueError, "unknown field: budegt"):
            brief.parse_text(
                "title: A\nlanguage: Rust\ndeadline: Friday\n"
                "budget: 10\nbudegt: 20\n"
            )

    def test_rejects_malformed_lines(self):
        with self.assertRaisesRegex(ValueError, "line 1"):
            brief.parse_text("title WAL recovery\n")

    def test_deterministic_adversarial_text_inputs_never_escape_parser_contract(self):
        import random
        rng = random.Random(0x0B5E55)
        alphabet = "abcXYZ0123 :#\\t\\r\\n_-/\\\\é雪"
        for _ in range(2_000):
            candidate = "".join(rng.choice(alphabet) for _ in range(rng.randrange(0, 512)))
            try:
                fields = brief.parse_text(candidate)
            except ValueError:
                continue
            self.assertTrue(set(brief.REQUIRED_FIELDS).issubset(fields))
            self.assertTrue(all(isinstance(value, str) for value in fields.values()))

    def test_enforces_utf8_byte_limit(self):
        with self.assertRaisesRegex(ValueError, "65536-byte limit"):
            brief.parse_text("é" * 32769)


    def test_parses_optional_intake_context_without_making_it_required(self):
        parsed = brief.parse_text(
            "title: WAL recovery review\nlanguage: Rust\ndeadline: Friday\n"
            "budget: Discuss\nproblem: Recovery loses committed records\n"
            "outcome: Preserve the durable prefix\n"
            "acceptance: Reopen recovers every acknowledged record\n"
        )
        self.assertEqual(parsed["problem"], "Recovery loses committed records")
        self.assertEqual(parsed["outcome"], "Preserve the durable prefix")
        self.assertEqual(parsed["acceptance"], "Reopen recovers every acknowledged record")
        self.assertEqual(brief.missing_fields(parsed), [])
        self.assertNotIn("environment", parsed)


class FieldValidationTests(unittest.TestCase):
    def test_missing_fields_are_reported_in_stable_order(self):
        self.assertEqual(
            brief.missing_fields({"title": "x", "language": "", "budget": ""}),
            ["language", "deadline", "budget"],
        )

    def test_flag_parser_rejects_duplicate_options(self):
        with self.assertRaisesRegex(SystemExit, "duplicate field: title"):
            brief._from_flags([
                "--title", "first", "--title", "second",
                "--language", "Rust", "--deadline", "Friday", "--budget", "10",
            ])


class CliTests(unittest.TestCase):
    def run_cli(self, *args, input_text=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            input=input_text,
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=ROOT,
            timeout=10,
        )

    def test_json_success_is_machine_readable(self):
        result = self.run_cli(
            "--json", "--title", "WAL review", "--language", "Rust",
            "--deadline", "2026-12-20", "--budget", "Discuss",
        )
        payload = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["fields"]["language"], "Rust")

    def test_duplicate_json_option_still_returns_json_error(self):
        result = self.run_cli(
            "--json", "--json", "--title", "WAL review",
        )
        payload = json.loads(result.stdout)
        self.assertEqual(result.returncode, 2)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["error"], "duplicate --json option")

    def test_json_incomplete_stdin_returns_exit_code_two(self):
        result = self.run_cli(
            "--json",
            input_text="title: WAL review\nlanguage: Rust\ndeadline: Friday\n",
        )
        payload = json.loads(result.stdout)
        self.assertEqual(result.returncode, 2)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["missing"], ["budget"])

    def test_help_is_successful(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("usage:", result.stdout)
        for field in ("--problem", "--outcome", "--environment", "--constraints", "--acceptance", "--verification"):
            self.assertIn(field, result.stdout)
        self.assertIn("stdin", result.stdout)

    def test_optional_context_flags_are_preserved_in_json(self):
        result = self.run_cli(
            "--json", "--title", "WAL review", "--language", "Rust",
            "--deadline", "Friday", "--budget", "Discuss",
            "--problem", "Recovery loses acknowledged records",
            "--acceptance", "All acknowledged records survive reopen",
        )
        payload = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(payload["fields"]["problem"], "Recovery loses acknowledged records")
        self.assertEqual(payload["fields"]["acceptance"], "All acknowledged records survive reopen")


if __name__ == "__main__":
    unittest.main()
