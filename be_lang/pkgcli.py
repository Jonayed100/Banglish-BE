"""`be pkg ...` - use and share BE packages.

    be pkg init                    make be.json, main.be and README.md here
    be pkg install                 install everything listed in be.json
    be pkg install mathkit         install a package (newest version)
    be pkg install mathkit@^1.2.0  install with a version rule
    be pkg remove mathkit
    be pkg list                    what is installed
    be pkg search math
    be pkg info mathkit
    be pkg register / login        make an account on the hub / log in
    be pkg publish                 share this package
    be pkg pack                    make dist/<name>-<version>.bepkg

The hub address: --hub URL, or BE_HUB, or the saved one, or http://localhost:7100
"""

import base64
import getpass
import json
import os
import re
import shutil
import sys
import urllib.error
import urllib.request

from .packages import (LOCKFILE, MANIFEST, NAME_RE, PACKAGES_DIR, PackageError, best_version,
                       check_constraint, extract, pack, parse_version, read_manifest, satisfies,
                       sha256, write_json)

DEFAULT_HUB = "http://localhost:7100"
CONFIG = os.path.join(os.path.expanduser("~"), ".be", "config.json")


# ------------------------------------------------------------- config + http

def load_config():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_config(cfg):
    os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
    write_json(CONFIG, cfg)
    try:
        os.chmod(CONFIG, 0o600)
    except OSError:
        pass


def hub_url(opt=None):
    return (opt or os.environ.get("BE_HUB") or load_config().get("hub") or DEFAULT_HUB).rstrip("/")


class Hub:
    def __init__(self, url, token=None):
        self.url = url
        self.token = token
        self.cache = {}

    def request(self, method, path, data=None, raw=False):
        headers = {"User-Agent": "be-pkg"}
        body = None
        if data is not None:
            body = json.dumps(data).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if self.token:
            headers["Authorization"] = "Bearer " + self.token
        req = urllib.request.Request(self.url + path, data=body, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                payload = resp.read()
        except urllib.error.HTTPError as e:
            try:
                message = json.loads(e.read()).get("error", str(e))
            except ValueError:
                message = str(e)
            raise PackageError(message)
        except (urllib.error.URLError, OSError):
            raise PackageError("Can't reach the package hub at %s. Is it running? (start one with: be hub)"
                               % self.url)
        return payload if raw else json.loads(payload)

    def package(self, name):
        if name not in self.cache:
            self.cache[name] = self.request("GET", "/api/packages/%s" % name)
        return self.cache[name]


# --------------------------------------------------------------- resolution

def split_spec(spec):
    if "@" in spec:
        name, constraint = spec.split("@", 1)
    else:
        name, constraint = spec, "*"
    if not NAME_RE.match(name):
        raise PackageError("'%s' is not a valid package name." % name)
    check_constraint(constraint)
    return name, constraint


def resolve(hub, wanted, locked=None):
    """wanted: {name: constraint}. Returns {name: version} including dependencies."""
    locked = locked or {}
    chosen = {}
    why = {}
    queue = [(n, c, "your project") for n, c in wanted.items()]
    while queue:
        name, constraint, parent = queue.pop(0)
        if name in chosen:
            if not satisfies(chosen[name], constraint):
                raise PackageError("Version conflict for %s: %s needs %s, but %s needs a version that "
                                   "doesn't match %s." % (name, parent, constraint, why[name], chosen[name]))
            continue
        info = hub.package(name)
        versions = list(info["versions"])
        if name in locked and locked[name] in versions and satisfies(locked[name], constraint):
            version = locked[name]
        else:
            version = best_version(versions, constraint)
        if version is None:
            raise PackageError("No version of %s matches %s. Available: %s"
                               % (name, constraint, ", ".join(sorted(versions, key=parse_version))))
        chosen[name] = version
        why[name] = parent
        for dep, c in (info["versions"][version].get("dependencies") or {}).items():
            queue.append((dep, c, "%s@%s" % (name, version)))
    return chosen


def install_resolved(hub, project, chosen, out):
    folder = os.path.join(project, PACKAGES_DIR)
    os.makedirs(folder, exist_ok=True)
    lock = {}
    for name, version in sorted(chosen.items()):
        target = os.path.join(folder, name)
        current = None
        if os.path.exists(os.path.join(target, MANIFEST)):
            try:
                current = read_manifest(target)["version"]
            except PackageError:
                current = None
        expected = hub.package(name)["versions"][version]["sha256"]
        if current == version:
            out.write("  %s@%s (already installed)\n" % (name, version))
        else:
            data = hub.request("GET", "/api/packages/%s/%s/download" % (name, version), raw=True)
            if sha256(data) != expected:
                raise PackageError("The download of %s@%s is damaged (checksum does not match)."
                                   % (name, version))
            if os.path.exists(target):
                shutil.rmtree(target)
            extract(data, target)
            out.write("  + %s@%s\n" % (name, version))
        lock[name] = {"version": version, "sha256": expected}
    write_json(os.path.join(project, LOCKFILE), {"hub": hub.url, "packages": lock})


# ----------------------------------------------------------------- commands

def find_project(start=None):
    folder = os.path.abspath(start or os.getcwd())
    while True:
        if os.path.exists(os.path.join(folder, MANIFEST)):
            return folder
        parent = os.path.dirname(folder)
        if parent == folder:
            return None
        folder = parent


def cmd_init(args, out):
    folder = os.getcwd()
    path = os.path.join(folder, MANIFEST)
    if os.path.exists(path):
        out.write("be.json already exists here.\n")
        return 1
    name = re.sub(r"[^a-z0-9_-]", "-", os.path.basename(folder).lower()).strip("-_") or "my-package"
    if not name[0].isalpha():
        name = "be-" + name
    name = name[:40]
    author = load_config().get("user", "")
    data = {"name": name, "version": "1.0.0", "description": "", "author": author,
            "license": "MIT", "main": "main.be", "keywords": [], "dependencies": {}}
    write_json(path, data)
    made = ["be.json"]
    if not os.path.exists(os.path.join(folder, "main.be")):
        with open(os.path.join(folder, "main.be"), "w", encoding="utf-8") as f:
            f.write("# %s - a BE package\n# Others use it with:  anao \"%s\"\n\n"
                    "kaj salam(naam) {\n    ferot \"Hello {naam}!\"\n}\n" % (name, name))
        made.append("main.be")
    if not os.path.exists(os.path.join(folder, "README.md")):
        with open(os.path.join(folder, "README.md"), "w", encoding="utf-8") as f:
            f.write("# %s\n\nWhat this package does.\n\n## Install\n\n```\nbe pkg install %s\n```\n\n"
                    "## Use\n\n```\nanao \"%s\"\ndekhao salam(\"Rina\")\n```\n" % (name, name, name))
        made.append("README.md")
    out.write("Made %s. Edit be.json to add a description.\n" % ", ".join(made))
    return 0


def cmd_pack(args, out):
    project = find_project()
    if not project:
        raise PackageError("No be.json found. Run: be pkg init")
    manifest, data = pack(project)
    dist = os.path.join(project, "dist")
    os.makedirs(dist, exist_ok=True)
    path = os.path.join(dist, "%s-%s.bepkg" % (manifest["name"], manifest["version"]))
    with open(path, "wb") as f:
        f.write(data)
    out.write("Packed %s (%.1f KB)\n" % (os.path.relpath(path), len(data) / 1024))
    return 0


def _account(args, out, register):
    url = hub_url(args.hub)
    username = args.username or input("Username: ").strip()
    password = args.password or getpass.getpass("Password: ")
    hub = Hub(url)
    result = hub.request("POST", "/api/register" if register else "/api/login",
                         {"username": username, "password": password})
    cfg = load_config()
    cfg.setdefault("tokens", {})[url] = result["token"]
    cfg["user"] = username
    save_config(cfg)
    out.write("%s as %s on %s\n" % ("Registered and logged in" if register else "Logged in", username, url))
    return 0


def cmd_publish(args, out):
    project = find_project()
    if not project:
        raise PackageError("No be.json found. Run: be pkg init")
    url = hub_url(args.hub)
    token = load_config().get("tokens", {}).get(url)
    if not token:
        raise PackageError("Log in first: be pkg login   (or make an account: be pkg register)")
    manifest, data = pack(project)
    result = Hub(url, token).request("POST", "/api/publish",
                                     {"archive": base64.b64encode(data).decode("ascii")})
    out.write("Published %s@%s to %s\n" % (result["name"], result["version"], url))
    out.write("Others can now run: be pkg install %s\n" % result["name"])
    return 0


def cmd_install(args, out):
    project = find_project() or os.getcwd()
    manifest_path = os.path.join(project, MANIFEST)
    if os.path.exists(manifest_path):
        manifest = read_manifest(project)
    else:
        name = re.sub(r"[^a-z0-9_-]", "-", os.path.basename(project).lower()).strip("-_")
        manifest = {"name": name if NAME_RE.match(name or "") else "my-project", "version": "1.0.0",
                    "main": "main.be", "dependencies": {}}
    deps = dict(manifest.get("dependencies", {}))
    new = [split_spec(s) for s in args.packages]
    hub = Hub(hub_url(args.hub))
    for name, constraint in new:
        if name == manifest.get("name"):
            raise PackageError("A package can't install itself.")
        deps[name] = constraint
    locked = {}
    lock_path = os.path.join(project, LOCKFILE)
    if os.path.exists(lock_path):
        try:
            with open(lock_path, encoding="utf-8") as f:
                locked = {k: v["version"] for k, v in json.load(f).get("packages", {}).items()}
        except (ValueError, KeyError, AttributeError):
            locked = {}
    for name, _c in new:
        locked.pop(name, None)
    if not deps:
        out.write("Nothing to install. Example: be pkg install mathkit\n")
        return 0
    chosen = resolve(hub, deps, locked)
    out.write("Installing into %s/\n" % PACKAGES_DIR)
    install_resolved(hub, project, chosen, out)
    for name, constraint in new:
        manifest.setdefault("dependencies", {})[name] = (
            "^" + chosen[name] if constraint in ("*", "latest") else constraint)
    write_json(manifest_path, manifest)
    if new:
        out.write("Use it in your code:  anao \"%s\"\n" % new[0][0])
    return 0


def cmd_remove(args, out):
    project = find_project()
    if not project:
        raise PackageError("No be.json found here.")
    manifest = read_manifest(project)
    for name in args.packages:
        removed = manifest.get("dependencies", {}).pop(name, None)
        target = os.path.join(project, PACKAGES_DIR, name)
        if os.path.isdir(target):
            shutil.rmtree(target)
            removed = True
        out.write(("Removed %s\n" if removed else "%s was not installed\n") % name)
    write_json(os.path.join(project, MANIFEST), manifest)
    lock_path = os.path.join(project, LOCKFILE)
    if os.path.exists(lock_path):
        with open(lock_path, encoding="utf-8") as f:
            lock = json.load(f)
        for name in args.packages:
            lock.get("packages", {}).pop(name, None)
        write_json(lock_path, lock)
    return 0


def cmd_list(args, out):
    project = find_project() or os.getcwd()
    folder = os.path.join(project, PACKAGES_DIR)
    names = sorted(os.listdir(folder)) if os.path.isdir(folder) else []
    if not names:
        out.write("No packages installed. Try: be pkg search\n")
        return 0
    for name in names:
        try:
            m = read_manifest(os.path.join(folder, name))
            out.write("  %-20s %-10s %s\n" % (name, m["version"], m.get("description", "")))
        except PackageError:
            out.write("  %-20s (broken: no be.json)\n" % name)
    return 0


def cmd_search(args, out):
    hub = Hub(hub_url(args.hub))
    q = " ".join(args.query)
    from urllib.parse import quote
    results = hub.request("GET", "/api/packages?q=%s" % quote(q))["packages"]
    if not results:
        out.write("No packages found%s.\n" % (" for '%s'" % q if q else ""))
        return 0
    for s in results:
        out.write("  %-20s %-10s %s\n" % (s["name"], s["latest"], s["description"]))
    return 0


def cmd_info(args, out):
    hub = Hub(hub_url(args.hub))
    info = hub.package(args.name)
    latest = info["latest"]
    v = info["versions"][latest]
    out.write("%s %s\n%s\n\n" % (info["name"], latest, v.get("description", "")))
    out.write("  owner:        %s\n  license:      %s\n  versions:     %s\n  dependencies: %s\n"
              % (info["owner"], v.get("license") or "-",
                 ", ".join(sorted(info["versions"], key=parse_version)),
                 ", ".join("%s %s" % kv for kv in (v.get("dependencies") or {}).items()) or "none"))
    out.write("\nInstall:  be pkg install %s\nUse:      anao \"%s\"\n" % (info["name"], info["name"]))
    return 0


def main(argv, out=None):
    import argparse
    out = out or sys.stdout
    p = argparse.ArgumentParser(prog="be pkg", description="Use and share BE packages")
    p.add_argument("--hub", help="package hub address (default %s)" % DEFAULT_HUB)
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("init")
    sub.add_parser("pack")
    for name in ("register", "login"):
        a = sub.add_parser(name)
        a.add_argument("--username")
        a.add_argument("--password")
    sub.add_parser("publish")
    a = sub.add_parser("install")
    a.add_argument("packages", nargs="*")
    a = sub.add_parser("remove")
    a.add_argument("packages", nargs="+")
    sub.add_parser("list")
    a = sub.add_parser("search")
    a.add_argument("query", nargs="*")
    a = sub.add_parser("info")
    a.add_argument("name")
    # allow --hub after the command too
    hub_opt = None
    if "--hub" in argv:
        i = argv.index("--hub")
        if i + 1 < len(argv):
            hub_opt = argv[i + 1]
            argv = argv[:i] + argv[i + 2:]
    args = p.parse_args(argv)
    if hub_opt:
        args.hub = hub_opt
    if not args.cmd:
        out.write(__doc__.strip() + "\n")
        return 0
    try:
        if args.cmd == "init":
            return cmd_init(args, out)
        if args.cmd == "pack":
            return cmd_pack(args, out)
        if args.cmd in ("register", "login"):
            return _account(args, out, args.cmd == "register")
        return {"publish": cmd_publish, "install": cmd_install, "remove": cmd_remove,
                "list": cmd_list, "search": cmd_search, "info": cmd_info}[args.cmd](args, out)
    except PackageError as e:
        sys.stderr.write("Package error: %s\n" % e)
        return 1
