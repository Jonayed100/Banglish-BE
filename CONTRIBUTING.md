# Contributing to BE

Thank you for helping improve the Banglish programming language.

## Before opening a pull request

1. Open an issue describing the bug or proposed change.
2. Keep changes focused and explain any user-visible language changes.
3. If a feature affects both runtimes, update the Python and browser
   JavaScript implementations and add parity tests.
4. Update the relevant documentation and examples.
5. Run the test suite:

   ```bash
   python -m pip install -e ".[dev]"
   python -m pytest -q
   ```

6. If you change generated Playground or VS Code assets, inspect
   `tools/sync.py` and regenerate them using the project workflow rather than
   editing generated files by hand.

## Language compatibility

Avoid silently changing established BE syntax or behavior. Document breaking
changes and discuss them before implementation. The language specification in
`docs/SPECIFICATION.md` is a draft and may change.

## Pull requests

Include a concise summary, the reason for the change, tests performed, and any
known limitations. Do not include credentials, private datasets, or generated
build artifacts unless they are required.
