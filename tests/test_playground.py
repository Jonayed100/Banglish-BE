"""Tests for the online playground (the static playground/ folder) and the runner."""

import io
import json
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import build_playground  # noqa: E402
from be_lang import __version__  # noqa: E402
from be_lang.runner import MAX_OUTPUT, LimitedOutput, exec_request, syntax_check  # noqa: E402


class PlaygroundFiles(unittest.TestCase):
    def test_playground_is_up_to_date(self):
        # If this fails, run: python tools/build_playground.py
        out = io.StringIO()
        with redirect_stdout(out):
            code = build_playground.main(["--check"])
        self.assertEqual(code, 0, out.getvalue())

    def test_page_is_set_up_for_the_browser(self):
        page = build_playground.build()["index.html"]
        self.assertIn("<title>BE Playground</title>", page)
        self.assertIn('src="be-browser.js?v=', page)
        self.assertIn('"mode": "playground"', page)
        self.assertNotIn("/*BE_CONFIG*/", page)

    def test_engine_bundle_has_everything_the_worker_imports(self):
        files = json.loads(build_playground.build()["be-lang.json"])["files"]
        for name in ("__init__", "runner", "interpreter", "parser", "lexer", "builtins",
                     "values", "errors", "words", "nodes", "stepper"):
            self.assertIn("be_lang/%s.py" % name, files)

    def test_examples_skip_websites_and_windows(self):
        data = json.loads(build_playground.build()["be-data.json"])
        self.assertEqual(data["version"], __version__)
        self.assertTrue(data["examples"])
        for ex in data["examples"]:
            self.assertNotIn("janala", ex["code"])
            self.assertNotIn("website", ex["code"])
        self.assertIn("dekhao", data["words"]["keywords"])

    def test_browser_files_exist(self):
        for name in ("be-browser.js", "be-worker.js", "learn.html"):
            self.assertTrue(os.path.exists(os.path.join(ROOT, "playground", name)), name)


class Runner(unittest.TestCase):
    def test_run(self):
        r = exec_request({"code": 'dhoro n = jiggesh("Name? ")\ndekhao "Hi {n}"\n', "input": "Rahim"})
        self.assertIsNone(r["error"])
        self.assertEqual(r["output"], "Name? Rahim\nHi Rahim\n")

    def test_error(self):
        r = exec_request({"code": "dekhao x\n"})
        self.assertEqual(r["error"]["line"], 1)

    def test_syntax_check(self):
        self.assertIsNone(syntax_check('dekhao "ok"\n'))
        self.assertEqual(syntax_check('dekhao "open\n')["code"], "E03")

    def test_output_is_limited(self):
        out = LimitedOutput(10)
        out.write("12345")
        out.write("67890abc")
        out.write("more")
        self.assertEqual(out.getvalue(), "1234567890")
        self.assertTrue(out.cut)

    def test_long_output_is_cut(self):
        r = exec_request({"code": 'ghuro i = 1 theke 30000 {\n    dekhao "0123456789"\n}\n'})
        self.assertTrue(r["output"].endswith("\n... (output cut, too long)\n"))
        self.assertLessEqual(len(r["output"]), MAX_OUTPUT + 40)

    def test_exec_command_still_works(self):
        req = json.dumps({"code": "dekhao 1 + 1\n"})
        proc = subprocess.run([sys.executable, "-m", "be_lang", "_exec"], input=req,
                              capture_output=True, text=True, cwd=ROOT, timeout=60)
        self.assertEqual(json.loads(proc.stdout), {"output": "2\n", "error": None})


if __name__ == "__main__":
    unittest.main()
