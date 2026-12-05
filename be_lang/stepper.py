"""`be step file.be` — run a program one line at a time.

Before each line BE shows the line and waits for Enter, so you can guess
what it will do. After the line it shows every variable that changed.
This is the easiest way to *see* how a program works.
"""

import sys

from . import nodes as N
from .values import BeFunction, BeClass, Builtin, show

# For these the lines inside are shown one by one, so no summary after.
COMPOUND = (N.If, N.While, N.Repeat, N.ForRange, N.ForEach, N.Try)


class StopStepping(Exception):
    pass


class Stepper:
    def __init__(self, out=None, pause=True, color=False, ask=input):
        self.out = out or sys.stdout
        self.pause = pause
        self.color = color
        self.ask = ask
        self.snapshots = []
        self.count = 0

    def paint(self, text, code):
        return "\033[%sm%s\033[0m" % (code, text) if self.color else text

    @staticmethod
    def visible(env):
        out = {}
        for name, value in env.vars.items():
            if name.startswith("__") or name == "ei":
                continue
            if isinstance(value, (BeFunction, BeClass, Builtin)):
                continue
            out[name] = show(value, nested=True)
        return out

    def before(self, stmt, env, interp):
        self.count += 1
        source = interp.module_stack[-1][1] if interp.module_stack else ""
        lines = source.splitlines()
        text = lines[stmt.line - 1].strip() if stmt.line and stmt.line <= len(lines) else ""
        depth = interp.call_depth
        indent = "  " * depth
        self.out.write(self.paint("%s-> line %d: %s" % (indent, stmt.line or 0, text), "36") + "\n")
        self.out.flush()
        if self.pause:
            try:
                answer = self.ask(self.paint("%s   [Enter] next   c = run to the end   q = quit " % indent, "2"))
            except EOFError:
                answer = "c"
            answer = (answer or "").strip().lower()
            if answer == "q":
                raise StopStepping()
            if answer == "c":
                self.pause = False
        self.snapshots.append((stmt, self.visible(env)))

    def after(self, stmt, env, interp):
        # drop snapshots of lines that jumped out early (thamo, ferot ...)
        while self.snapshots and self.snapshots[-1][0] is not stmt:
            self.snapshots.pop()
        if not self.snapshots:
            return
        _stmt, old = self.snapshots.pop()
        if isinstance(stmt, COMPOUND):
            return
        new = self.visible(env)
        indent = "  " * interp.call_depth
        for name, value in new.items():
            if old.get(name) != value:
                self.out.write(self.paint("%s   %s = %s" % (indent, name, value), "33") + "\n")
        self.out.flush()

    def loop_var(self, name, value, interp):
        indent = "  " * interp.call_depth
        self.out.write(self.paint("%s   (next round: %s = %s)" % (indent, name, show(value, True)), "35") + "\n")

    def call(self, name, params, args, interp):
        indent = "  " * interp.call_depth
        inner = ", ".join("%s = %s" % (p, show(a, True)) for (p, _d), a in zip(params, args))
        self.out.write(self.paint("%s   kaj %s(%s) starts" % (indent, name or "", inner), "35") + "\n")

    def returned(self, name, value, interp):
        indent = "  " * interp.call_depth
        self.out.write(self.paint("%s   kaj %s gives back %s" % (indent, name or "", show(value, True)), "35") + "\n")
