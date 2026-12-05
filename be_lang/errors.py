"""Friendly errors.

Every BE error says three things in plain English:
  1. what went wrong (and on which line, with a ^ under the spot),
  2. a "Did you mean" or "Try" hint when BE can guess the fix,
  3. a short code like E05 so you can run `be explain E05` for a longer lesson.
"""

import difflib
import os
import sys


class BeError(Exception):
    kind = "Error"

    def __init__(self, message, line=None, col=None, code=None, hint=None,
                 fix=None, length=1):
        super().__init__(message)
        self.message = message
        self.line = line
        self.col = col
        self.code = code
        self.hint = hint
        self.fix = fix
        self.length = max(1, length or 1)
        self.filename = None
        self.source = None

    def at(self, node):
        """Fill in the position from a node if it is still missing."""
        if self.line is None and node is not None:
            self.line = getattr(node, "line", None)
            self.col = getattr(node, "col", None)
        return self


class BeSyntaxError(BeError):
    kind = "Syntax error"


class BeNameError(BeError):
    kind = "Name error"


class BeTypeError(BeError):
    kind = "Type error"


class BeRuntimeError(BeError):
    kind = "Runtime error"


class BeThrown(BeError):
    """An error the program raised itself with chhuro."""
    kind = "Error"

    def __init__(self, value, message, **kw):
        super().__init__(message, code="E20", **kw)
        self.value = value


# ---------------------------------------------------------------- suggestions

def suggest(word, candidates, hints=None):
    """Best guess for a mistyped word, or None.

    Order: English hint table, then same word in other letter case,
    then the most similar candidate (similarity >= 0.75).
    """
    candidates = [c for c in candidates if c and c != word]
    if hints and word in hints:
        return hints[word]
    lower = word.lower()
    for c in sorted(candidates):
        if c.lower() == lower:
            return c
    best, best_score = None, 0.0
    for c in sorted(candidates):
        score = difflib.SequenceMatcher(None, word, c).ratio()
        if score > best_score:
            best, best_score = c, score
    if best is not None and best_score >= 0.75:
        return best
    return None


# ----------------------------------------------------------------- formatting

def _use_color(stream):
    if os.environ.get("NO_COLOR"):
        return False
    return hasattr(stream, "isatty") and stream.isatty()


def _paint(text, code, on):
    return "\033[%sm%s\033[0m" % (code, text) if on else text


def format_error(err, color=None, stream=None):
    stream = stream or sys.stderr
    on = _use_color(stream) if color is None else color
    where = ""
    if err.line is not None:
        where = " (line %d)" % err.line
    head = "%s%s: %s" % (err.kind, where, err.message)
    if err.filename:
        head += "   [%s]" % os.path.basename(err.filename)
    out = [_paint(head, "1;31", on)]

    if err.source is not None and err.line is not None:
        lines = err.source.splitlines()
        if 1 <= err.line <= len(lines):
            text = lines[err.line - 1].replace("\t", "    ")
            num = str(err.line)
            out.append("  %s | %s" % (num, text))
            if err.col is not None and err.col >= 1:
                pad = " " * (len(num) + 5 + err.col - 1)
                out.append(pad + _paint("^" * err.length, "1;33", on))
    if err.hint:
        out.append(_paint("  Did you mean: ", "33", on) + err.hint)
    if err.fix:
        out.append(_paint("  Try: ", "32", on) + err.fix)
    if err.code:
        out.append(_paint("  More help: be explain %s" % err.code, "2", on))
    return "\n".join(out)


# ------------------------------------------------------------ explain catalog
# code -> (title, what it means, wrong example, right example)

EXPLAIN = {
    "E01": ("Not a BE word",
            "BE only knows its own words (dhoro, dekhao, jodi ...). Words from\n"
            "Python or JavaScript like print or if will not work. Keywords are\n"
            "always written in small letters.",
            'print "Hello"\nDekhao "Hello"',
            'dekhao "Hello"'),
    "E02": ("A block is not closed",
            "Every { must have a matching }. The block starts at { and ends at }.\n"
            "Tip: press Enter after { and put } on its own line, lined up with the start.",
            "jodi x > 5 {\n    dekhao \"big\"",
            "jodi x > 5 {\n    dekhao \"big\"\n}"),
    "E03": ("Text is not closed",
            "Text must start and end with the same quote mark, on the same line.",
            'dekhao "Hello',
            'dekhao "Hello"'),
    "E04": ("Extra }",
            "This } does not close anything. Maybe there is one } too many,\n"
            "or a { is missing earlier.",
            'dekhao "hi"\n}',
            'dekhao "hi"'),
    "E05": ("Name does not exist yet",
            "You used a name BE does not know. Make it first with dhoro, check the\n"
            "spelling (BE cares about small and capital letters), or put quotes\n"
            "around it if you meant text.",
            "dekhao naam",
            'dhoro naam = "Rahim"\ndekhao naam'),
    "E06": ("Use dhoro for a new variable",
            "The first time you make a variable, write dhoro in front. After that\n"
            "you can change it without dhoro. This catches spelling mistakes early.",
            "score = 10",
            "dhoro score = 10\nscore = score + 5"),
    "E07": ("thamo or agao outside a loop",
            "thamo (stop) and agao (skip) only work inside a loop:\n"
            "ghuro, protiti or jotokkhon.",
            "thamo",
            "ghuro i = 1 theke 10 {\n    jodi i == 5 { thamo }\n    dekhao i\n}"),
    "E08": ("ferot outside a kaj",
            "ferot gives a value back from a function, so it only works inside kaj.",
            "ferot 5",
            "kaj panch() {\n    ferot 5\n}"),
    "E09": ("Wrong number of inputs",
            "A function needs the same number of inputs it was made with.",
            "kaj jog(a, b) { ferot a + b }\ndekhao jog(1)",
            "kaj jog(a, b) { ferot a + b }\ndekhao jog(1, 2)"),
    "E10": ("Wrong kind of value",
            "Some operations only work on some kinds of values. For example you\n"
            "can not subtract text. Use shonkha(...) to turn text into a number.",
            'dhoro boyosh = jiggesh("Age? ")\ndekhao boyosh - 1',
            'dhoro boyosh = shonkha(jiggesh("Age? "))\ndekhao boyosh - 1'),
    "E11": ("Position is outside the list",
            "Positions start at 0. A list with 3 items has positions 0, 1 and 2.\n"
            "Use lomba(list) to see how many items it has.",
            'dhoro fol = ["aam", "kola", "lichu"]\ndekhao fol[3]',
            'dhoro fol = ["aam", "kola", "lichu"]\ndekhao fol[2]'),
    "E12": ("Key not found in the dictionary",
            "The dictionary has no such key. Check the spelling, or check first\n"
            "with ache(dict, key).",
            'dhoro info = {"naam": "Rahim"}\ndekhao info["nam"]',
            'dhoro info = {"naam": "Rahim"}\ndekhao info["naam"]'),
    "E13": ("Dividing by zero",
            "Nothing can be divided by 0. Check the number before dividing.",
            "dekhao 10 / 0",
            'jodi b != 0 { dekhao a / b } nahole { dekhao "Can not divide by 0" }'),
    "E14": ("This is not a function",
            "Only functions (kaj), built-in words and classes can be called with ( ).",
            "dhoro x = 5\nx()",
            "kaj x() { ferot 5 }\nx()"),
    "E15": ("Unknown field or method",
            "The object has no field or method with that name. Check the spelling,\n"
            "and set fields inside shuru with ei.name = value.",
            "m.nam",
            "m.naam"),
    "E16": ("Something is missing here",
            "BE expected a certain word or symbol at this spot. Read the line\n"
            "slowly and compare it with the example in the message.",
            "dhoro = 5",
            "dhoro x = 5"),
    "E17": ("Compare one thing at a time",
            "Write two comparisons and join them with ebong.",
            "jodi 1 < x < 10 { ... }",
            "jodi 1 < x ebong x < 10 { ... }"),
    "E18": ("Use == to compare",
            "One = gives a value to a variable. Two == checks if two values are equal.",
            "jodi x = 5 { ... }",
            "jodi x == 5 { ... }"),
    "E19": ("File not found",
            "BE could not find the file. The path is counted from the folder of the\n"
            "running .be file. Check the spelling and the folder.",
            'anao "helpr.be"',
            'anao "helper.be"'),
    "E20": ("Error raised with chhuro",
            "The program stopped itself with chhuro. Catch it with chesta and nahole\n"
            "if you want the program to continue.",
            'chhuro "Too small"',
            'chesta {\n    chhuro "Too small"\n} nahole bhul {\n    dekhao "Problem: {bhul}"\n}'),
    "E21": ("A function called itself too many times",
            "A kaj that calls itself needs a stopping point, or it goes on forever.",
            "kaj gun(n) { ferot n * gun(n - 1) }",
            "kaj gun(n) {\n    jodi n <= 1 { ferot 1 }\n    ferot n * gun(n - 1)\n}"),
    "E22": ("BE uses { } for blocks",
            "Python uses : and spaces. BE uses { to open a block and } to close it.",
            "jodi x > 5:\n    dekhao x",
            "jodi x > 5 {\n    dekhao x\n}"),
    "E23": ("No more input",
            "jiggesh asked a question but there was nothing left to read.",
            "",
            ""),
    "E24": ("Text is not a number",
            "shonkha can only turn text that looks like a number into a number.",
            'shonkha("ten")',
            'shonkha("10")'),
    "E25": ("This name is a BE keyword",
            "Keywords like dekhao or jodi can not be used as variable names.\n"
            "Pick another name.",
            "dhoro jodi = 5",
            "dhoro jodi_value = 5"),
    "E26": ("The program ran too long",
            "A loop probably never ends. Make sure the condition of jotokkhon\n"
            "becomes mittha at some point.",
            "dhoro i = 0\njotokkhon i < 5 { dekhao i }",
            "dhoro i = 0\njotokkhon i < 5 {\n    dekhao i\n    i = i + 1\n}"),
}


def explain(code):
    code = code.upper()
    if not code.startswith("E"):
        code = "E" + code
    if len(code) == 2:
        code = "E0" + code[1]
    if code not in EXPLAIN:
        known = ", ".join(sorted(EXPLAIN))
        return "No help page for %s. Known codes: %s" % (code, known)
    title, why, wrong, right = EXPLAIN[code]
    out = ["%s: %s" % (code, title), "", why]
    if wrong:
        out += ["", "Wrong:", _indent(wrong)]
    if right:
        out += ["", "Right:", _indent(right)]
    return "\n".join(out)


def _indent(text):
    return "\n".join("    " + line for line in text.splitlines())
