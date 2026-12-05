"""Tests for BE.  Run:  python3 -m unittest discover tests"""

import io
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from be_lang.errors import BeError, BeSyntaxError, BeNameError, BeTypeError, BeRuntimeError  # noqa: E402
from be_lang.interpreter import Interpreter  # noqa: E402
from be_lang.learn import run_captured, normalize  # noqa: E402
from be_lang.lexer import tokenize  # noqa: E402


def run(source, inputs=None):
    out = io.StringIO()
    Interpreter(out=out, input_lines=inputs, time_limit=5).run(source, "test.be")
    return out.getvalue()


def error_of(source, inputs=None):
    try:
        run(source, inputs)
    except BeError as e:
        return e
    raise AssertionError("expected an error")


class LexerTests(unittest.TestCase):
    def test_keywords_and_names(self):
        kinds = [(t.kind, t.value) for t in tokenize("dhoro x = 5")]
        self.assertEqual(kinds[:4], [("KW", "dhoro"), ("NAME", "x"), ("OP", "="), ("NUM", 5)])

    def test_text_with_values(self):
        tok = tokenize('"Hi {naam}!"')[0]
        self.assertEqual(tok.kind, "STR")
        self.assertEqual(tok.value[0], "Hi ")
        self.assertEqual(tok.value[1][1], "naam")

    def test_line_continues_with_operator(self):
        out = run("dhoro x = 1\n    + 2\ndekhao x")
        self.assertEqual(out, "3\n")


class BasicsTests(unittest.TestCase):
    def test_dekhao(self):
        self.assertEqual(run('dekhao "Hello"'), "Hello\n")
        self.assertEqual(run('dekhao "a", 1, sotti, kichuna'), "a 1 true null\n")
        self.assertEqual(run("dekhao"), "\n")

    def test_variables(self):
        self.assertEqual(run("dhoro x = 5\nx = x + 1\nx += 2\ndekhao x"), "8\n")

    def test_math(self):
        self.assertEqual(run("dekhao 7 / 2, 10 / 2, 10 % 4, 2 + 3 * 4, (2 + 3) * 4"), "3.5 5 2 14 20\n")

    def test_text_joining(self):
        self.assertEqual(run('dhoro n = "Rina"\ndekhao "Hi {n}, " + 20'), "Hi Rina, 20\n")
        self.assertEqual(run('dekhao "{2 * 3} and \\{x\\}"'), "6 and {x}\n")

    def test_if_else(self):
        src = ("dhoro m = 65\njodi m >= 80 { dekhao \"A+\" }\n"
               "nahole jodi m >= 60 tahole { dekhao \"B\" }\nnahole { dekhao \"C\" }")
        self.assertEqual(run(src), "B\n")

    def test_logic(self):
        self.assertEqual(run("dekhao sotti ebong mittha, sotti othoba mittha, na mittha"), "false true true\n")
        self.assertEqual(run('dekhao "aam" moddhe ["aam"], "x" moddhe "text"'), "true true\n")

    def test_loops(self):
        self.assertEqual(run('ghuro 2 bar { dekhao "hi" }'), "hi\nhi\n")
        self.assertEqual(run("ghuro i = 1 theke 3 { dekhao i }"), "1\n2\n3\n")
        self.assertEqual(run("ghuro i = 1 theke 7 porjonto dhap 3 { dekhao i }"), "1\n4\n7\n")
        self.assertEqual(run("ghuro i = 3 theke 1 { dekhao i }"), "3\n2\n1\n")
        self.assertEqual(run("protiti x [1, 2] theke { dekhao x }"), "1\n2\n")
        src = "dhoro i = 0\njotokkhon sotti {\n i += 1\n jodi i == 2 { agao }\n jodi i > 3 { thamo }\n dekhao i\n}"
        self.assertEqual(run(src), "1\n3\n")

    def test_functions(self):
        self.assertEqual(run("dekhao jog(2, 3)\nkaj jog(a, b = 10) { ferot a + b }\ndekhao jog(1)"), "5\n11\n")
        self.assertEqual(run("dhoro f = kaj (x) { ferot x * 2 }\ndekhao f(4)"), "8\n")

    def test_closures(self):
        src = ("kaj counter() {\n dhoro n = 0\n ferot kaj () {\n n += 1\n ferot n\n }\n}\n"
               "dhoro c = counter()\nc()\ndekhao c()")
        self.assertEqual(run(src), "2\n")

    def test_lists_and_dicts(self):
        src = ('dhoro l = [3, 1, 2]\nl.jukto(5)\ndekhao l, lomba(l), l[-1], shajao(l), jogfol(l)\n'
               'dhoro d = {"a": 1}\nd["b"] = 2\ndekhao d, chabi(d), man(d)')
        self.assertEqual(run(src), '[3, 1, 2, 5] 4 5 [1, 2, 3, 5] 11\n{"a": 1, "b": 2} ["a", "b"] [1, 2]\n')

    def test_classes(self):
        src = ("shreni A {\n kaj shuru(n) { ei.n = n }\n kaj bolo() { ferot \"A{ei.n}\" }\n}\n"
               "shreni B theke A {\n kaj bolo() { ferot upor.bolo() + \"B\" }\n}\n"
               "dhoro b = B(1)\ndekhao b.bolo(), b.n")
        self.assertEqual(run(src), "A1B 1\n")

    def test_try_and_throw(self):
        src = 'chesta {\n chhuro "oops"\n} nahole bhul {\n dekhao "got " + bhul\n}\ndekhao "after"'
        self.assertEqual(run(src), "got oops\nafter\n")
        self.assertEqual(run("chesta { dekhao 1 / 0 } nahole e { dekhao e }"), "Can't divide by zero.\n")

    def test_jiggesh_gives_numbers(self):
        self.assertEqual(run('dhoro a = jiggesh("A? ")\ndhoro b = jiggesh("B? ")\ndekhao a + b',
                             ["2", "3"]), "A? B? 5\n")
        self.assertEqual(run('dhoro n = jiggesh()\ndekhao "Hi " + n', ["Rina"]), "Hi Rina\n")

    def test_builtins(self):
        src = ('dekhao boro(1, 9, 3), choto([4, 2]), gol(3.567, 1), borgomul(16), poromman(-2)\n'
               'dekhao bhag("a,b", ","), jora(["a", "b"], "-"), bodlao("hi", "i", "o")\n'
               'dekhao boro_hater("hi"), ulta("abc"), kothay([1, 2], 2), dhoron(1), dhoron("x")')
        self.assertEqual(run(src), '9 2 3.6 4 2\n["a", "b"] a-b ho\nHI cba 1 number text\n')

    def test_import(self):
        out = io.StringIO()
        path = os.path.join(ROOT, "examples", "10_use_helper.be")
        with open(path, encoding="utf-8") as f:
            Interpreter(out=out).run(f.read(), path)
        self.assertIn("Average: 77.25", out.getvalue())


class FriendlyErrorTests(unittest.TestCase):
    def check(self, source, cls, code, hint=None):
        e = error_of(source)
        self.assertIsInstance(e, cls, e.message)
        self.assertEqual(e.code, code, e.message)
        if hint is not None:
            self.assertEqual(e.hint, hint)
        self.assertIsNotNone(e.line)
        return e

    def test_english_words(self):
        self.check('print "hi"', BeSyntaxError, "E01", "dekhao")
        self.check('Dekhao "hi"', BeSyntaxError, "E01", "dekhao")
        self.check("jodi sotti { } else { }", BeSyntaxError, "E01", "nahole")
        self.check('dekhao len("x")', BeNameError, "E01", "lomba")

    def test_unknown_name(self):
        self.check('dhoro naam = "a"\ndekhao nam', BeNameError, "E05", "naam")

    def test_missing_dhoro(self):
        self.check("score = 1", BeNameError, "E06")

    def test_blocks(self):
        self.check("jodi sotti {\n dekhao 1", BeSyntaxError, "E02")
        self.check("dekhao 1\n}", BeSyntaxError, "E04")
        self.check("jodi sotti:\n dekhao 1", BeSyntaxError, "E22")
        self.check('dekhao "hi', BeSyntaxError, "E03")

    def test_common_mistakes(self):
        self.check("dhoro x = 1\njodi x = 1 { }", BeSyntaxError, "E18")
        self.check("dekhao 1 < 2 < 3", BeSyntaxError, "E17")
        self.check("thamo", BeSyntaxError, "E07")
        self.check("ferot 1", BeSyntaxError, "E08")
        self.check("dhoro jodi = 1", BeSyntaxError, "E25")

    def test_runtime(self):
        self.check("kaj f(a) { }\nf()", BeTypeError, "E09")
        self.check('dekhao "a" - 1', BeTypeError, "E10")
        self.check("dhoro l = [1]\ndekhao l[3]", BeRuntimeError, "E11")
        self.check('dhoro d = {"naam": 1}\ndekhao d["nam"]', BeRuntimeError, "E12", '"naam"')
        self.check("dekhao 1 / 0", BeRuntimeError, "E13")
        self.check("dhoro x = 1\nx()", BeTypeError, "E14")
        self.check("kaj f(n) { ferot f(n + 1) }\nf(1)", BeRuntimeError, "E21")
        self.check('shonkha("abc")', BeRuntimeError, "E24")

    def test_endless_loop_is_stopped(self):
        out = io.StringIO()
        with self.assertRaises(BeRuntimeError) as ctx:
            Interpreter(out=out, time_limit=1).run("jotokkhon sotti { }")
        self.assertEqual(ctx.exception.code, "E26")


class LessonTests(unittest.TestCase):
    def test_every_lesson_solution_passes(self):
        learn = os.path.join(ROOT, "learn")
        for name in sorted(os.listdir(learn)):
            path = os.path.join(learn, name)
            if not os.path.isdir(path):
                continue
            with self.subTest(lesson=name):
                solution = os.path.join(ROOT, "tests", "lesson_solutions", name[:2] + ".be")
                inp = os.path.join(path, "input.txt")
                inputs = None
                if os.path.exists(inp):
                    with open(inp, encoding="utf-8") as f:
                        inputs = f.read().splitlines()
                out, err, _src = run_captured(solution, inputs)
                self.assertIsNone(err, err and err.message)
                with open(os.path.join(path, "expected.txt"), encoding="utf-8") as f:
                    self.assertEqual(normalize(out), normalize(f.read()))

    def test_examples_parse(self):
        from be_lang.parser import parse
        folder = os.path.join(ROOT, "examples")
        for name in sorted(os.listdir(folder)):
            with self.subTest(example=name):
                with open(os.path.join(folder, name), encoding="utf-8") as f:
                    parse(f.read())


if __name__ == "__main__":
    unittest.main()
