"""Shared package rules: the be.json manifest, versions and .bepkg archives.

A BE package is a folder with a be.json file:

    {
      "name": "mathkit",
      "version": "1.0.0",
      "description": "Handy math for BE",
      "author": "Jonayed Hossain",
      "license": "MIT",
      "main": "main.be",
      "keywords": ["math"],
      "dependencies": {"textkit": "^1.0.0"}
    }

Other programs use it with:   anao "mathkit"
"""

import hashlib
import io
import json
import os
import re
import tarfile

MANIFEST = "be.json"
LOCKFILE = "be-lock.json"
PACKAGES_DIR = "be_packages"

NAME_RE = re.compile(r"^[a-z][a-z0-9_-]{1,39}$")
VERSION_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")

MAX_ARCHIVE_BYTES = 5 * 1024 * 1024        # compressed
MAX_UNPACKED_BYTES = 20 * 1024 * 1024
MAX_FILES = 500
SKIP_DIRS = {PACKAGES_DIR, "dist", "__pycache__", ".git", "node_modules"}


class PackageError(Exception):
    """A problem with a package, explained in plain English."""


# ------------------------------------------------------------------ versions

def parse_version(text):
    m = VERSION_RE.match(str(text))
    if not m:
        raise PackageError("'%s' is not a version. Use three numbers, like 1.0.0" % text)
    return tuple(int(x) for x in m.groups())


def version_text(v):
    return "%d.%d.%d" % v


def satisfies(version, constraint):
    """Does version (text) match a constraint like ^1.2.0, ~1.2.0, >=1.0.0, 1.2.3 or *?"""
    v = parse_version(version)
    c = (constraint or "*").strip()
    if c in ("*", "", "latest"):
        return True
    if c.startswith(">="):
        return v >= parse_version(c[2:].strip())
    if c.startswith("^"):
        base = parse_version(c[1:])
        if base[0] > 0:
            return v >= base and v[0] == base[0]
        return v >= base and v[0] == 0 and v[1] == base[1]
    if c.startswith("~"):
        base = parse_version(c[1:])
        return v >= base and v[:2] == base[:2]
    return v == parse_version(c)


def check_constraint(constraint):
    c = (constraint or "*").strip()
    if c in ("*", "", "latest"):
        return
    for prefix in (">=", "^", "~"):
        if c.startswith(prefix):
            parse_version(c[len(prefix):].strip())
            return
    parse_version(c)


def best_version(versions, constraint):
    ok = [v for v in versions if satisfies(v, constraint)]
    if not ok:
        return None
    return max(ok, key=parse_version)


# ------------------------------------------------------------------ manifest

def validate_manifest(data):
    if not isinstance(data, dict):
        raise PackageError("be.json must be a JSON object { ... }.")
    name = data.get("name")
    if not isinstance(name, str) or not NAME_RE.match(name):
        raise PackageError("The package name '%s' is not allowed. Use 2-40 small letters, "
                           "numbers, - or _, starting with a letter (like mathkit)." % name)
    parse_version(data.get("version", ""))
    main = data.get("main", "main.be")
    if not isinstance(main, str) or main.startswith("/") or ".." in main.split("/"):
        raise PackageError("'main' in be.json must be a file inside the package, like main.be")
    deps = data.get("dependencies", {})
    if not isinstance(deps, dict):
        raise PackageError("'dependencies' in be.json must look like {\"name\": \"^1.0.0\"}")
    for dep, constraint in deps.items():
        if not isinstance(dep, str) or not NAME_RE.match(dep):
            raise PackageError("Dependency name '%s' is not allowed." % dep)
        check_constraint(constraint)
    for key in ("description", "author", "license"):
        if key in data and not isinstance(data[key], str):
            raise PackageError("'%s' in be.json must be text." % key)
    if "keywords" in data and not (isinstance(data["keywords"], list)
                                   and all(isinstance(k, str) for k in data["keywords"])):
        raise PackageError("'keywords' in be.json must be a list of text.")
    return data


def read_manifest(folder):
    path = os.path.join(folder, MANIFEST)
    if not os.path.exists(path):
        raise PackageError("No be.json here. Make one with: be pkg init")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except ValueError as e:
        raise PackageError("be.json is not valid JSON: %s" % e)
    return validate_manifest(data)


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


# ------------------------------------------------------------------ archives

def pack(folder):
    """Make a .bepkg archive (bytes) of a package folder."""
    manifest = read_manifest(folder)
    main = os.path.join(folder, manifest.get("main", "main.be"))
    if not os.path.exists(main):
        raise PackageError("The main file %s is missing." % manifest.get("main", "main.be"))
    buf = io.BytesIO()
    count = 0
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for root, dirs, files in os.walk(folder):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
            for name in sorted(files):
                if name.startswith(".") or name.endswith(".bepkg"):
                    continue
                full = os.path.join(root, name)
                if os.path.islink(full):
                    continue
                rel = os.path.relpath(full, folder).replace(os.sep, "/")
                info = tar.gettarinfo(full, arcname=rel)
                info.uid = info.gid = 0
                info.uname = info.gname = ""
                info.mtime = 0
                with open(full, "rb") as f:
                    tar.addfile(info, f)
                count += 1
                if count > MAX_FILES:
                    raise PackageError("A package can have at most %d files." % MAX_FILES)
    data = buf.getvalue()
    if len(data) > MAX_ARCHIVE_BYTES:
        raise PackageError("The package is too big (%d KB). The limit is %d KB."
                           % (len(data) // 1024, MAX_ARCHIVE_BYTES // 1024))
    return manifest, data


def inspect_archive(data):
    """Check an archive is safe and return its be.json, without extracting anything."""
    if len(data) > MAX_ARCHIVE_BYTES:
        raise PackageError("The package is too big.")
    try:
        tar = tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")
    except (tarfile.TarError, OSError):
        raise PackageError("This is not a valid .bepkg file.")
    manifest = None
    total = 0
    with tar:
        members = tar.getmembers()
        if len(members) > MAX_FILES:
            raise PackageError("The package has too many files.")
        for m in members:
            safe_member_name(m.name)
            if not (m.isfile() or m.isdir()):
                raise PackageError("Packages may only contain normal files (found %s)." % m.name)
            total += m.size
            if total > MAX_UNPACKED_BYTES:
                raise PackageError("The package is too big when unpacked.")
            if m.name == MANIFEST:
                try:
                    manifest = json.loads(tar.extractfile(m).read().decode("utf-8"))
                except ValueError:
                    raise PackageError("be.json inside the package is not valid JSON.")
    if manifest is None:
        raise PackageError("The package has no be.json.")
    return validate_manifest(manifest)


def safe_member_name(name):
    parts = name.replace("\\", "/").split("/")
    if name.startswith("/") or ".." in parts or (parts and ":" in parts[0]):
        raise PackageError("Unsafe file path in package: %s" % name)
    return name


def extract(data, target):
    """Unpack an archive into target (after checking every path)."""
    inspect_archive(data)
    os.makedirs(target, exist_ok=True)
    real_target = os.path.realpath(target)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        for m in tar.getmembers():
            dest = os.path.realpath(os.path.join(target, safe_member_name(m.name)))
            if not (dest == real_target or dest.startswith(real_target + os.sep)):
                raise PackageError("Unsafe file path in package: %s" % m.name)
            if m.isdir():
                os.makedirs(dest, exist_ok=True)
            elif m.isfile():
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with tar.extractfile(m) as src, open(dest, "wb") as out:
                    out.write(src.read())


def sha256(data):
    return hashlib.sha256(data).hexdigest()
