import json
from pathlib import Path
from aethrix.cli import init_project, find_project


def test_init_creates_project(tmp_path):
    assert init_project("demo", tmp_path) == 0
    root = tmp_path / "demo"
    assert (root / "aethrix.toml").is_file()
    assert (root / "src" / "main.be").is_file()
    assert (root / "tests" / "test_smoke.be").is_file()


def test_find_project_walks_parents(tmp_path, monkeypatch):
    root = tmp_path / "demo"
    root.mkdir()
    (root / "aethrix.toml").write_text('[project]\nname="demo"\n', encoding="utf-8")
    child = root / "src"
    child.mkdir()
    monkeypatch.chdir(child)
    assert find_project() == root
