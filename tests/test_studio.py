"""Tests for BE Studio and the Playground server."""

import json
import os
import shutil
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from be_lang.studio import serve  # noqa: E402


class Base(unittest.TestCase):
    mode = "studio"

    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.mkdtemp()
        os.makedirs(os.path.join(cls.folder, "sub"))
        with open(os.path.join(cls.folder, "hello.be"), "w") as f:
            f.write('dekhao "hi"\n')
        with open(os.path.join(cls.folder, "data.txt"), "w") as f:
            f.write("file text")
        cls.studio, cls.server = serve(cls.mode, cls.folder, "127.0.0.1", 0)
        cls.url = "http://127.0.0.1:%d" % cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        shutil.rmtree(cls.folder, ignore_errors=True)

    def get(self, path):
        try:
            with urllib.request.urlopen(self.url + path, timeout=20) as r:
                return r.status, r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()

    def post(self, path, data, token=True):
        headers = {"Content-Type": "application/json"}
        if token:
            headers["X-BE-Token"] = self.studio.token
        req = urllib.request.Request(self.url + path, json.dumps(data).encode(), headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())


class StudioTests(Base):
    def test_page_and_tree(self):
        status, page = self.get("/")
        self.assertEqual(status, 200)
        self.assertIn('"mode": "studio"', page)
        status, body = self.get("/api/tree")
        paths = [i["path"] for i in json.loads(body)["items"]]
        self.assertEqual(paths[0], "sub")           # folders first
        self.assertIn("hello.be", paths)

    def test_open_save(self):
        status, body = self.get("/api/file?path=hello.be")
        self.assertEqual(json.loads(body)["content"], 'dekhao "hi"\n')
        self.assertEqual(self.post("/api/file", {"path": "sub/new.be", "content": "dekhao 2"})[0], 200)
        with open(os.path.join(self.folder, "sub", "new.be")) as f:
            self.assertEqual(f.read(), "dekhao 2")

    def test_outside_folder_is_refused(self):
        status, _ = self.get("/api/file?path=../../etc/passwd")
        self.assertEqual(status, 400)
        status, _ = self.post("/api/file", {"path": "../evil.be", "content": "x"})
        self.assertEqual(status, 400)

    def test_token_needed(self):
        status, _ = self.post("/api/run", {"code": "dekhao 1"}, token=False)
        self.assertEqual(status, 403)

    def test_run_with_input_and_files(self):
        code = 'dhoro n = jiggesh("N? ")\ndekhao n * 2\ndekhao file_porho("data.txt")'
        status, r = self.post("/api/run", {"code": code, "input": "21", "path": "hello.be"})
        self.assertIsNone(r["error"])
        self.assertEqual(r["output"], "N? 21\n42\nfile text\n")

    def test_run_error_and_step(self):
        status, r = self.post("/api/run", {"code": "dhoro x = 1\ndekhao x / 0"})
        self.assertEqual(r["error"]["line"], 2)
        self.assertEqual(r["error"]["code"], "E13")
        status, r = self.post("/api/run", {"code": "dhoro x = 1\nx = x + 1", "step": True})
        self.assertIn("x = 2", r["output"])

    def test_syntax_check(self):
        status, r = self.post("/api/check", {"code": "jodi x = 1 { }"})
        self.assertEqual(r["error"]["code"], "E18")
        status, r = self.post("/api/check", {"code": "dekhao 1"})
        self.assertIsNone(r["error"])

    def test_website_is_blocked_inside_studio(self):
        status, r = self.post("/api/run", {"code": "dhoro s = website()\ns.chalao(8765)"})
        self.assertIn("terminal", r["error"]["message"])


class PlaygroundTests(Base):
    mode = "playground"

    def test_files_are_off(self):
        status, _ = self.get("/api/tree")
        self.assertEqual(status, 404)
        status, r = self.post("/api/run", {"code": 'dekhao file_porho("/etc/passwd")'})
        self.assertIn("turned off", r["error"]["message"])
        status, r = self.post("/api/run", {"code": 'anao "x.be"'})
        self.assertIn("turned off", r["error"]["message"])

    def test_examples_and_run(self):
        status, body = self.get("/api/examples")
        names = [e["name"] for e in json.loads(body)["examples"]]
        self.assertIn("07_fizzbuzz.be", names)
        self.assertNotIn("12_website.be", names)
        status, r = self.post("/api/run", {"code": "ghuro i = 1 theke 3 { dekhao i }"})
        self.assertEqual(r["output"], "1\n2\n3\n")


if __name__ == "__main__":
    unittest.main()
