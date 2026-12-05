"""BE Package Hub: a website and API where people share BE packages.

Start it:   be hub                 (http://localhost:7100)
            be hub --port 7100 --data ~/be-hub-data

API (JSON):
    POST /api/register      {"username", "password"}        -> {"token"}
    POST /api/login         {"username", "password"}        -> {"token"}
    GET  /api/packages?q=   search                          -> {"packages": [...]}
    GET  /api/packages/<name>                               -> package details
    GET  /api/packages/<name>/<version>/download            -> the .bepkg file
    POST /api/publish       {"archive": base64}  + header Authorization: Bearer <token>
"""

import base64
import hashlib
import hmac
import html
import json
import os
import re
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit

from . import __version__
from .packages import (NAME_RE, PackageError, inspect_archive, parse_version, sha256,
                       MAX_ARCHIVE_BYTES)

USER_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9_-]{2,29}$")
RATE_LIMIT = 30          # write requests per IP per minute


class HubError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message


class HubStore:
    """All hub data lives in one folder (users, packages, audit log)."""

    def __init__(self, folder):
        self.folder = os.path.abspath(os.path.expanduser(folder))
        self.pkg_dir = os.path.join(self.folder, "packages")
        os.makedirs(self.pkg_dir, exist_ok=True)
        self.users_file = os.path.join(self.folder, "users.json")
        self.lock = threading.Lock()

    # -- helpers
    def _load(self, path, default):
        if not os.path.exists(path):
            return default
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    def _save(self, path, data):
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp, path)

    def audit(self, text):
        with open(os.path.join(self.folder, "audit.log"), "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), text))

    # -- accounts
    @staticmethod
    def _hash_password(password, salt):
        return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("ascii"),
                                   200000).hex()

    def register(self, username, password):
        if not isinstance(username, str) or not USER_RE.match(username):
            raise HubError(400, "Username must be 3-30 letters, numbers, - or _, starting with a letter.")
        if not isinstance(password, str) or len(password) < 8:
            raise HubError(400, "Password must have at least 8 characters.")
        with self.lock:
            users = self._load(self.users_file, {})
            if username.lower() in {u.lower() for u in users}:
                raise HubError(409, "That username is taken.")
            salt = secrets.token_hex(16)
            token = secrets.token_urlsafe(32)
            users[username] = {"salt": salt, "hash": self._hash_password(password, salt),
                               "tokens": [hashlib.sha256(token.encode()).hexdigest()],
                               "joined": time.strftime("%Y-%m-%d")}
            self._save(self.users_file, users)
        self.audit("register %s" % username)
        return token

    def login(self, username, password):
        with self.lock:
            users = self._load(self.users_file, {})
            user = users.get(username)
            if not user or not isinstance(password, str) or not hmac.compare_digest(
                    user["hash"], self._hash_password(password, user["salt"])):
                raise HubError(401, "Wrong username or password.")
            token = secrets.token_urlsafe(32)
            user["tokens"] = (user.get("tokens", []) + [hashlib.sha256(token.encode()).hexdigest()])[-5:]
            self._save(self.users_file, users)
        self.audit("login %s" % username)
        return token

    def user_for_token(self, token):
        if not token:
            return None
        h = hashlib.sha256(token.encode()).hexdigest()
        users = self._load(self.users_file, {})
        for name, user in users.items():
            if any(hmac.compare_digest(h, t) for t in user.get("tokens", [])):
                return name
        return None

    # -- packages
    def meta_path(self, name):
        return os.path.join(self.pkg_dir, name, "meta.json")

    def get(self, name):
        if not isinstance(name, str) or not NAME_RE.match(name):
            return None
        return self._load(self.meta_path(name), None)

    def all(self):
        out = []
        for name in sorted(os.listdir(self.pkg_dir)):
            meta = self.get(name)
            if meta:
                out.append(meta)
        return out

    @staticmethod
    def latest(meta):
        return max(meta["versions"], key=parse_version)

    def summary(self, meta):
        latest = self.latest(meta)
        info = meta["versions"][latest]
        return {"name": meta["name"], "latest": latest, "description": info.get("description", ""),
                "owner": meta["owner"], "keywords": info.get("keywords", []),
                "updated": info.get("published", "")}

    def search(self, q):
        q = (q or "").strip().lower()
        results = []
        for meta in self.all():
            s = self.summary(meta)
            text = " ".join([s["name"], s["description"], s["owner"]] + s["keywords"]).lower()
            if not q or all(word in text for word in q.split()):
                results.append(s)
        return results

    def publish(self, username, data):
        if len(data) > MAX_ARCHIVE_BYTES:
            raise HubError(413, "The package is too big.")
        try:
            manifest = inspect_archive(data)
        except PackageError as e:
            raise HubError(400, str(e))
        name, version = manifest["name"], manifest["version"]
        readme = ""
        import io
        import tarfile
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            for m in tar.getmembers():
                if m.isfile() and m.name.lower() == "readme.md" and m.size < 200000:
                    readme = tar.extractfile(m).read().decode("utf-8", "replace")
        with self.lock:
            meta = self.get(name)
            if meta is None:
                # a new name must not look like an existing one (impersonation)
                plain = re.sub(r"[-_]", "", name)
                for other in os.listdir(self.pkg_dir):
                    if other != name and re.sub(r"[-_]", "", other) == plain:
                        raise HubError(409, "The name '%s' is too close to the existing package '%s'."
                                       % (name, other))
                meta = {"name": name, "owner": username, "created": time.strftime("%Y-%m-%d"),
                        "versions": {}}
            elif meta["owner"] != username:
                raise HubError(403, "The package '%s' belongs to %s. Only the owner can publish it."
                               % (name, meta["owner"]))
            if version in meta["versions"]:
                raise HubError(409, "Version %s of %s is already published. Raise the version in be.json."
                               % (version, name))
            folder = os.path.join(self.pkg_dir, name)
            os.makedirs(folder, exist_ok=True)
            with open(os.path.join(folder, "%s.bepkg" % version), "wb") as f:
                f.write(data)
            meta["versions"][version] = {
                "published": time.strftime("%Y-%m-%d %H:%M"),
                "size": len(data), "sha256": sha256(data),
                "description": manifest.get("description", ""),
                "author": manifest.get("author", ""), "license": manifest.get("license", ""),
                "keywords": manifest.get("keywords", []), "main": manifest.get("main", "main.be"),
                "dependencies": manifest.get("dependencies", {}),
                "repository": manifest.get("repository", ""), "readme": readme,
            }
            self._save(self.meta_path(name), meta)
        self.audit("publish %s@%s by %s" % (name, version, username))
        return name, version

    def archive(self, name, version):
        meta = self.get(name)
        if not meta or version not in meta["versions"]:
            return None
        path = os.path.join(self.pkg_dir, name, "%s.bepkg" % version)
        with open(path, "rb") as f:
            return f.read()


# ---------------------------------------------------------------- web pages

STYLE = """
:root{--bg:#0e1512;--panel:#16201b;--line:#25342c;--text:#e8f1ec;--muted:#93a89c;
--green:#1fbf75;--red:#f42a41;--code:#0a100d}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);
font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
a{color:var(--green);text-decoration:none}a:hover{text-decoration:underline}
header{display:flex;align-items:center;gap:24px;padding:14px 32px;border-bottom:1px solid var(--line);background:var(--panel)}
.logo{font-weight:800;font-size:20px;color:var(--text)}.logo b{color:var(--green)}.logo i{color:var(--red);font-style:normal}
header nav{display:flex;gap:18px;margin-left:auto}
main{max-width:980px;margin:0 auto;padding:32px}
.hero{padding:40px 0 24px}.hero h1{font-size:40px;line-height:1.15;margin:0 0 12px}
.hero p{color:var(--muted);font-size:18px;margin:0 0 24px}
form.search{display:flex;gap:8px}form.search input{flex:1;padding:12px 14px;border-radius:10px;border:1px solid var(--line);
background:var(--code);color:var(--text);font-size:16px}
button,.btn{background:var(--green);color:#04140c;border:0;border-radius:10px;padding:12px 18px;font-weight:700;cursor:pointer}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin:12px 0}
.card h3{margin:0 0 4px;font-size:19px}.muted{color:var(--muted)}.tag{display:inline-block;font-size:12px;
padding:2px 8px;border:1px solid var(--line);border-radius:999px;margin-right:6px;color:var(--muted)}
pre,code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace}pre{background:var(--code);border:1px solid var(--line);
border-radius:10px;padding:14px;overflow:auto}code{background:var(--code);padding:1px 6px;border-radius:6px}
.grid{display:grid;grid-template-columns:2fr 1fr;gap:24px}@media(max-width:760px){.grid{grid-template-columns:1fr}}
table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:6px 4px;border-bottom:1px solid var(--line)}
footer{color:var(--muted);text-align:center;padding:32px;font-size:14px}
"""


def page(title, body):
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>%s - BE Package Hub</title><style>%s</style></head><body>"
            "<header><a class='logo' href='/'><b>BE</b> Package <i>Hub</i></a>"
            "<nav><a href='/search'>Packages</a><a href='/docs'>Publish</a><a href='/docs#api'>API</a></nav></header>"
            "<main>%s</main><footer>BE Package Hub %s - packages for the Banglish programming language "
            "by Jonayed Hossain</footer></body></html>" % (html.escape(title), STYLE, body, __version__))


def esc(text):
    return html.escape(str(text))


def card(s):
    tags = "".join("<span class='tag'>%s</span>" % esc(k) for k in s["keywords"][:5])
    return ("<div class='card'><h3><a href='/p/%s'>%s</a> <span class='muted'>%s</span></h3>"
            "<div>%s</div><div class='muted' style='margin-top:6px'>by <a href='/u/%s'>%s</a> %s</div></div>"
            % (esc(s["name"]), esc(s["name"]), esc(s["latest"]), esc(s["description"] or "No description."),
               esc(s["owner"]), esc(s["owner"]), tags))


def render_markdown(text):
    """Very small Markdown: headings, code blocks, lists, paragraphs, `code`."""
    out, in_code, para = [], False, []

    def inline(t):
        t = esc(t)
        return re.sub(r"`([^`]+)`", r"<code>\1</code>", t)

    def flush():
        if para:
            out.append("<p>%s</p>" % inline(" ".join(para)))
            para.clear()
    for line in text.splitlines():
        if line.startswith("```"):
            flush()
            out.append("</pre>" if in_code else "<pre>")
            in_code = not in_code
        elif in_code:
            out.append(esc(line))
        elif line.startswith("#"):
            flush()
            level = min(len(line) - len(line.lstrip("#")), 4)
            out.append("<h%d>%s</h%d>" % (level + 1, inline(line.lstrip("#").strip()), level + 1))
        elif line.strip().startswith(("- ", "* ")):
            flush()
            out.append("<div>&bull; %s</div>" % inline(line.strip()[2:]))
        elif not line.strip():
            flush()
        else:
            para.append(line.strip())
    flush()
    if in_code:
        out.append("</pre>")
    return "\n".join(out)


def home_page(store):
    pkgs = store.search("")
    recent = sorted(pkgs, key=lambda s: s["updated"], reverse=True)[:8]
    body = ("<section class='hero'><h1>Share and find BE packages</h1>"
            "<p>Reusable code for the Banglish programming language. Install any package with one command.</p>"
            "<form class='search' action='/search'><input name='q' placeholder='Search packages, like math or game' "
            "autofocus><button>Search</button></form></section>"
            "<pre>be pkg install mathkit      # then in your code:  anao \"mathkit\"</pre>"
            "<h2>Recently updated</h2>%s"
            % ("".join(card(s) for s in recent) or
               "<p class='muted'>No packages yet. <a href='/docs'>Publish the first one</a>.</p>"))
    return page("Home", body)


def search_page(store, q):
    results = store.search(q)
    body = ("<form class='search' action='/search'><input name='q' value='%s' placeholder='Search packages'>"
            "<button>Search</button></form><p class='muted'>%d package%s%s</p>%s"
            % (esc(q), len(results), "" if len(results) == 1 else "s",
               (" for &ldquo;%s&rdquo;" % esc(q)) if q else "", "".join(card(s) for s in results)))
    return page("Search", body)


def package_page(store, name):
    meta = store.get(name)
    if not meta:
        return None
    latest = store.latest(meta)
    info = meta["versions"][latest]
    versions = sorted(meta["versions"], key=parse_version, reverse=True)
    deps = info.get("dependencies") or {}
    dep_html = "".join("<div><a href='/p/%s'>%s</a> <span class='muted'>%s</span></div>"
                       % (esc(d), esc(d), esc(c)) for d, c in deps.items()) or "<div class='muted'>None</div>"
    ver_html = "".join("<tr><td>%s</td><td class='muted'>%s</td></tr>"
                       % (esc(v), esc(meta["versions"][v]["published"])) for v in versions)
    readme = render_markdown(info.get("readme") or "") or "<p class='muted'>This package has no README.md.</p>"
    repo = info.get("repository")
    body = ("<h1>%s <span class='muted' style='font-size:22px'>%s</span></h1><p>%s</p>"
            "<div class='grid'><div><pre>be pkg install %s</pre>%s</div><div>"
            "<div class='card'><b>Use it</b><pre>anao \"%s\"</pre>"
            "<b>Owner</b><div><a href='/u/%s'>%s</a></div><b>License</b><div>%s</div>"
            "<b>Main file</b><div><code>%s</code></div>%s"
            "<b>Dependencies</b>%s</div>"
            "<div class='card'><b>Versions</b><table>%s</table></div></div></div>"
            % (esc(name), esc(latest), esc(info.get("description", "")), esc(name), readme, esc(name),
               esc(meta["owner"]), esc(meta["owner"]), esc(info.get("license") or "Not given"),
               esc(info.get("main", "main.be")),
               ("<b>Repository</b><div><a href='%s' rel='nofollow'>%s</a></div>" % (esc(repo), esc(repo))
                if isinstance(repo, str) and repo.startswith("https://") else ""),
               dep_html, ver_html))
    return page(name, body)


def user_page(store, user):
    pkgs = [s for s in store.search("") if s["owner"] == user]
    body = "<h1>%s</h1><p class='muted'>%d package%s</p>%s" % (
        esc(user), len(pkgs), "" if len(pkgs) == 1 else "s", "".join(card(s) for s in pkgs))
    return page(user, body)


DOCS = """
<h1>Publish a package</h1>
<p>A package is a folder with a <code>be.json</code> file and your <code>.be</code> code.</p>
<h2>1. Make the package</h2>
<pre>mkdir mathkit
cd mathkit
be pkg init</pre>
<p>This makes <code>be.json</code>, <code>main.be</code> and <code>README.md</code>. Put your <code>kaj</code>s in
<code>main.be</code>. Everything defined there can be used by others after <code>anao "mathkit"</code>.</p>
<h2>2. Make an account (once)</h2>
<pre>be pkg register      # or: be pkg login</pre>
<h2>3. Publish</h2>
<pre>be pkg publish</pre>
<p>Every new release needs a higher <code>version</code> in be.json (1.0.0 &rarr; 1.0.1 for a fix,
1.1.0 for a new feature, 2.0.0 if old code may break). A published version never changes.</p>
<h2>Use packages</h2>
<pre>be pkg install mathkit         # newest version
be pkg install mathkit@^1.2.0  # any 1.x from 1.2.0
be pkg install                 # everything listed in be.json
be pkg remove mathkit
be pkg list</pre>
<p>Packages go into <code>be_packages/</code>. Exact versions are saved in <code>be-lock.json</code>
so everyone gets the same code.</p>
<h2>Rules</h2>
<p>Names: 2-40 small letters, numbers, <code>-</code> or <code>_</code>. Only the owner can publish new
versions. Names that only differ by <code>-</code> or <code>_</code> from an existing package are refused.
Packages are checked for unsafe file paths and size (5 MB). Packages are never run on the hub.</p>
<h2 id="api">API</h2>
<pre>POST /api/register   {"username": "...", "password": "..."}  -> {"token": "..."}
POST /api/login      {"username": "...", "password": "..."}  -> {"token": "..."}
GET  /api/packages?q=math                                     -> {"packages": [...]}
GET  /api/packages/&lt;name&gt;                                       -> details and versions
GET  /api/packages/&lt;name&gt;/&lt;version&gt;/download                  -> the .bepkg file
POST /api/publish    {"archive": "&lt;base64 of .bepkg&gt;"}
     header: Authorization: Bearer &lt;token&gt;</pre>
"""


# ------------------------------------------------------------------- server

def make_handler(store):
    hits = {}

    class Handler(BaseHTTPRequestHandler):
        server_version = "BEPackageHub/" + __version__

        def log_message(self, fmt, *args):
            pass

        def send(self, status, body, ctype="text/html; charset=utf-8"):
            data = body if isinstance(body, bytes) else body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Content-Type-Options", "nosniff")
            if ctype.startswith("text/html"):
                self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'")
            self.end_headers()
            self.wfile.write(data)

        def send_json(self, status, data):
            self.send(status, json.dumps(data, ensure_ascii=False), "application/json; charset=utf-8")

        def rate_limited(self):
            ip = self.client_address[0]
            now = time.time()
            recent = [t for t in hits.get(ip, []) if now - t < 60]
            recent.append(now)
            hits[ip] = recent
            return len(recent) > RATE_LIMIT

        def read_json(self):
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_ARCHIVE_BYTES * 2:
                raise HubError(413, "Request too big.")
            try:
                return json.loads(self.rfile.read(length) or b"{}")
            except ValueError:
                raise HubError(400, "Send JSON.")

        def do_GET(self):
            parts = urlsplit(self.path)
            path = unquote(parts.path)
            q = parse_qs(parts.query).get("q", [""])[-1]
            try:
                if path == "/":
                    return self.send(200, home_page(store))
                if path == "/search":
                    return self.send(200, search_page(store, q))
                if path == "/docs":
                    return self.send(200, page("Publish", DOCS))
                m = re.match(r"^/p/([^/]+)/?$", path)
                if m:
                    html_page = package_page(store, m.group(1))
                    if html_page:
                        return self.send(200, html_page)
                    return self.send(404, page("Not found", "<h1>No such package</h1>"))
                m = re.match(r"^/u/([^/]+)/?$", path)
                if m:
                    return self.send(200, user_page(store, m.group(1)))
                if path == "/api/packages":
                    return self.send_json(200, {"packages": store.search(q)})
                m = re.match(r"^/api/packages/([^/]+)/?$", path)
                if m:
                    meta = store.get(m.group(1))
                    if not meta:
                        raise HubError(404, "No package named '%s'." % m.group(1))
                    public = {"name": meta["name"], "owner": meta["owner"], "latest": store.latest(meta),
                              "versions": {v: {k: x for k, x in info.items() if k != "readme"}
                                           for v, info in meta["versions"].items()}}
                    return self.send_json(200, public)
                m = re.match(r"^/api/packages/([^/]+)/([^/]+)/download$", path)
                if m:
                    data = store.archive(m.group(1), m.group(2))
                    if data is None:
                        raise HubError(404, "No such package version.")
                    return self.send(200, data, "application/gzip")
                return self.send(404, page("Not found", "<h1>Page not found</h1>"))
            except HubError as e:
                self.send_json(e.status, {"error": e.message})

        def do_POST(self):
            path = urlsplit(self.path).path
            try:
                if self.rate_limited():
                    raise HubError(429, "Too many requests. Wait a minute and try again.")
                body = self.read_json()
                if path == "/api/register":
                    return self.send_json(200, {"token": store.register(body.get("username"), body.get("password"))})
                if path == "/api/login":
                    return self.send_json(200, {"token": store.login(body.get("username"), body.get("password"))})
                if path == "/api/publish":
                    auth = self.headers.get("Authorization", "")
                    user = store.user_for_token(auth[7:] if auth.startswith("Bearer ") else "")
                    if not user:
                        raise HubError(401, "Log in first: be pkg login")
                    try:
                        data = base64.b64decode(body.get("archive", ""), validate=True)
                    except (ValueError, TypeError):
                        raise HubError(400, "The archive must be base64.")
                    name, version = store.publish(user, data)
                    return self.send_json(200, {"name": name, "version": version})
                raise HubError(404, "Unknown API address.")
            except HubError as e:
                self.send_json(e.status, {"error": e.message})

    return Handler


def serve(port=7100, data=None, host="127.0.0.1", quiet=False):
    store = HubStore(data or os.path.join(os.path.expanduser("~"), ".be", "hub-data"))
    server = ThreadingHTTPServer((host, port), make_handler(store))
    if not quiet:
        print("BE Package Hub running at http://localhost:%d   (Ctrl+C to stop)" % port)
        print("Data folder: %s" % store.folder)
    return server


def main(args):
    import argparse
    p = argparse.ArgumentParser(prog="be hub", description="Run the BE Package Hub")
    p.add_argument("--port", type=int, default=int(os.environ.get("PORT", 7100)))
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--data", default=None, help="folder for hub data")
    a = p.parse_args(args)
    server = serve(a.port, a.data, a.host)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nHub stopped.")
    finally:
        server.server_close()
    return 0
