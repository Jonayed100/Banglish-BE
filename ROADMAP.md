# BE roadmap

## Done in BE 4.0.0

**BE Language**
- Lexer, parser, syntax tree and interpreter (Python 3.8+, no extra packages)
- Every BE 3.1 keyword: dhoro, dekhao, jodi/tahole/nahole, ghuro/bar/theke/porjonto/dhap,
  protiti, jotokkhon, thamo, agao, kaj, ferot, shreni, ei, upor, anao, chesta, chhuro,
  sotti, mittha, kichuna, ebong, othoba, na, moddhe
- 38 built-in functions (text, lists, math, dictionaries, JSON, files, Python libraries)
- Desktop apps with `janala` (tkinter) and websites with `website()`
- Imports of files and packages with `anao`
- Friendly errors with codes E01-E26, *Did you mean*, *Try* and `be explain`
- `be step` (line by line), REPL, `be words`, `be new`

**Learning**
- 14 lessons with automatic checking and progress
- 12 example programs

**BE Studio** (`be studio`)
- Browser editor for a folder: file tree, highlighting, live error checking,
  autocomplete with snippets, Run / Step, input for `jiggesh`, Problems panel,
  lessons with Check, a searchable Words panel

**BE Playground** (`be playground`)
- Online editor with examples and Share links; programs run in a separate,
  time-limited process with files, Python and imports turned off
- `render.yaml` for deploying

**BE Package Hub** (`be hub`, `be pkg`)
- Accounts (hashed passwords, tokens), publish, search, package pages, versions
- Owner-only publishing, look-alike names refused, immutable versions,
  size limits, safe archive checks, audit log, rate limits
- `be pkg init / install / remove / list / search / info / pack / publish / register / login`
- Version rules (^ ~ >= exact *), dependency resolution, lock file, checksums

**BE for VS Code** (`vscode-be/`)
- Colors, live diagnostics from the real parser, hover help, completion,
  snippets, Run/Step buttons, Cmd+Enter

**Quality**
- 47 automatic tests (language, errors, lessons, apps, websites, packages, studio)

## Next ideas

- Put the Playground and the Package Hub online (needs hosting and a domain)
- A bytecode compiler + virtual machine for faster programs
- A Language Server (LSP) so other editors get BE support too
- Installers (.pkg for Mac, .exe for Windows) so beginners don't need the terminal
- A step-by-step debugger with breakpoints inside BE Studio
- Lessons 15+ for apps, websites and packages
- More standard library: dates, HTTP requests, a simple database
