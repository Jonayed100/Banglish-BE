"""Websites in BE.

    dhoro site = website()
    site.pata("/", kaj (r) { ferot "<h1>Hello</h1>" })
    site.pata("/user/:naam", kaj (r) { ferot "Hi {r.ongsho["naam"]}" })
    site.fileguli("/static", "public")
    site.pata("/api", kaj (r) { ferot {"ok": sotti} })      # a dictionary becomes JSON
    site.pata("/old", kaj (r) { ferot uttor("Gone", 410) })
    site.chalao(8000)

The request r has:
    r.pata      the path, like "/user/rina"
    r.poddhoti  "GET" or "POST"
    r.prosno    the query: /search?q=aam  ->  r.prosno["q"]
    r.ghor      form fields sent with POST
    r.ongsho    parts of the path: "/user/:naam"  ->  r.ongsho["naam"]
    r.lekha     the raw body text
    r.json      the body read as JSON (or kichuna)
    r.tottho    the headers
Numbers in prosno, ghor and ongsho become numbers, like jiggesh.
"""

import html
import json
import mimetypes
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, unquote, urlsplit

from .errors import BeError, BeRuntimeError, BeTypeError, format_error
from .values import NativeObject, BeFunction, BoundMethod, is_number


def _maybe_number(text):
    t = text.strip()
    if t and (t.lstrip("+-").isdigit()):
        return int(t)
    try:
        if t and any(ch.isdigit() for ch in t) and t.count(".") == 1:
            return float(t)
    except ValueError:
        pass
    return text


def _flat(qs):
    return {k: _maybe_number(v[-1]) for k, v in qs.items()}


def _local_ip():
    """This computer's address on the Wi-Fi (no data is sent anywhere)."""
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


class Request(NativeObject):
    be_type = "request"
    be_fields = ("pata", "poddhoti", "prosno", "ghor", "ongsho", "lekha", "json", "tottho")

    def __init__(self, method, path, query, body, headers, params):
        self.poddhoti = method
        self.pata = path
        self.prosno = query
        self.ongsho = params
        self.lekha = body
        self.tottho = headers
        self.ghor = {}
        self.json = None
        ctype = headers.get("Content-Type", "")
        if "application/x-www-form-urlencoded" in ctype:
            self.ghor = _flat(parse_qs(body, keep_blank_values=True))
        elif "application/json" in ctype and body:
            try:
                self.json = json.loads(body)
            except ValueError:
                self.json = None


class Response(NativeObject):
    be_type = "uttor"
    be_fields = ("lekha", "abostha", "dhoron")

    def __init__(self, lekha, abostha=200, dhoron=None):
        self.lekha = lekha
        self.abostha = abostha
        self.dhoron = dhoron


class Website(NativeObject):
    be_type = "website"
    be_methods = ("pata", "fileguli", "chalao")

    def __init__(self, interp):
        self.interp = interp
        self.routes = []      # (pattern text, regex, names, handler, method)
        self.statics = []     # (url prefix, folder)

    def pata(self, path, handler, poddhoti=None):
        if not isinstance(path, str) or not path.startswith("/"):
            raise BeTypeError('A page path must be text that starts with /, like "/about".',
                              code="E10")
        if not isinstance(handler, (BeFunction, BoundMethod)) and not callable(handler):
            raise BeTypeError("The second input of pata must be a kaj.", code="E10",
                              fix='site.pata("/", kaj (r) { ferot "Hello" })')
        names = re.findall(r":([A-Za-z_][A-Za-z0-9_]*)", path)
        regex = "^" + re.sub(r":([A-Za-z_][A-Za-z0-9_]*)", r"(?P<\1>[^/]+)", re.escape(path)) + "/?$"
        method = poddhoti.upper() if isinstance(poddhoti, str) else None
        self.routes.append((path, re.compile(regex), names, handler, method))
        return None

    def fileguli(self, prefix, folder):
        if not isinstance(prefix, str) or not prefix.startswith("/"):
            raise BeTypeError('The first input of fileguli must start with /, like "/static".',
                              code="E10")
        self.statics.append((prefix.rstrip("/") or "/", self.interp.resolve_path(folder)))
        return None

    # -- the core: one request in, one response out (used by chalao and by tests)
    def handle(self, method, raw_path, body="", headers=None):
        headers = dict(headers or {})
        parts = urlsplit(raw_path)
        path = unquote(parts.path) or "/"
        query = _flat(parse_qs(parts.query, keep_blank_values=True))

        for pattern, regex, names, handler, only in self.routes:
            m = regex.match(path)
            if not m or (only and only != method):
                continue
            params = {k: _maybe_number(unquote(v)) for k, v in m.groupdict().items()}
            req = Request(method, path, query, body, headers, params)
            try:
                result = self.call_handler(handler, req)
            except BeError as e:
                if e.source is None and self.interp.module_stack:
                    e.filename, e.source = self.interp.module_stack[0]
                text = format_error(e, color=False)
                sys.stderr.write(format_error(e) + "\n")
                page = ("<h1>BE error on this page</h1><pre>%s</pre>"
                        "<p>Fix the code and run the file again.</p>" % html.escape(text))
                return 500, "text/html; charset=utf-8", page.encode("utf-8")
            return self.to_http(result)

        for prefix, folder in self.statics:
            if path == prefix or path.startswith(prefix + "/") or prefix == "/":
                rel = path[len(prefix):].lstrip("/") if prefix != "/" else path.lstrip("/")
                full = os.path.realpath(os.path.join(folder, rel or "index.html"))
                if not full.startswith(os.path.realpath(folder) + os.sep) and full != os.path.realpath(folder):
                    return 403, "text/plain; charset=utf-8", b"Forbidden"
                if os.path.isdir(full):
                    full = os.path.join(full, "index.html")
                if os.path.isfile(full):
                    ctype = mimetypes.guess_type(full)[0] or "application/octet-stream"
                    with open(full, "rb") as f:
                        return 200, ctype, f.read()

        pages = ", ".join(p for p, _r, _n, _h, _m in self.routes) or "(none yet)"
        page = ("<h1>404 - Page not found</h1><p>There is no page for <code>%s</code>.</p>"
                "<p>Pages this website has: %s</p>" % (html.escape(path), html.escape(pages)))
        return 404, "text/html; charset=utf-8", page.encode("utf-8")

    def call_handler(self, handler, req):
        if isinstance(handler, (BeFunction, BoundMethod)):
            func = handler.func if isinstance(handler, BoundMethod) else handler
            args = [req] if len(func.params) >= 1 else []
            return self.interp.call_value(handler, args, None)
        return handler(req)

    def to_http(self, result):
        status, ctype = 200, None
        if isinstance(result, Response):
            status = int(result.abostha) if is_number(result.abostha) else 200
            ctype = result.dhoron
            result = result.lekha
        if isinstance(result, (dict, list)):
            body = json.dumps(result, ensure_ascii=False)
            ctype = ctype or "application/json"
        elif result is None:
            body = ""
        else:
            body = self.interp.to_text(result)
            if ctype is None:
                ctype = "text/html" if body.lstrip().startswith("<") else "text/plain"
        if "charset" not in ctype:
            ctype += "; charset=utf-8"
        return status, ctype, body.encode("utf-8")

    def chalao(self, port=8000, sobar_jonno=False):
        """Start the website.

        site.chalao(8000)          only this computer:  http://localhost:8000
        site.chalao(8000, sotti)   also phones and computers on the same Wi-Fi
        On a server like Render (PORT is set), it uses that port for everyone.
        """
        if os.environ.get("BE_NO_SERVER"):
            raise BeRuntimeError("Websites can't start here. Run this file from the terminal: "
                                 "./be run yourfile.be", code="E16")
        if not is_number(port):
            raise BeTypeError("chalao needs a port number, like 8000.", code="E10")
        host = "0.0.0.0" if sobar_jonno else "127.0.0.1"
        if os.environ.get("PORT", "").isdigit():
            port, host = int(os.environ["PORT"]), "0.0.0.0"
        site = self

        class Handler(BaseHTTPRequestHandler):
            def _serve(self):
                length = int(self.headers.get("Content-Length") or 0)
                body = self.rfile.read(length).decode("utf-8", "replace") if length else ""
                status, ctype, data = site.handle(self.command, self.path, body, dict(self.headers))
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(data)

            do_GET = do_POST = do_PUT = do_DELETE = do_HEAD = _serve

            def log_message(self, fmt, *args):
                sys.stdout.write("  %s %s -> %s\n" % (self.command, self.path, args[1] if len(args) > 1 else ""))
                sys.stdout.flush()

        try:
            server = HTTPServer((host, int(port)), Handler)
        except OSError:
            raise BeRuntimeError("Port %d is busy. Try another number, like site.chalao(%d)."
                                 % (port, int(port) + 1), code="E16")
        self.interp.write("Website running at http://localhost:%d   (press Ctrl+C to stop)\n" % port)
        if host == "0.0.0.0" and not os.environ.get("PORT"):
            self.interp.write("Others on your Wi-Fi can open: http://%s:%d\n" % (_local_ip(), port))
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            self.interp.write("\nWebsite stopped.\n")
        finally:
            server.server_close()
        return None
