# Changelog

## Unreleased

**Playground**
- The online playground now runs BE inside the browser (Pyodide), so it is a static
  site that is always online, with no wake-up wait: https://banglish-be.onrender.com
- `tools/build_playground.py` builds `playground/` from BE Studio, the examples and the engine
- `be_lang/runner.py`: the run and check code shared by BE Studio, `be playground` and the browser
- Long output is cut while the program runs, not afterwards, so it can't fill the memory

## 4.0.0 - 2026-12-05

BE was rebuilt from the ground up to be easier to learn and to become a full ecosystem.

**Language**
- New engine in `be_lang/` (Python 3.8+, no extra packages)
- Friendly errors with codes E01-E26, *Did you mean*, *Try*, and `be explain`
- English words like `print` or `if` get a hint with the BE word
- `jiggesh` gives numbers when the user types a number
- `text + anything` joins as text; `7 / 2` is `3.5`
- Functions can be used before the line where they are written
- New variables need `dhoro` the first time (catches spelling mistakes)
- Desktop apps with `janala`, websites with `website()`
- `anao` loads files and installed packages

**Learning**
- 14 lessons with automatic checking (`be learn`, `be check`)
- `be step` runs a program line by line and shows the variables
- `be words`, REPL, `be new`

**Tools**
- BE Studio (`be studio`): a browser editor with live errors, autocomplete, Run, Step and lessons
- BE Playground (`be playground`): safe online playground, `render.yaml` included
- BE Package Hub (`be hub`) and `be pkg` for sharing packages
- VS Code extension with live errors, hover help and Run buttons

**Changed from 3.1**
- Path parts in websites are written `/user/:naam`
- Named inputs (`f(a = 1)`) and `dict.key` are not supported; use `dict["key"]`
- Assigning to a new name needs `dhoro`

BE 3.1.0 is still available in the git history (commit 8532d1f).
