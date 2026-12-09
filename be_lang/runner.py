"""Run BE code and answer in plain JSON-friendly dicts.

This is the part of BE Studio / BE Playground that actually runs code.
It only uses the BE engine and the standard library (no files, no
network, no subprocess), so the same code runs in three places:

    - in the child process that BE Studio starts for every Run
    - on a server (`be playground`)
    - inside the web browser, where the online playground runs BE with
      Pyodide (see playground/be-worker.js)
"""

import io
import os

from .errors import BeError, format_error
from .parser import parse
from .words import KEYWORDS, BUILTINS_DOC, METHODS_DOC

MAX_OUTPUT = 200000


class LimitedOutput(io.StringIO):
    """Keeps the first `limit` characters and quietly drops the rest,
    so a loop that prints forever can't fill up the memory."""

    def __init__(self, limit=MAX_OUTPUT):
        super().__init__()
        self.limit = limit
        self.cut = False

    def write(self, text):
        room = self.limit - self.tell()
        if len(text) > room:
            self.cut = True
            if room > 0:
                super().write(text[:room])
            return len(text)
        return super().write(text)


def error_json(e, source=None):
    if e.source is None and source is not None:
        e.source = source
    return {"kind": e.kind, "message": e.message, "line": e.line, "col": e.col,
            "length": e.length, "hint": e.hint, "fix": e.fix, "code": e.code,
            "file": os.path.basename(e.filename) if e.filename else None,
            "text": format_error(e, color=False)}


def exec_request(req):
    """Run one program. Returns {"output": text, "error": None or {...}}."""
    from .interpreter import Interpreter
    from .stepper import Stepper
    out = LimitedOutput(MAX_OUTPUT)
    code = req.get("code", "")
    filename = req.get("path") or "playground.be"
    inputs = req.get("input", "")
    lines = inputs.splitlines() if isinstance(inputs, str) else []
    tracer = Stepper(out=out, pause=False, color=False) if req.get("step") else None
    interp = Interpreter(out=out, input_lines=lines, echo_input=True, tracer=tracer,
                         time_limit=req.get("time_limit", 10))
    error = None
    try:
        interp.run(code, filename)
    except BeError as e:
        error = error_json(e, code)
    except RecursionError:
        error = too_deep()
    except Exception as e:      # a bug in BE itself: still answer
        if type(e).__name__ == "StopStepping":
            pass
        else:
            error = {"kind": "Error", "message": "Internal error: %s" % e, "line": None,
                     "text": "Internal error: %s" % e}
    text = out.getvalue()
    if out.cut:
        text += "\n... (output cut, too long)\n"
    return {"output": text, "error": error}


def too_deep():
    return {"kind": "Runtime error", "message": "The program went too deep.", "code": "E21",
            "line": None, "text": "Runtime error: The program went too deep."}


def ran_too_long():
    return {"kind": "Runtime error", "code": "E26", "line": None,
            "message": "The program ran too long, so it was stopped. Does a loop never end?",
            "text": "Runtime error: The program ran too long, so it was stopped. "
                    "Does a loop never end?\n  More help: be explain E26"}


def syntax_check(code):
    try:
        parse(code)
        return None
    except BeError as e:
        return error_json(e, code)


def words_data():
    return {
        "keywords": {w: {"meaning": m, "example": ex} for w, (_k, m, ex) in KEYWORDS.items()},
        "builtins": {w: {"english": en, "example": us, "meaning": wh} for w, (en, us, wh) in BUILTINS_DOC.items()},
        "methods": {w: {"owner": o, "example": us, "meaning": wh} for w, (o, us, wh) in METHODS_DOC.items()},
    }
