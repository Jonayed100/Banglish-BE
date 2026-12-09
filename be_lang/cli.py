"""The `be` command.

    be run hello.be       run a program
    be hello.be           same as be run
    be step hello.be      run one line at a time and watch the variables
    be learn              list the lessons (be learn 3 shows lesson 3)
    be check 3            check your answer for lesson 3
    be words              all BE words with English meaning
    be words dekhao       help for one word (English words work too: be words print)
    be explain E05        a longer explanation of an error code
    be new game           make game.be with a starter program
    be                    type BE code line by line (REPL)
    be studio             open BE Studio, the BE code editor, in your browser
    be playground         run the online BE Playground
    be pkg ...            use and share packages (be pkg for help)
    be hub                run the BE Package Hub website
    be version
"""

import os
import sys
import threading

from . import __version__
from .errors import BeError, format_error, explain, _use_color
from .interpreter import Interpreter
from .words import KEYWORDS, BUILTINS_DOC, ENGLISH_HINTS, METHODS_DOC

USAGE = __doc__

GROUPS = [
    ("Basics", ["dhoro", "dekhao"]),
    ("Decisions", ["jodi", "tahole", "nahole", "ebong", "othoba", "na", "moddhe"]),
    ("Loops", ["ghuro", "bar", "theke", "porjonto", "dhap", "protiti", "jotokkhon", "thamo", "agao"]),
    ("Functions", ["kaj", "ferot"]),
    ("Classes", ["shreni", "ei", "upor"]),
    ("Values", ["sotti", "mittha", "kichuna"]),
    ("Files and errors", ["anao", "chesta", "chhuro"]),
]

BUILTIN_GROUPS = [
    ("Core", ["lomba", "jiggesh", "shonkha", "lekha", "dhoron", "ache", "shomoy"]),
    ("Lists and text", ["jukto", "bad_dao", "jogfol", "shajao", "ulta", "bhag", "jora", "bodlao",
                        "boro_hater", "choto_hater", "parishkar", "kothay"]),
    ("Math", ["elomelo", "gol", "boro", "choto", "borgomul", "poromman"]),
    ("Dictionaries", ["chabi", "man"]),
    ("JSON, files and more", ["json_banao", "json_porho", "file_porho", "file_lekho", "file_jog",
                              "file_ache", "ghumao", "python"]),
    ("Apps and websites", ["janala", "website", "uttor"]),
]


def _bold(text, color):
    return "\033[1m%s\033[0m" % text if color else text


def words_text(word=None, color=False):
    if word:
        lines = []
        target = word
        if word not in KEYWORDS and word not in BUILTINS_DOC and word in ENGLISH_HINTS:
            target = ENGLISH_HINTS[word]
            lines.append("In BE, '%s' is written: %s" % (word, target))
            target = target.split()[0]
        if target in KEYWORDS:
            _kind, meaning, example = KEYWORDS[target]
            lines += [_bold(target, color) + "  (keyword)", "  Meaning: " + meaning,
                      "  Example: " + example]
            return "\n".join(lines)
        if target in BUILTINS_DOC:
            english, usage, what = BUILTINS_DOC[target]
            lines += [_bold(target, color) + "  (built-in, like %s in English)" % english,
                      "  What it does: " + what, "  Example: " + usage]
            if target not in ("janala", "website", "uttor", "python", "jiggesh", "shomoy"):
                lines.append("  Tip: for lists and text you can also write x.%s(...)" % target)
            if target in METHODS_DOC:
                owner, usage2, what2 = METHODS_DOC[target]
                lines += ["", _bold(target, color) + "  (method of a %s)" % owner,
                          "  What it does: " + what2, "  Example: " + usage2]
            return "\n".join(lines)
        if target in METHODS_DOC:
            owner, usage, what = METHODS_DOC[target]
            lines += [_bold(target, color) + "  (method of a %s)" % owner,
                      "  What it does: " + what, "  Example: " + usage]
            return "\n".join(lines)
        from .errors import suggest
        guess = suggest(word, list(KEYWORDS) + list(BUILTINS_DOC) + list(METHODS_DOC), ENGLISH_HINTS)
        msg = "'%s' is not a BE word." % word
        if guess:
            msg += " Did you mean: %s" % guess
        return msg

    out = [_bold("BE keywords", color) + "  (one spelling each, always small letters)", ""]
    for title, ws in GROUPS:
        out.append(_bold(title, color))
        for w in ws:
            _kind, meaning, example = KEYWORDS[w]
            out.append("  %-10s %-32s %s" % (w, meaning, example))
        out.append("")
    out.append(_bold("Built-in functions", color))
    out.append("")
    for title, ws in BUILTIN_GROUPS:
        out.append(_bold(title, color))
        for w in ws:
            english, usage, what = BUILTINS_DOC[w]
            out.append("  %-26s %-12s %s" % (usage, english, what))
        out.append("")
    out.append(_bold("Methods of websites and windows", color) + "  (x.method(...))")
    for w, (owner, usage, what) in METHODS_DOC.items():
        out.append("  %-40s %s" % (usage, what))
    out.append("")
    out.append("Help for one word: be words dekhao   (English works too: be words print)")
    return "\n".join(out)


STARTER = '''# {name}.be  -  my BE program
# Run it:   be run {name}.be
# Step it:  be step {name}.be

dhoro naam = jiggesh("What is your name? ")
dekhao "Hello {{naam}}! Welcome to BE."
'''


def run_file(path, step=False, auto=False, color=False):
    if not os.path.exists(path) and os.path.exists(path + ".be"):
        path += ".be"
    if not os.path.exists(path):
        sys.stderr.write("File not found: %s\n" % path)
        return 1
    with open(path, encoding="utf-8") as f:
        source = f.read()
    tracer = None
    if step:
        from .stepper import Stepper
        tracer = Stepper(out=sys.stdout, pause=not auto and sys.stdin.isatty(), color=color)
    interp = Interpreter(tracer=tracer)
    try:
        interp.run(source, path)
        if "janala" in source:
            from .gui import run_windows
            run_windows()
    except BeError as e:
        sys.stdout.flush()
        sys.stderr.write(format_error(e, color=_use_color(sys.stderr)) + "\n")
        return 1
    except KeyboardInterrupt:
        sys.stderr.write("\nStopped (Ctrl+C).\n")
        return 130
    except Exception as e:
        if type(e).__name__ == "StopStepping":
            print("Stopped.")
            return 0
        raise
    return 0


def _in_big_stack(fn):
    """Run fn in a thread with a large stack so deep recursion is safe."""
    result = {}

    def target():
        result["code"] = fn()

    try:
        threading.stack_size(256 * 1024 * 1024)
    except (ValueError, RuntimeError):
        return fn()
    t = threading.Thread(target=target)
    t.start()
    try:
        t.join()
    except KeyboardInterrupt:
        sys.stderr.write("\nStopped (Ctrl+C).\n")
        os._exit(130)
    return result.get("code", 1)


def _in_big_stack_value(fn):
    result = {}
    _in_big_stack(lambda: result.setdefault("v", fn()) and 0)
    return result.get("v")


def _run_maybe_threaded(path, color):
    """Windows (tkinter) must run on the main thread; other programs get a big stack."""
    try:
        with open(path if os.path.exists(path) else path + ".be", encoding="utf-8") as f:
            uses_window = "janala" in f.read()
    except OSError:
        uses_window = False
    if uses_window:
        return run_file(path, color=color)
    return _in_big_stack(lambda: run_file(path, color=color))


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    color = _use_color(sys.stdout)
    if not argv:
        from .repl import repl
        return repl(color)
    cmd, rest = argv[0], argv[1:]

    if cmd in ("-h", "--help", "help"):
        print(USAGE.strip())
        return 0
    if cmd in ("version", "--version", "-v"):
        print("BE %s - the Banglish programming language - by Jonayed Hossain" % __version__)
        return 0
    if cmd == "run":
        if not rest:
            print("Which file? Example: be run hello.be")
            return 1
        return _run_maybe_threaded(rest[0], color)
    if cmd == "step":
        if not rest:
            print("Which file? Example: be step hello.be")
            return 1
        auto = "--auto" in rest
        files = [r for r in rest if not r.startswith("--")]
        return run_file(files[0], step=True, auto=auto, color=color)
    if cmd == "words":
        print(words_text(rest[0] if rest else None, color))
        return 0
    if cmd == "explain":
        if not rest:
            print("Which error code? Example: be explain E05")
            return 1
        print(explain(rest[0]))
        return 0
    if cmd == "learn":
        from .learn import cmd_learn
        return cmd_learn(rest[0] if rest else None, sys.stdout, color)
    if cmd == "check":
        from .learn import cmd_check
        return cmd_check(rest[0] if rest else None, sys.stdout, color)
    if cmd == "_exec":
        import json
        from .runner import exec_request
        req = json.loads(sys.stdin.read() or "{}")
        sys.stdout.write(json.dumps(_in_big_stack_value(lambda: exec_request(req))))
        return 0
    if cmd == "_diagnose":
        import json
        from .runner import syntax_check
        sys.stdout.write(json.dumps({"error": syntax_check(sys.stdin.read())}))
        return 0
    if cmd in ("studio", "playground"):
        from .studio import main as studio_main
        return studio_main(cmd, rest)
    if cmd == "pkg":
        from .pkgcli import main as pkg_main
        return pkg_main(rest)
    if cmd == "hub":
        from .hub import main as hub_main
        return hub_main(rest)
    if cmd == "new":
        if not rest:
            print("Give a name. Example: be new game")
            return 1
        name = rest[0][:-3] if rest[0].endswith(".be") else rest[0]
        path = name + ".be"
        if os.path.exists(path):
            print("%s already exists." % path)
            return 1
        with open(path, "w", encoding="utf-8") as f:
            f.write(STARTER.format(name=os.path.basename(name)))
        print("Made %s. Run it with: be run %s" % (path, path))
        return 0
    if cmd.endswith(".be") or os.path.exists(cmd):
        return _run_maybe_threaded(cmd, color)

    from .errors import suggest
    guess = suggest(cmd, ["run", "step", "learn", "check", "words", "explain", "new", "version", "help",
                          "pkg", "hub", "studio", "playground"])
    print("Unknown command '%s'.%s" % (cmd, " Did you mean: be %s" % guess if guess else ""))
    print("Run 'be help' to see all commands.")
    return 1


def entry():
    """The `be` command installed by pip."""
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(0)


if __name__ == "__main__":
    entry()
