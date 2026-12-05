"""BE Studio and BE Playground.

    be studio              your own BE editor in the browser, for this folder
    be studio myfolder     ... for another folder
    be playground          the online playground (no files, safe limits)
                           be playground --host 0.0.0.0 --port 10000   (for a server like Render)

Programs always run in a separate process with a time limit, using the
real BE engine, so a loop that never ends can't freeze the editor.
"""

import io
import json
import os
import secrets
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit

from . import __version__
from .errors import BeError, format_error
from .parser import parse
from .words import KEYWORDS, BUILTINS_DOC, METHODS_DOC

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(HERE)
HTML_FILE = os.path.join(HERE, "studio_static", "studio.html")
SKIP = {"__pycache__", "be_packages", "dist", "node_modules", ".git"}
MAX_OUTPUT = 200000


def error_json(e, source=None):
    if e.source is None and source is not None:
        e.source = source
    return {"kind": e.kind, "message": e.message, "line": e.line, "col": e.col,
            "length": e.length, "hint": e.hint, "fix": e.fix, "code": e.code,
            "file": os.path.basename(e.filename) if e.filename else None,
            "text": format_error(e, color=False)}


# ------------------------------------------------------------ running code

def exec_request(req):
    """Runs in the child process (be _exec). Returns a JSON-able dict."""
    from .interpreter import Interpreter
    from .stepper import Stepper
    out = io.StringIO()
    code = req.get("code", "")
    filename = req.get("path") or "playground.be"
    inputs = req.get("input", "")
    lines = inputs.splitlines() if isinstance(inputs, str) else []
    tracer = Stepper(out=out, pause=False, color=False) if req.get("step") else None
    interp = Interpreter(out=out, input_lines=lines, echo_input=True, tracer=tracer,
                         time_limit=req.get("time_limit", 10))
    error = None
    try:
        interp.run(code, filename)
    except BeError as e:
        error = error_json(e, code)
    except RecursionError:
        error = {"kind": "Runtime error", "message": "The program went too deep.", "code": "E21",
                 "line": None, "text": "Runtime error: The program went too deep."}
    except Exception as e:      # a bug in BE itself: still answer
        if type(e).__name__ == "StopStepping":
            pass
        else:
            error = {"kind": "Error", "message": "Internal error: %s" % e, "line": None,
                     "text": "Internal error: %s" % e}
    text = out.getvalue()
    if len(text) > MAX_OUTPUT:
        text = text[:MAX_OUTPUT] + "\n... (output cut, too long)\n"
    return {"output": text, "error": error}


def _limit_resources(cpu_seconds):
    def apply():
        try:
            import resource
            resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 1))
            resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))
        except (ImportError, ValueError, OSError):
            pass
    return apply


def run_in_child(req, sandbox, timeout):
    env = dict(os.environ)
    env["BE_NO_SERVER"] = "1"
    env["PYTHONPATH"] = PROJECT_ROOT + os.pathsep + env.get("PYTHONPATH", "")
    if sandbox:
        env["BE_SANDBOX"] = "1"
    req = dict(req)
    req["time_limit"] = timeout - 1
    cwd = os.path.dirname(req["path"]) if req.get("path") and os.path.isabs(req["path"]) else None
    kwargs = {}
    if sandbox and sys.platform.startswith("linux"):
        kwargs["preexec_fn"] = _limit_resources(timeout)
    try:
        proc = subprocess.run([sys.executable, "-m", "be_lang", "_exec"], input=json.dumps(req),
                              capture_output=True, text=True, timeout=timeout + 2, env=env,
                              cwd=cwd or PROJECT_ROOT, **kwargs)
    except subprocess.TimeoutExpired:
        return {"output": "", "error": {"kind": "Runtime error", "code": "E26", "line": None,
                "message": "The program ran too long, so it was stopped. Does a loop never end?",
                "text": "Runtime error: The program ran too long, so it was stopped. "
                        "Does a loop never end?\n  More help: be explain E26"}}
    try:
        return json.loads(proc.stdout)
    except ValueError:
        msg = (proc.stderr or "The program stopped unexpectedly.").strip()[-2000:]
        return {"output": "", "error": {"kind": "Error", "line": None, "message": msg, "text": msg}}


def syntax_check(code):
    try:
        parse(code)
        return None
    except BeError as e:
        return error_json(e, code)


def words_data():
    return {
        "keywords": {w: {"meaning": m, "example": ex} for w, (_k, m, ex) in KEYWORDS.items()},
        "builtins": {w: {"english": en, "example": us, "meaning": wh} for w, (en, us, wh) in BUILTINS_DOC.items()},
        "methods": {w: {"owner": o, "example": us, "meaning": wh} for w, (o, us, wh) in METHODS_DOC.items()},
    }


# ------------------------------------------------------------------ server

class Studio:
    def __init__(self, root, mode):
        self.mode = mode
        self.root = os.path.realpath(root)
        self.token = secrets.token_urlsafe(24)
        self.lock = threading.Lock()

    def safe_path(self, rel):
        if not isinstance(rel, str) or not rel or "\x00" in rel:
            raise ValueError("Bad file path.")
        full = os.path.realpath(os.path.join(self.root, rel))
        if not (full == self.root or full.startswith(self.root + os.sep)):
            raise ValueError("That file is outside the project folder.")
        return full

    def tree(self):
        """Folders first, then files, like VS Code."""
        items = []

        def walk(folder, rel):
            try:
                names = sorted(os.listdir(folder), key=str.lower)
            except OSError:
                return
            dirs = [n for n in names if os.path.isdir(os.path.join(folder, n))
                    and n not in SKIP and not n.startswith(".")]
            files = [n for n in names if os.path.isfile(os.path.join(folder, n))
                     and not n.startswith(".") and not n.endswith((".pyc", ".bepkg"))]
            for d in dirs:
                if len(items) > 3000:
                    return
                path = (rel + "/" + d) if rel else d
                items.append({"path": path, "dir": True})
                walk(os.path.join(folder, d), path)
            for f in files:
                items.append({"path": (rel + "/" + f) if rel else f, "dir": False})
        walk(self.root, "")
        return items

    def examples(self):
        folder = os.path.join(PROJECT_ROOT, "examples")
        if not os.path.isdir(folder):
            folder = os.path.join(HERE, "examples")      # installed with pip
        out = []
        if os.path.isdir(folder):
            for name in sorted(os.listdir(folder)):
                if name.endswith(".be"):
                    with open(os.path.join(folder, name), encoding="utf-8") as f:
                        text = f.read()
                    if self.mode == "playground" and ("janala" in text or "website" in text or "anao" in text):
                        continue
                    out.append({"name": name, "code": text})
        return out

    def lessons(self):
        from .learn import find_learn_dir, lessons, load_progress, title_of
        learn = os.path.join(self.root, "learn")
        if not os.path.isdir(learn):
            learn = find_learn_dir(self.root)
        if not learn:
            return []
        done = load_progress(learn)
        out = []
        for num, name, path in lessons(learn):
            readme = ""
            try:
                with open(os.path.join(path, "README.md"), encoding="utf-8") as f:
                    readme = f.read()
            except OSError:
                pass
            exercise = os.path.relpath(os.path.join(path, "exercise.be"), self.root).replace(os.sep, "/")
            out.append({"num": num, "title": title_of(path), "done": num in done,
                        "exercise": exercise, "readme": readme,
                        "inside": not exercise.startswith("..")})
        return out

    def check_lesson(self, num):
        from .learn import cmd_check
        out = io.StringIO()
        os.environ["BE_NO_SERVER"] = "1"
        old = os.getcwd()
        try:
            os.chdir(self.root)
            code = cmd_check(str(num), out, False)
        finally:
            os.chdir(old)
        return {"ok": code == 0, "text": out.getvalue()}


def make_handler(studio):
    with open(HTML_FILE, encoding="utf-8") as f:
        template = f.read()

    class Handler(BaseHTTPRequestHandler):
        server_version = "BEStudio/" + __version__

        def log_message(self, fmt, *args):
            pass

        def send(self, status, body, ctype="application/json; charset=utf-8"):
            data = body.encode("utf-8") if isinstance(body, str) else body
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def send_json(self, data, status=200):
            self.send(status, json.dumps(data, ensure_ascii=False))

        def do_GET(self):
            parts = urlsplit(self.path)
            path = parts.path
            q = parse_qs(parts.query)
            try:
                if path in ("/", "/index.html"):
                    config = {"mode": studio.mode, "token": studio.token, "version": __version__,
                              "project": os.path.basename(studio.root)}
                    page = template.replace("/*BE_CONFIG*/", "window.BE = %s;" % json.dumps(config))
                    if studio.mode == "playground":
                        page = page.replace("<title>BE Studio</title>", "<title>BE Playground</title>", 1)
                    return self.send(200, page, "text/html; charset=utf-8")
                if path == "/api/words":
                    return self.send_json(words_data())
                if path == "/api/examples":
                    return self.send_json({"examples": studio.examples()})
                if studio.mode != "studio":
                    return self.send_json({"error": "Not available in the playground."}, 404)
                if path == "/api/tree":
                    return self.send_json({"root": os.path.basename(studio.root), "items": studio.tree()})
                if path == "/api/file":
                    full = studio.safe_path(unquote(q.get("path", [""])[0]))
                    with open(full, encoding="utf-8") as f:
                        return self.send_json({"content": f.read()})
                if path == "/api/lessons":
                    return self.send_json({"lessons": studio.lessons()})
                return self.send_json({"error": "Not found"}, 404)
            except (ValueError, OSError, UnicodeDecodeError) as e:
                return self.send_json({"error": str(e)}, 400)

        def do_POST(self):
            path = urlsplit(self.path).path
            if self.headers.get("X-BE-Token") != studio.token:
                return self.send_json({"error": "Reload the page."}, 403)
            length = int(self.headers.get("Content-Length") or 0)
            if length > 2_000_000:
                return self.send_json({"error": "Too big."}, 413)
            try:
                body = json.loads(self.rfile.read(length) or b"{}")
            except ValueError:
                return self.send_json({"error": "Send JSON."}, 400)
            try:
                if path == "/api/check":
                    return self.send_json({"error": syntax_check(body.get("code", ""))})
                if path == "/api/run":
                    req = {"code": body.get("code", ""), "input": body.get("input", ""),
                           "step": bool(body.get("step"))}
                    if studio.mode == "studio" and body.get("path"):
                        req["path"] = studio.safe_path(body["path"])
                    sandbox = studio.mode == "playground"
                    return self.send_json(run_in_child(req, sandbox, 6 if sandbox else 20))
                if studio.mode != "studio":
                    return self.send_json({"error": "Not available in the playground."}, 404)
                if path == "/api/file":
                    full = studio.safe_path(body.get("path"))
                    with studio.lock:
                        with open(full, "w", encoding="utf-8") as f:
                            f.write(body.get("content", ""))
                    return self.send_json({"saved": True})
                if path == "/api/new":
                    full = studio.safe_path(body.get("path"))
                    if os.path.exists(full):
                        return self.send_json({"error": "That name already exists."}, 409)
                    if body.get("folder"):
                        os.makedirs(full)
                    else:
                        os.makedirs(os.path.dirname(full), exist_ok=True)
                        with open(full, "w", encoding="utf-8") as f:
                            f.write("# %s\n\ndekhao \"Hello from BE!\"\n" % os.path.basename(full)
                                    if full.endswith(".be") else "")
                    return self.send_json({"created": True})
                if path == "/api/check-lesson":
                    return self.send_json(studio.check_lesson(int(body.get("num", 0))))
                return self.send_json({"error": "Not found"}, 404)
            except (ValueError, OSError) as e:
                return self.send_json({"error": str(e)}, 400)

    return Handler


def serve(mode, root=None, host="127.0.0.1", port=7070):
    studio = Studio(root or os.getcwd(), mode)
    server = ThreadingHTTPServer((host, port), make_handler(studio))
    return studio, server


def main(mode, args):
    import argparse
    default_port = 7070 if mode == "studio" else int(os.environ.get("PORT", 8080))
    p = argparse.ArgumentParser(prog="be " + mode)
    if mode == "studio":
        p.add_argument("folder", nargs="?", default=None)
    p.add_argument("--port", type=int, default=default_port)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--no-browser", action="store_true")
    a = p.parse_args(args)
    root = getattr(a, "folder", None)
    if mode == "studio" and root is None:
        root = PROJECT_ROOT if os.path.isdir(os.path.join(PROJECT_ROOT, "learn")) and \
            os.path.realpath(os.getcwd()).startswith(os.path.realpath(PROJECT_ROOT)) else os.getcwd()
    if mode == "studio" and a.host not in ("127.0.0.1", "localhost"):
        print("BE Studio can open and save your files, so it only runs on this computer (127.0.0.1).")
        a.host = "127.0.0.1"
    try:
        studio, server = serve(mode, root or os.getcwd(), a.host, a.port)
    except OSError:
        print("Port %d is busy. Try: be %s --port %d" % (a.port, mode, a.port + 1))
        return 1
    url = "http://localhost:%d" % server.server_address[1]
    name = "BE Studio" if mode == "studio" else "BE Playground"
    print("%s is running at %s   (press Ctrl+C to stop)" % (name, url))
    if mode == "studio":
        print("Folder: %s" % studio.root)
    if not a.no_browser and a.host in ("127.0.0.1", "localhost"):
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n%s stopped." % name)
    finally:
        server.server_close()
    return 0
