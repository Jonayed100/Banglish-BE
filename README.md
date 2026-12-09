# BE — the Banglish programming language

**BE 4.0.0** — created by **Jonayed Hossain**.

BE lets you write code with Bangla words typed in English letters.
Everything BE prints to you (results, errors, help) is in simple English.

```be
dhoro naam = jiggesh("What is your name? ")
dekhao "Hello {naam}!"

jodi lomba(naam) > 5 {
    dekhao "What a long name!"
} nahole {
    dekhao "Nice and short."
}
```

BE is a full ecosystem:

| Part | What it is | Start it |
|---|---|---|
| **BE Language** | the language, its engine, 38 built-in functions, apps and websites | `./be run file.be` |
| **BE Studio** | a code editor for BE that opens in your browser | `./be studio` |
| **BE Playground** | the online version anyone can use: **https://banglish-be.onrender.com** | `./be playground` |
| **BE Package Hub** | a website to share BE libraries + the `be pkg` command | `./be hub` |
| **BE for VS Code** | colors, live errors, hover help, Run button | `vscode-be/` |
| **Lessons** | 14 lessons that check your answers | `./be learn` |

Nothing to install: BE only needs Python 3, which your Mac already has.

### Install with pip (any computer with Python 3.8+)

```
pip install be-lang
be learn          # copies the 14 lessons to ./be-lessons and shows them
be studio         # opens BE Studio in your browser
```

---

## Start in 1 minute (Mac, VS Code)

1. Open this folder in VS Code (**File → Open Folder… → Projects → banglish-be**).
   If a blue *Restricted Mode* bar shows, click **Manage → Trust**.
2. Open the terminal: **Terminal → New Terminal**.
3. Type:

   ```
   ./be run examples/01_hello.be
   ```

Then try the editor made for BE:

```
./be studio
```

Your browser opens **BE Studio**: files on the left, your code in the middle,
a **Run** button, a **Step** button that shows every variable change, the
lessons with a **Check lesson** button, and a **Words** panel with every BE
word. Mistakes get a red line while you type. Stop it with Ctrl+C in the terminal.

---

## What makes BE easy to learn

| Feature | How to use it | Why it helps |
|---|---|---|
| **14 lessons with auto-checking** | `./be learn`, then `./be check 1` (or the Lessons tab in Studio) | One idea at a time; BE tells you if your answer is right and shows what is different if not. |
| **Friendly errors** | just run your code | Every error shows the line, a `^` under the mistake, *Did you mean*, a *Try* example and a code. |
| **Error lessons** | `./be explain E05` | A wrong and a right example for every error. |
| **Watch code run** | `./be step file.be` or **Step** in Studio | Runs one line at a time and shows every variable that changes. |
| **English → BE hints** | type `print` by mistake | BE says *Did you mean: dekhao*. Works for 130+ Python/JavaScript words. |
| **Word dictionary** | `./be words`, `./be words print` | Every BE word with its English meaning and an example. |
| **Try code instantly** | `./be` | Type a line, see the answer. |
| **Starter files** | `./be new game` | Makes `game.be` with a working program to change. |

### Language rules that remove beginner traps

- **Code in Banglish, results in English.** You write `sotti`, `mittha`, `kichuna`; BE shows `true`, `false`, `null`.
- **One spelling per word, always small letters.** `Dekhao` gets a hint to write `dekhao`.
- **`dhoro` the first time, never again.** A typo like `scroe = 5` is caught instead of making a new variable.
- **Numbers from `jiggesh` are numbers.** If the user types `5`, you get 5, so `a + b` adds.
- **`text + anything` joins.** `"Age: " + 20` works. `{ }` inside text also works: `"Age: {boyosh}"`.
- **Exact division.** `7 / 2` is `3.5`, and `10 / 2` shows `5`.
- **Loops include both ends.** `ghuro i = 1 theke 5` counts 1 to 5.
- **Use a `kaj` before or after you write it.** Order does not matter.
- **`jodi x = 5` is caught** with *use == to compare*. Python-style `:` blocks are caught too.

---

## Apps and websites

**A desktop app** (`examples/11_counter_app.be`):

```be
dhoro w = janala("Counter", 360, 220)
dhoro lekha_ti = w.lekha("0")
dhoro gona = 0
w.botam("+1", kaj () {
    gona += 1
    lekha_ti.bodlao(gona)
})
```

**A website** (`examples/12_website.be`), then open http://localhost:8000:

```be
dhoro site = website()
site.pata("/", kaj (r) { ferot "<h1>Assalamu alaikum!</h1>" })
site.pata("/hello/:naam", kaj (r) { ferot "Hello {r.ongsho["naam"]}" })
site.pata("/api", kaj (r) { ferot {"ok": sotti} })      # a dictionary is sent as JSON
site.chalao(8000)
```

**An online game** (`examples/13_kata_kuti_online.be`): Kata-Kuti (tic-tac-toe)
for two players on different phones or computers. `site.chalao(8000, sotti)` lets
everyone on the same Wi-Fi join; on Render it is online for everyone.

Windows use Python's tkinter. If `./be run examples/11_counter_app.be` says
tkinter is missing, install it once: `brew install python-tk`.

---

## Packages: BE Package Hub

Share code between projects and with other people.

```
./be hub                       # start the hub website at http://localhost:7100
```

In a package folder:

```
be pkg init                    # makes be.json, main.be, README.md
be pkg register                # make an account on the hub (once)
be pkg publish                 # share it
```

In any project:

```
be pkg install mathkit         # downloads into be_packages/, saves be.json and be-lock.json
```

```be
anao "mathkit"
dekhao borgo(5)
```

More: `be pkg` (all commands), and the **Publish** page on the hub.
The hub checks names, owners, versions, sizes and unsafe file paths, and never runs package code.

---

## Online playground

**https://banglish-be.onrender.com** - write and run BE right in the browser.
It has examples, a Share button that puts your code in the link, and safe limits:
no files, no Python, 5 seconds per run.

The playground is a static website (the `playground/` folder). The real BE engine
runs inside the visitor's browser with [Pyodide](https://pyodide.org) (Python for the
browser), so there is no server to wake up: it opens instantly at any time and is
free to host. The first Run downloads Python once (a few seconds); after that the
browser keeps it.

After changing anything in `be_lang/` or `examples/`, rebuild it:

```
python tools/build_playground.py
```

(The tests check that you did.) `./be playground` still runs the same playground on
this computer with a small server (http://localhost:8080).

---

## BE for VS Code

Cmd+Shift+P → **Developer: Install Extension from Location…** → choose `vscode-be`.
You get colors, live red underlines from the real BE parser, hover help for
every BE word, completion, snippets (type `jodi` + Tab) and a ▶ Run button.
Without the extension you can still press **Cmd+Shift+B** → **BE: Run this file**.

---

## All commands

```
./be run file.be        run a program        (./be file.be works too)
./be step file.be       run one line at a time and watch the variables
./be                    type BE code and see answers right away
./be learn              list lessons and your progress
./be learn 3            show lesson 3
./be check 3            check your answer for lesson 3
./be words              all BE words
./be words dekhao       help for one word (English works: ./be words print)
./be explain E05        explain an error code
./be new game           make game.be with a starter program
./be studio             open BE Studio in your browser
./be playground         run the BE Playground
./be pkg ...            use and share packages
./be hub                run the BE Package Hub
./be version
```

Want `be` without `./` in any folder? Run once here: `pip3 install -e .`

---

## BE in one page

See **[CHEATSHEET.md](CHEATSHEET.md)** for every word, or run `./be words`.

| BE | English | Example |
|---|---|---|
| `dhoro` | let / new variable | `dhoro taka = 500` |
| `dekhao` | print | `dekhao "Hello", naam` |
| `jodi` / `nahole` | if / else | `jodi x > 5 { ... } nahole { ... }` |
| `ghuro ... bar` | repeat | `ghuro 3 bar { ... }` |
| `ghuro i = 1 theke 10` | for loop | `ghuro i = 1 theke 10 dhap 2 { ... }` |
| `protiti x list theke` | for each | `protiti fol fruits theke { ... }` |
| `jotokkhon` | while | `jotokkhon x < 10 { ... }` |
| `thamo` / `agao` | break / continue | |
| `kaj` / `ferot` | function / return | `kaj jog(a, b) { ferot a + b }` |
| `shreni` / `ei` / `upor` | class / this / super | `shreni Manush { kaj shuru(naam) { ei.naam = naam } }` |
| `chesta` / `nahole` / `chhuro` | try / catch / throw | `chesta { ... } nahole bhul { ... }` |
| `anao` | import a file or package | `anao "helper.be"`, `anao "mathkit"` |
| `sotti` / `mittha` / `kichuna` | true / false / null | |
| `ebong` / `othoba` / `na` / `moddhe` | and / or / not / in | |

---

## Folder map

```
banglish-be/
├── be                     the command you run (./be ...)
├── be_lang/               BE itself (Python, no extra packages)
│   ├── lexer.py           reads text into words and symbols
│   ├── parser.py          understands the grammar, catches mistakes early
│   ├── interpreter.py     runs the program
│   ├── builtins.py        lomba, jukto, shajao ... and janala, website
│   ├── web.py             websites (website, pata, chalao)
│   ├── gui.py             desktop apps (janala, botam, lekha ...)
│   ├── errors.py          friendly errors and `be explain`
│   ├── words.py           every BE word + English hints
│   ├── stepper.py         `be step`
│   ├── learn.py           `be learn` and `be check`
│   ├── studio.py          BE Studio and BE Playground server
│   ├── studio_static/     the Studio page
│   ├── packages.py        package rules (be.json, versions, safe archives)
│   ├── pkgcli.py          `be pkg`
│   ├── hub.py             BE Package Hub website and API
│   ├── repl.py            typing code line by line
│   └── cli.py             the `be` command
├── learn/                 14 lessons (README.md + exercise.be + expected.txt)
├── examples/              13 programs: calculator, games, classes, an app, a website, an online game
├── tests/                 automatic tests: python3 -m unittest discover tests
├── vscode-be/             the VS Code extension
├── .vscode/               VS Code tasks (Cmd+Shift+B) and settings
├── render.yaml            settings to put the playground online
├── CHEATSHEET.md
├── ROADMAP.md
└── README.md
```

## License

MIT — Copyright (c) 2026 Jonayed Hossain. See [LICENSE](LICENSE).
