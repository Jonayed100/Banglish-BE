"""Tests for windows (janala) and websites (website)."""

import io
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from be_lang.interpreter import Interpreter  # noqa: E402


class WindowTests(unittest.TestCase):
    def setUp(self):
        import fake_tkinter
        self.fake = fake_tkinter
        self._saved = sys.modules.get("tkinter")
        sys.modules["tkinter"] = fake_tkinter
        from be_lang import gui
        gui._App.root = None
        gui._App.windows = []
        fake_tkinter.created.clear()
        self.gui = gui

    def tearDown(self):
        if self._saved is not None:
            sys.modules["tkinter"] = self._saved
        else:
            sys.modules.pop("tkinter", None)

    def test_counter_app(self):
        out = io.StringIO()
        interp = Interpreter(out=out)
        path = os.path.join(ROOT, "examples", "11_counter_app.be")
        with open(path, encoding="utf-8") as f:
            interp.run(f.read(), path)
        win = self.gui._App.windows[0]
        self.assertEqual(win.win.opts["title"], "BE Counter")
        self.assertEqual(win.win.opts["geometry"], "360x260")
        label = interp.globals.vars["shonkha_lekha"].w
        row = interp.globals.vars["sari_ti"]
        self.assertIsNotNone(row.frame.pack_opts)
        # press +1 twice and -1 once through the real button commands
        plus = [b for b in _buttons(self.fake) if b.opts.get("text") == "+1"][0]
        minus = [b for b in _buttons(self.fake) if b.opts.get("text") == "-1"][0]
        plus.invoke()
        plus.invoke()
        minus.invoke()
        self.assertEqual(label.opts["text"], "1")
        # text box + hello button
        interp.globals.vars["naam_ghor"].var.set("Rina")
        hello = [b for b in _buttons(self.fake) if b.opts.get("text") == "Say hello"][0]
        hello.invoke()
        self.assertEqual(interp.globals.vars["salam"].w.opts["text"], "Hello, Rina!")
        # keys
        class E:
            keysym = "Up"
            char = ""
        win.win.bindings["<Key>"](E())
        self.assertEqual(label.opts["text"], "2")

    def test_errors_in_buttons_do_not_crash(self):
        interp = Interpreter(out=io.StringIO())
        interp.run('dhoro w = janala("x")\nw.botam("bad", kaj () { dekhao 1 / 0 })', "t.be")
        bad = [b for b in _buttons(self.fake) if b.opts.get("text") == "bad"][0]
        err = io.StringIO()
        saved, sys.stderr = sys.stderr, err
        try:
            bad.invoke()
        finally:
            sys.stderr = saved
        self.assertIn("Can't divide by zero", err.getvalue())

    def test_timer(self):
        interp = Interpreter(out=io.StringIO())
        interp.run('dhoro w = janala("x")\ndhoro done = mittha\nw.pore(2, kaj () { done = sotti })', "t.be")
        ms, fn = self.gui._App.windows[0].win.timers[0]
        self.assertEqual(ms, 2000)
        fn()
        self.assertIs(interp.globals.vars["done"], True)


def _buttons(fake):
    return [o for o in fake.created if isinstance(o, fake.Button)]


class WebsiteTests(unittest.TestCase):
    def site(self, source):
        folder = tempfile.mkdtemp()
        os.makedirs(os.path.join(folder, "public"))
        with open(os.path.join(folder, "public", "a.txt"), "w") as f:
            f.write("file A")
        path = os.path.join(folder, "app.be")
        interp = Interpreter(out=io.StringIO())
        interp.run(source, path)
        return interp.globals.vars["site"]

    def test_pages(self):
        site = self.site(
            'dhoro site = website()\n'
            'site.pata("/", kaj (r) { ferot "<h1>Hi</h1>" })\n'
            'site.pata("/u/:naam", kaj (r) { ferot "Hi {r.ongsho["naam"]} {r.prosno["p"]}" })\n'
            'site.pata("/api", kaj () { ferot {"ok": sotti} })\n'
            'site.pata("/form", kaj (r) { ferot "Got {r.ghor["x"] + 1}" })\n'
            'site.pata("/gone", kaj (r) { ferot uttor("Gone", 410) })\n'
            'site.fileguli("/static", "public")\n')
        self.assertEqual(site.handle("GET", "/"), (200, "text/html; charset=utf-8", b"<h1>Hi</h1>"))
        self.assertEqual(site.handle("GET", "/u/rina?p=2")[2], b"Hi rina 2")
        status, ctype, body = site.handle("GET", "/api")
        self.assertEqual((status, body), (200, b'{"ok": true}'))
        self.assertIn("json", ctype)
        form = site.handle("POST", "/form", "x=41", {"Content-Type": "application/x-www-form-urlencoded"})
        self.assertEqual(form[2], b"Got 42")
        self.assertEqual(site.handle("GET", "/gone")[0], 410)
        self.assertEqual(site.handle("GET", "/static/a.txt")[2], b"file A")
        self.assertEqual(site.handle("GET", "/static/../app.be")[0], 403)
        self.assertEqual(site.handle("GET", "/missing")[0], 404)

    def test_error_page(self):
        site = self.site('dhoro site = website()\nsite.pata("/", kaj (r) { ferot 1 / 0 })')
        saved, sys.stderr = sys.stderr, io.StringIO()
        try:
            status, _ctype, body = site.handle("GET", "/")
        finally:
            sys.stderr = saved
        self.assertEqual(status, 500)
        self.assertIn(b"divide by zero", body)


if __name__ == "__main__":
    unittest.main()


class OnlineGameTests(unittest.TestCase):
    def test_kata_kuti(self):
        path = os.path.join(ROOT, "examples", "13_kata_kuti_online.be")
        with open(path, encoding="utf-8") as f:
            source = f.read().replace("site.chalao(8000, sotti)", "")
        interp = Interpreter(out=io.StringIO())
        interp.run(source, path)
        site = interp.globals.vars["site"]
        get = lambda p: site.handle("GET", p)[2].decode()
        get("/join?naam=Rina&pala=X")
        get("/join?naam=Karim&pala=O")
        self.assertIn("Your turn, Rina!", get("/khela?ami=X"))
        for who, box in [("X", 0), ("O", 3), ("X", 1), ("O", 4), ("X", 2)]:
            get("/chal?ami=%s&ghor=%d" % (who, box))
        self.assertEqual(interp.globals.vars["jitlo"], "X")
        self.assertIn("Rina (X) wins!", get("/khela?ami=O"))
        get("/notun?ami=X")
        self.assertEqual(interp.globals.vars["ghor"], [""] * 9)
