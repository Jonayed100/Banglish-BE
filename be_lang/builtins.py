"""Built-in functions. Their names are Banglish; see words.BUILTINS_DOC."""

import datetime
import importlib
import json
import math
import os
import random
import time

from .errors import BeRuntimeError, BeTypeError
from .values import Builtin, is_number, type_name, show


def _kind(v):
    from .interpreter import a_kind
    return a_kind(v)


def _need(cond, fname, what, v, fix=None):
    if not cond:
        raise BeTypeError("%s() needs %s, but got %s." % (fname, what, _kind(v)),
                          code="E10", fix=fix)


def _text_to_number(text):
    t = text.strip().replace(",", "")
    if t.lstrip("+-").isdigit():
        return int(t)
    return float(t)


def sandboxed():
    """True in the online playground: no files, no Python, no waiting."""
    return bool(os.environ.get("BE_SANDBOX"))


def _no_sandbox(fname):
    if sandboxed():
        raise BeRuntimeError("%s() is turned off in the online playground. "
                             "It works on your own computer." % fname, code="E16")


def make_builtins(interp):
    B = {}

    def add(name, lo, hi=None):
        def deco(fn):
            B[name] = Builtin(name, fn, lo, lo if hi == "same" else hi)
            return fn
        return deco

    # ---------------------------------------------------------------- core
    @add("lomba", 1, "same")
    def lomba(x):
        _need(isinstance(x, (str, list, dict)), "lomba", "text, a list or a dictionary", x)
        return len(x)

    @add("jiggesh", 0, 1)
    def jiggesh(prompt=""):
        interp.write(interp.to_text(prompt))
        if interp.input_lines is not None:
            if not interp.input_lines:
                raise BeRuntimeError("jiggesh() asked for input, but there is no more input.",
                                     code="E23")
            answer = interp.input_lines.pop(0)
            if interp.echo_input:
                interp.write(answer + "\n")
        else:
            try:
                answer = input()
            except EOFError:
                raise BeRuntimeError("jiggesh() asked for input, but there is no more input.",
                                     code="E23")
        # Easy rule: if the person typed a number, you get a number.
        try:
            return _text_to_number(answer) if answer.strip() else answer
        except ValueError:
            return answer

    @add("shonkha", 1, "same")
    def shonkha(x):
        if is_number(x):
            return x
        if isinstance(x, str):
            try:
                return _text_to_number(x)
            except ValueError:
                raise BeRuntimeError("Can't turn the text \"%s\" into a number." % x,
                                     code="E24")
        raise BeTypeError("shonkha() needs text like \"42\", but got %s." % _kind(x), code="E24")

    @add("lekha", 1, "same")
    def lekha(x):
        return interp.to_text(x)

    @add("dhoron", 1, "same")
    def dhoron(x):
        return type_name(x)

    @add("ache", 2, "same")
    def ache(container, item):
        if isinstance(container, str):
            return interp.to_text(item) in container
        if isinstance(container, list):
            return any(interp.equal(item, x) for x in container)
        if isinstance(container, dict):
            return not isinstance(item, (list, dict)) and item in container
        _need(False, "ache", "a list, text or dictionary first", container)

    @add("shomoy", 0, "same")
    def shomoy():
        return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ------------------------------------------------------ lists and text
    @add("jukto", 2, "same")
    def jukto(lst, item):
        _need(isinstance(lst, list), "jukto", "a list first", lst, fix='jukto(fruits, "aam")')
        lst.append(item)
        return None

    @add("bad_dao", 1, 2)
    def bad_dao(container, where=None):
        if isinstance(container, list):
            if not container:
                raise BeRuntimeError("bad_dao() can't remove from an empty list.", code="E11")
            if where is None:
                return container.pop()
            _need(is_number(where) and where == int(where), "bad_dao", "a whole number position", where)
            i = int(where)
            if not -len(container) <= i < len(container):
                raise BeRuntimeError("The list has %d items, so positions go from 0 to %d. You asked for %d."
                                     % (len(container), len(container) - 1, i), code="E11")
            return container.pop(i)
        if isinstance(container, dict):
            if where not in container:
                raise BeRuntimeError("The dictionary has no key %s." % show(where, True), code="E12")
            return container.pop(where)
        _need(False, "bad_dao", "a list or dictionary", container)

    @add("jogfol", 1, "same")
    def jogfol(lst):
        _need(isinstance(lst, list), "jogfol", "a list of numbers", lst)
        total = 0
        for x in lst:
            _need(is_number(x), "jogfol", "only numbers in the list", x)
            total += x
        return total

    @add("shajao", 1, 2)
    def shajao(lst, big_first=False):
        _need(isinstance(lst, list), "shajao", "a list", lst)
        if all(is_number(x) for x in lst) or all(isinstance(x, str) for x in lst):
            return sorted(lst, reverse=bool(big_first))
        raise BeTypeError("shajao() can sort only numbers or only text, not a mix.", code="E10")

    @add("ulta", 1, "same")
    def ulta(x):
        if isinstance(x, str):
            return x[::-1]
        _need(isinstance(x, list), "ulta", "a list or text", x)
        return x[::-1]

    @add("bhag", 1, 2)
    def bhag(text, sep=None):
        _need(isinstance(text, str), "bhag", "text", text)
        if sep is not None:
            _need(isinstance(sep, str) and sep != "", "bhag", "a text separator like \",\"", sep)
        return text.split(sep)

    @add("jora", 1, 2)
    def jora(lst, sep=""):
        _need(isinstance(lst, list), "jora", "a list", lst)
        return interp.to_text(sep).join(interp.to_text(x) for x in lst)

    @add("bodlao", 3, "same")
    def bodlao(text, old, new):
        _need(isinstance(text, str), "bodlao", "text first", text)
        return text.replace(interp.to_text(old), interp.to_text(new))

    @add("boro_hater", 1, "same")
    def boro_hater(text):
        _need(isinstance(text, str), "boro_hater", "text", text)
        return text.upper()

    @add("choto_hater", 1, "same")
    def choto_hater(text):
        _need(isinstance(text, str), "choto_hater", "text", text)
        return text.lower()

    @add("parishkar", 1, "same")
    def parishkar(text):
        _need(isinstance(text, str), "parishkar", "text", text)
        return text.strip()

    @add("kothay", 2, "same")
    def kothay(x, item):
        if isinstance(x, str):
            return x.find(interp.to_text(item))
        _need(isinstance(x, list), "kothay", "a list or text", x)
        for i, v in enumerate(x):
            if interp.equal(v, item):
                return i
        return -1

    # ---------------------------------------------------------------- math
    @add("elomelo", 2, "same")
    def elomelo(a, b):
        _need(is_number(a) and a == int(a), "elomelo", "whole numbers", a)
        _need(is_number(b) and b == int(b), "elomelo", "whole numbers", b)
        lo, hi = sorted((int(a), int(b)))
        return random.randint(lo, hi)

    @add("gol", 1, 2)
    def gol(x, digits=None):
        _need(is_number(x), "gol", "a number", x)
        if digits is None:
            return int(round(x))
        _need(is_number(digits) and digits == int(digits), "gol", "a whole number of digits", digits)
        return round(x, int(digits))

    def _pick(fname, values, fn):
        if len(values) == 1 and isinstance(values[0], list):
            values = values[0]
        if not values:
            raise BeRuntimeError("%s() needs at least one value." % fname, code="E09")
        if all(is_number(v) for v in values) or all(isinstance(v, str) for v in values):
            return fn(values)
        raise BeTypeError("%s() can compare only numbers or only text, not a mix." % fname, code="E10")

    @add("boro", 1)
    def boro(*values):
        return _pick("boro", list(values), max)

    @add("choto", 1)
    def choto(*values):
        return _pick("choto", list(values), min)

    @add("borgomul", 1, "same")
    def borgomul(x):
        _need(is_number(x), "borgomul", "a number", x)
        if x < 0:
            raise BeRuntimeError("borgomul() can't take the square root of a negative number.",
                                 code="E10")
        r = math.sqrt(x)
        return int(r) if r.is_integer() else r

    @add("poromman", 1, "same")
    def poromman(x):
        _need(is_number(x), "poromman", "a number", x)
        return abs(x)

    # -------------------------------------------------------- dictionaries
    @add("chabi", 1, "same")
    def chabi(d):
        _need(isinstance(d, dict), "chabi", "a dictionary", d)
        return list(d.keys())

    @add("man", 1, "same")
    def man(d):
        _need(isinstance(d, dict), "man", "a dictionary", d)
        return list(d.values())

    # ---------------------------------------------------------------- json
    @add("json_banao", 1, 2)
    def json_banao(value, indent=None):
        try:
            return json.dumps(value, ensure_ascii=False,
                              indent=int(indent) if is_number(indent) else None)
        except TypeError:
            raise BeTypeError("json_banao() works only with numbers, text, lists and dictionaries.",
                              code="E10")

    @add("json_porho", 1, "same")
    def json_porho(text):
        _need(isinstance(text, str), "json_porho", "JSON text", text)
        try:
            return json.loads(text)
        except ValueError as e:
            raise BeRuntimeError("This text is not valid JSON (%s)." % e, code="E10")

    # --------------------------------------------------------------- files
    def _path(fname, p):
        _no_sandbox(fname)
        _need(isinstance(p, str), fname, "a file name in quotes", p)
        return interp.resolve_path(p)

    @add("file_porho", 1, "same")
    def file_porho(p):
        path = _path("file_porho", p)
        if not os.path.exists(path):
            raise BeRuntimeError("File not found: %s" % p, code="E19")
        with open(path, encoding="utf-8") as f:
            return f.read()

    @add("file_lekho", 2, "same")
    def file_lekho(p, text):
        with open(_path("file_lekho", p), "w", encoding="utf-8") as f:
            f.write(interp.to_text(text))
        return None

    @add("file_jog", 2, "same")
    def file_jog(p, text):
        with open(_path("file_jog", p), "a", encoding="utf-8") as f:
            f.write(interp.to_text(text))
        return None

    @add("file_ache", 1, "same")
    def file_ache(p):
        return os.path.exists(_path("file_ache", p))

    @add("ghumao", 1, "same")
    def ghumao(seconds):
        _need(is_number(seconds) and seconds >= 0, "ghumao", "a number of seconds", seconds)
        if sandboxed():
            seconds = min(seconds, 1)
        time.sleep(seconds)
        return None

    # ------------------------------------------------ websites and windows
    @add("website", 0, "same")
    def website():
        from .web import Website
        return Website(interp)

    @add("uttor", 1, 3)
    def uttor(lekha, abostha=200, dhoron=None):
        from .web import Response
        if not is_number(abostha):
            raise BeTypeError("uttor() needs a status number like 404 as the second input.",
                              code="E10")
        return Response(lekha, abostha, dhoron)

    @add("janala", 0, 3)
    def janala(title="BE", width=400, height=300):
        from .gui import Window
        return Window(interp, title, width, height)

    @add("python", 1, "same")
    def python(name):
        _no_sandbox("python")
        _need(isinstance(name, str), "python", "a library name in quotes", name)
        try:
            return importlib.import_module(name)
        except ImportError:
            raise BeRuntimeError("Python library '%s' is not installed." % name, code="E19")

    return B
