# Public release checklist

This checklist separates repository readiness from services that require the
maintainer's own accounts and actions.

## Included in this repository

- Python interpreter and command-line interface
- Browser JavaScript interpreter and static Playground
- Examples, learning material, and VS Code extension source/package
- Automated Python/Node test workflow
- GitHub Pages workflow for hosting the static Playground
- PyPI release workflow using GitHub Actions trusted publishing
- Contributor and security guidance

## Maintainer setup required

1. Create a public GitHub repository named `be-lang` (or update links and
   workflows if a different name is chosen).
2. Push this project to the default branch.
3. In GitHub, open **Settings → Pages** and set the publishing source to
   **GitHub Actions**. The `Deploy Playground` workflow will then publish the
   contents of `playground/` as a static site.
4. Create/configure the `be-lang` project on PyPI and configure its Trusted
   Publisher to this GitHub repository and the `Publish to PyPI` workflow.
5. Create a GitHub Release with a version tag such as `v3.1.1` only after
   updating the package version and confirming the release tests.
6. Confirm the PyPI page, GitHub Pages URL, and release assets from a logged-out
   browser before announcing them.
7. Publish the VS Code extension separately through the Marketplace publisher
   account. The included VSIX is a package file, not proof that the extension
   is listed in the Marketplace.

## Release checks

- Run `python -m pytest -q`.
- Build source and wheel distributions with `python -m pip install build` and
  `python -m build`.
- Install the wheel in a clean Python 3.11+ environment and run
  `be --version` plus the hello-world example.
- Test the browser Playground in a current desktop and mobile browser.
- Review `SECURITY.md`; do not offer public execution of arbitrary user code.
- Keep release notes clear about experimental features and known limitations.

## What this does not provide

A static Playground is not a hosted Python interpreter. It runs the browser
runtime included in the Playground. A public server-side code runner would need
a separately designed, isolated execution environment with strict resource and
network limits; this repository does not provide that service.
