# Project Aethrix ecosystem (preview)

This repository keeps the BE language runtime and adds a small, working project-tooling layer.

## Requirements

- Python 3.11 or newer
- pip

## Install from this source checkout

```bash
python -m pip install -e ".[dev]"
```

## Create and run a project

```bash
aethrix init hello-world
cd hello-world
aethrix run
aethrix test
```

A project contains `aethrix.toml`, `src/main.be`, `tests/`, and `packages/`.

## Local packages

A local package folder must contain `be-package.json` and its `.be` source files. Example:

```json
{
  "name": "math-tools",
  "version": "0.1.0",
  "main": "main.be"
}
```

Install it with `aethrix package add ../math-tools`, list dependencies with `aethrix package list`, then import it from BE using `anao "packages/math-tools/main.be"`.

## Preview limitations

The package manager currently installs local folders only. It has no online registry, dependency resolver, lockfile, signature verification, or automatic upgrades. `aethrix test` treats each `.be` file in `tests/` as an executable test program; assertions are written using normal BE conditionals and `chhuro`. It is not yet a unit-testing framework. This tooling does not add a compiler, VM, native mobile toolchain, cloud hosting, database framework, or AI framework.
