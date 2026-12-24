import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from check_handoff import COMMON, LIMIT, SCENARIOS, main, parse, template, validate

HERE = Path(__file__).parent


class SchemaTests(unittest.TestCase):
    def test_all_eight_templates_incomplete(self):
        self.assertEqual(len(SCENARIOS), 8)
        for name, keys in SCENARIOS.items():
            with self.subTest(name=name):
                self.assertEqual(validate(template(name)), [(k, "unknown") for k in COMMON + keys])
                self.assertEqual(len(set(COMMON + keys)), len(COMMON + keys))

    def test_all_eight_filled(self):
        for name in SCENARIOS:
            with self.subTest(name=name):
                record = template(name)
                for item in record["items"].values():
                    item.update(status="recorded", note="Synthetic record-completeness fixture only.")
                self.assertEqual(validate(record), [])

    def test_mixed_statuses(self):
        record = template("ollama-text")
        record["items"]["exact-local-tag"].update(status="missing", note="Not selected")
        record["items"]["serving-host"].update(status="recorded", note="Synthetic note")
        result = validate(record)
        self.assertIn(("exact-local-tag", "missing"), result)
        self.assertNotIn(("serving-host", "recorded"), result)

    def test_no_duplicate_json_keys(self):
        with self.assertRaises(ValueError):
            parse(b'{"scenario":"one","scenario":"two"}')
        with self.assertRaises(ValueError):
            parse(b'{"items":{"a":1,"a":2}}')

    def test_no_nonstandard_constants(self):
        for v in ("NaN", "Infinity", "-Infinity"):
            with self.assertRaises(ValueError):
                parse(v.encode())

    def test_max_input_size(self):
        with self.assertRaises(ValueError):
            parse(b" " * (LIMIT + 1))

    def test_malformed_utf8(self):
        with self.assertRaises(UnicodeError):
            parse(b"\xff")

    def test_unknown_scenario(self):
        for s in ("unknown", None, [], 1, True):
            with self.assertRaises(ValueError):
                template(s)

    def test_missing_or_extra_item(self):
        rec = template("ollama-text")
        del rec["items"]["exact-local-tag"]
        with self.assertRaises(ValueError):
            validate(rec)
        rec = template("ollama-text")
        rec["items"]["extra"] = {"status":"recorded","note":"synthetic"}
        with self.assertRaises(ValueError):
            validate(rec)

    def test_extra_top_level_key(self):
        rec = template("hf-folder")
        rec["offline_verified"] = True
        with self.assertRaises(ValueError):
            validate(rec)

    def test_bad_states(self):
        for status in ("pass", "done", True, [], None):
            rec = template("ollama-text")
            rec["items"]["exact-local-tag"]["status"] = status
            with self.assertRaises(ValueError):
                validate(rec)

    def test_recorded_note_whitespace(self):
        for note in ("", " ", "\n\t"):
            rec = template("hf-folder")
            rec["items"]["repository-revision"].update(status="recorded", note=note)
            with self.assertRaises(ValueError):
                validate(rec)

    def test_control_and_invalid_note(self):
        for note in ("\x1b", "\u202e", "\ud800", "\x85", "x"*2001, None, 1, []):
            rec = template("hf-folder")
            rec["items"]["repository-revision"]["note"] = note
            with self.assertRaises(ValueError):
                validate(rec)

    def test_unicode_note(self):
        rec = template("piper-voice")
        rec["items"]["voice-terms"].update(status="recorded", note="Português 日本語 العربية 🎵")
        self.assertNotIn(("voice-terms", "recorded"), validate(rec))

    def test_cli_invalid_argument(self):
        self.assertEqual(main(["--bad"]), 1)

    def test_cli_example(self):
        proc = subprocess.run([sys.executable,"-B",str(HERE/"check_handoff.py"),str(HERE/"examples/ollama-text.json")],
                              capture_output=True,text=True,timeout=5)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("exact-local-tag: missing", proc.stdout)
        self.assertIn("No files, runtime, evidence authenticity or network isolation verified.", proc.stdout)

    def test_cli_list_and_template(self):
        for args in (["--list"],["--template","piper-voice"]):
            proc = subprocess.run([sys.executable,"-B",str(HERE/"check_handoff.py"),*args],
                                  capture_output=True,text=True,timeout=5)
            self.assertEqual(proc.returncode, 0)
            if args[0] == "--template":
                self.assertEqual(json.loads(proc.stdout),template("piper-voice"))
            else:
                self.assertEqual(proc.stdout.splitlines(),list(SCENARIOS))

    def test_cli_bad_file(self):
        proc = subprocess.run([sys.executable,"-B",str(HERE/"check_handoff.py"),str(HERE/"missing.json")],
                              capture_output=True,text=True,timeout=5)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Invalid handoff record",proc.stderr)


if __name__ == "__main__":
    unittest.main()
