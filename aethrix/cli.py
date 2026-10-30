"""Aethrix project and package-management command line."""
from __future__ import annotations
import argparse
import json
import os
import shutil
import sys
import tomllib
from pathlib import Path

from be.cli import run_file
from be import __version__ as BE_VERSION

MANIFEST = "aethrix.toml"


def find_project(start: Path | None = None) -> Path | None:
    here = (start or Path.cwd()).resolve()
    for parent in (here, *here.parents):
        if (parent / MANIFEST).is_file():
            return parent
    return None


def load_manifest(root: Path) -> dict:
    with (root / MANIFEST).open("rb") as f:
        return tomllib.load(f)


def init_project(name: str, destination: Path) -> int:
    root = destination.resolve() / name
    if root.exists():
        print(f"Error: {root} already exists", file=sys.stderr)
        return 1
    (root / "src").mkdir(parents=True)
    (root / "tests").mkdir()
    (root / "packages").mkdir()
    (root / "src" / "main.be").write_text(
        'dhoro nam = "Banglish"\ndekhao "Hello from {nam}!"\n', encoding="utf-8"
    )
    (root / "tests" / "test_smoke.be").write_text(
        'dhoro jogfol = 2 + 3\njodi jogfol != 5 {\n    chhuro "Expected 2 + 3 to equal 5"\n}\ndekhao "Smoke test passed"\n', encoding="utf-8"
    )
    (root / MANIFEST).write_text(
        f'[project]\nname = "{name}"\nversion = "0.1.0"\ndescription = "A Banglish (BE) application"\n\n[dependencies]\n', encoding="utf-8"
    )
    (root / "README.md").write_text(
        f"# {name}\n\nA project built with Banglish (BE).\n\n## Run\n\n```bash\naethrix run\n```\n\n## Test\n\n```bash\naethrix test\n```\n", encoding="utf-8"
    )
    print(f"Created {root}\nNext: cd {name} && aethrix run")
    return 0


def project_run(file: str | None) -> int:
    root = find_project()
    if root is None:
        print(f"No {MANIFEST} found. Run `aethrix init <name>` first.", file=sys.stderr)
        return 2
    target = (root / (file or "src/main.be")).resolve()
    if not target.is_relative_to(root):
        print("Refusing to run a path outside the project.", file=sys.stderr)
        return 2
    return run_file(str(target))


def project_test() -> int:
    root = find_project()
    if root is None:
        print(f"No {MANIFEST} found. Run `aethrix init <name>` first.", file=sys.stderr)
        return 2
    tests = sorted((root / "tests").glob("**/*.be"))
    if not tests:
        print("No BE test files found in tests/.")
        return 0
    failed = []
    for test in tests:
        print(f"\n==> {test.relative_to(root)}")
        code = run_file(str(test))
        if code:
            failed.append(test)
    print(f"\n{len(tests)-len(failed)} passed, {len(failed)} failed")
    return 1 if failed else 0


def package_add(path_text: str) -> int:
    root = find_project()
    if root is None:
        print(f"No {MANIFEST} found. Run `aethrix init <name>` first.", file=sys.stderr)
        return 2
    source = Path(path_text).expanduser().resolve()
    if not source.is_dir():
        print("This preview package manager currently installs local package folders only.", file=sys.stderr)
        return 2
    manifest_path = source / "be-package.json"
    if not manifest_path.is_file():
        print("Package folder must contain be-package.json.", file=sys.stderr)
        return 2
    try:
        meta = json.loads(manifest_path.read_text(encoding="utf-8"))
        name = meta["name"]
        if not isinstance(name, str) or not name.replace("-", "").replace("_", "").isalnum():
            raise ValueError("invalid package name")
    except (ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"Invalid be-package.json: {exc}", file=sys.stderr)
        return 2
    dest = root / "packages" / name
    if dest.exists():
        print(f"Package already installed: {name}", file=sys.stderr)
        return 1
    shutil.copytree(source, dest, ignore=shutil.ignore_patterns(".git", "__pycache__", ".DS_Store"))
    manifest = load_manifest(root)
    deps = manifest.get("dependencies", {})
    deps[name] = str(meta.get("version", "0.0.0"))
    lines = [f'[project]\nname = "{manifest.get("project", {}).get("name", root.name)}"\nversion = "{manifest.get("project", {}).get("version", "0.1.0")}"\n']
    desc = manifest.get("project", {}).get("description")
    if desc:
        lines[0] += f'description = {json.dumps(desc)}\n'
    lines.append("[dependencies]\n")
    for dep, ver in sorted(deps.items()):
        lines.append(f'{json.dumps(dep)} = {json.dumps(str(ver))}\n')
    (root / MANIFEST).write_text("\n".join(lines), encoding="utf-8")
    print(f"Installed local package {name} into packages/{name}")
    print(f'Import its entry file in BE with: anao "packages/{name}/{meta.get("main", "main.be")}"')
    return 0


def package_list() -> int:
    root = find_project()
    if root is None:
        print(f"No {MANIFEST} found.", file=sys.stderr)
        return 2
    manifest = load_manifest(root)
    deps = manifest.get("dependencies", {})
    if not deps:
        print("No dependencies installed.")
        return 0
    for name, version in sorted(deps.items()):
        print(f"{name}  {version}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="aethrix", description="Project tools for Banglish (BE)")
    parser.add_argument("--version", action="version", version="Aethrix Tools 0.1.0 | BE " + BE_VERSION)
    sub = parser.add_subparsers(dest="command", required=True)
    p_init = sub.add_parser("init", help="create a BE project")
    p_init.add_argument("name")
    p_init.add_argument("--path", default=".")
    p_run = sub.add_parser("run", help="run the project entry file")
    p_run.add_argument("file", nargs="?")
    sub.add_parser("test", help="run all .be files in tests/")
    p_pkg = sub.add_parser("package", help="manage local BE packages")
    pkg_sub = p_pkg.add_subparsers(dest="package_command", required=True)
    p_add = pkg_sub.add_parser("add", help="install a local package folder")
    p_add.add_argument("path")
    pkg_sub.add_parser("list", help="list installed packages")
    args = parser.parse_args(argv)
    if args.command == "init": return init_project(args.name, Path(args.path))
    if args.command == "run": return project_run(args.file)
    if args.command == "test": return project_test()
    if args.command == "package" and args.package_command == "add": return package_add(args.path)
    if args.command == "package" and args.package_command == "list": return package_list()
    return 2

if __name__ == "__main__":
    raise SystemExit(main())
