"""`be` with no file: type BE code and see the answer right away."""

from . import __version__
from .errors import BeError, format_error
from .interpreter import Interpreter

HELP = """Type BE code and press Enter. Examples:
    dekhao "Hello"
    dhoro x = 5
    x * 2
A block with { can go over many lines; BE waits until it is closed with }.

Commands:
    .words        all BE words
    .words dekhao help for one word
    .clear        forget all variables
    .exit         leave (or press Ctrl+D)
"""


def needs_more(source):
    """True while a { ( or [ or text is still open."""
    depth = 0
    quote = None
    i = 0
    while i < len(source):
        ch = source[i]
        if quote:
            if ch == "\\":
                i += 1
            elif ch == quote or ch == "\n":
                quote = None
        elif ch == "#":
            while i < len(source) and source[i] != "\n":
                i += 1
        elif ch in "\"'":
            quote = ch
        elif ch in "{([":
            depth += 1
        elif ch in "})]":
            depth -= 1
        i += 1
    return depth > 0


def repl(color=False):
    from .cli import words_text
    print("BE %s  -  the Banglish programming language" % __version__)
    print("Type .help for help, .exit to leave.")
    interp = Interpreter()
    interp.echo_exprs = True
    buf = []
    empty_lines = 0
    while True:
        try:
            line = input("be> " if not buf else "... ")
        except EOFError:
            print()
            return 0
        except KeyboardInterrupt:
            print()
            buf = []
            continue
        cmd = line.strip()
        if not buf:
            if cmd in (".exit", ".quit", "exit", "quit"):
                return 0
            if cmd == ".help":
                print(HELP)
                continue
            if cmd.startswith(".words"):
                print(words_text(cmd[6:].strip() or None, color))
                continue
            if cmd == ".clear":
                interp = Interpreter()
                interp.echo_exprs = True
                print("All variables are forgotten.")
                continue
            if not cmd:
                continue
        buf.append(line)
        source = "\n".join(buf)
        if needs_more(source):
            empty_lines = empty_lines + 1 if not cmd else 0
            if empty_lines < 2:
                continue
        buf = []
        empty_lines = 0
        try:
            interp.module_stack = []
            interp.run_module(source, "<be>", interp.globals)
        except BeError as e:
            print(format_error(e, color=color))
        except KeyboardInterrupt:
            print("\nStopped.")
