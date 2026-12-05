"""Tests for be pkg and the BE Package Hub (a real hub runs on a free port)."""

import io
import json
import os
import sys
import tempfile
import threading
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from be_lang import pkgcli  # noqa: E402
from be_lang.hub import serve  # noqa: E402
from be_lang.interpreter import Interpreter  # noqa: E402
from be_lang.packages import (PackageError, satisfies, best_version, extract,  # noqa: E402
                              inspect_archive, pack)


class VersionTests(unittest.TestCase):
    def test_rules(self):
        self.assertTrue(satisfies("1.4.0", "^1.2.0"))
        self.assertFalse(satisfies("2.0.0", "^1.2.0"))
        self.assertTrue(satisfies("0.2.5", "^0.2.1"))
        self.assertFalse(satisfies("0.3.0", "^0.2.1"))
        self.assertTrue(satisfies("1.2.9", "~1.2.0"))
        self.assertFalse(satisfies("1.3.0", "~1.2.0"))
        self.assertTrue(satisfies("3.0.0", ">=2.0.0"))
        self.assertTrue(satisfies("1.0.0", "*"))
        self.assertEqual(best_version(["1.0.0", "1.10.0", "1.9.0", "2.0.0"], "^1.0.0"), "1.10.0")
        with self.assertRaises(PackageError):
            satisfies("1.0", "*")

    def test_unsafe_archive_is_refused(self):
        import tarfile
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tar:
            data = b"x"
            info = tarfile.TarInfo("../evil.be")
            info.size = 1
            tar.addfile(info, io.BytesIO(data))
        with self.assertRaises(PackageError):
            inspect_archive(buf.getvalue())
        with self.assertRaises(PackageError):
            extract(buf.getvalue(), tempfile.mkdtemp())


class HubTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.server = serve(0, os.path.join(cls.tmp, "data"), quiet=True)
        cls.url = "http://127.0.0.1:%d" % cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        pkgcli.CONFIG = os.path.join(cls.tmp, "config.json")

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def be_pkg(self, folder, *args):
        out = io.StringIO()
        old = os.getcwd()
        os.chdir(folder)
        err, sys.stderr = sys.stderr, io.StringIO()
        try:
            code = pkgcli.main(list(args) + ["--hub", self.url], out)
            return code, out.getvalue() + sys.stderr.getvalue()
        finally:
            sys.stderr = err
            os.chdir(old)

    def make_package(self, name, code, deps=None, version="1.0.0"):
        folder = os.path.join(self.tmp, name + "-" + version)
        os.makedirs(folder)
        manifest = {"name": name, "version": version, "description": name + " helpers",
                    "main": "main.be", "dependencies": deps or {}}
        with open(os.path.join(folder, "be.json"), "w") as f:
            json.dump(manifest, f)
        with open(os.path.join(folder, "main.be"), "w") as f:
            f.write(code)
        return folder

    def test_full_flow(self):
        text = self.make_package("textkit", 'kaj chitkar(t) { ferot boro_hater(t) + "!" }\n')
        code, out = self.be_pkg(text, "register", "--username", "rina", "--password", "secret123")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.be_pkg(text, "publish")[0], 0)
        # same version again is refused
        code, out = self.be_pkg(text, "publish")
        self.assertEqual(code, 1)
        self.assertIn("already published", out)
        text2 = self.make_package("textkit", 'kaj chitkar(t) { ferot boro_hater(t) + "!!" }\n', version="1.1.0")
        self.assertEqual(self.be_pkg(text2, "publish")[0], 0)

        math = self.make_package("mathkit", 'anao "textkit"\nkaj ghoshona(n) { ferot chitkar("{n * n}") }\n',
                                 {"textkit": "^1.0.0"})
        self.assertEqual(self.be_pkg(math, "publish")[0], 0)

        # another user can't publish over it, or take a look-alike name
        other = self.make_package("mathkit", "dhoro x = 1\n", version="9.0.0")
        self.be_pkg(other, "register", "--username", "karim", "--password", "secret456")
        code, out = self.be_pkg(other, "publish")
        self.assertIn("belongs to rina", out)
        look = self.make_package("math_kit", "dhoro x = 1\n")
        code, out = self.be_pkg(look, "publish")
        self.assertIn("too close", out)

        app = os.path.join(self.tmp, "app")
        os.makedirs(app)
        code, out = self.be_pkg(app, "install", "mathkit")
        self.assertEqual(code, 0, out)
        self.assertIn("textkit@1.1.0", out)
        with open(os.path.join(app, "be.json")) as f:
            self.assertEqual(json.load(f)["dependencies"], {"mathkit": "^1.0.0"})
        program = os.path.join(app, "app.be")
        with open(program, "w") as f:
            f.write('anao "mathkit"\ndekhao ghoshona(5)\n')
        buf = io.StringIO()
        Interpreter(out=buf).run(open(program).read(), program)
        self.assertEqual(buf.getvalue(), "25!!\n")

        code, out = self.be_pkg(app, "search", "math")
        self.assertIn("mathkit", out)
        code, out = self.be_pkg(app, "remove", "mathkit")
        self.assertFalse(os.path.exists(os.path.join(app, "be_packages", "mathkit")))

    def test_bad_login(self):
        folder = tempfile.mkdtemp()
        code, out = self.be_pkg(folder, "login", "--username", "nobody", "--password", "wrongpass1")
        self.assertEqual(code, 1)
        self.assertIn("Wrong username or password", out)


class PackTests(unittest.TestCase):
    def test_pack_skips_installed_packages(self):
        folder = tempfile.mkdtemp()
        with open(os.path.join(folder, "be.json"), "w") as f:
            json.dump({"name": "demo", "version": "1.0.0", "main": "main.be"}, f)
        open(os.path.join(folder, "main.be"), "w").close()
        os.makedirs(os.path.join(folder, "be_packages", "x"))
        open(os.path.join(folder, "be_packages", "x", "y.be"), "w").close()
        manifest, data = pack(folder)
        target = tempfile.mkdtemp()
        extract(data, target)
        self.assertEqual(sorted(os.listdir(target)), ["be.json", "main.be"])


if __name__ == "__main__":
    unittest.main()
