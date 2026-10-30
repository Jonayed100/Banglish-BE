# BE 3.0.0 Quality Baseline

This file records the baseline checks performed while preparing the industry roadmap.

## Test results

- Command: `python -m pytest -q`
- Result: **147 passed**
- JavaScript parity test: passed with Node.js available.
- Node.js used in this audit environment: v22.16.0.

These results describe this audit run only. They do not replace CI checks on every supported operating system and runtime version.

## Repeat locally

From the repository root:

```bash
python -m pytest -q
```

To run the Python/JavaScript parity test alone:

```bash
python -m pytest -q -k javascript -vv
```

If Node.js is not installed, the JavaScript parity test is skipped by the test suite. Install a supported Node.js release to run it.

## Current quality gaps

- No normative, reviewed language specification yet.
- No published conformance-suite format separate from the current pytest suite.
- No documented benchmark suite and performance targets.
- No formal security model for untrusted code execution.
- Packaging and installation need clean-environment verification across supported operating systems.
