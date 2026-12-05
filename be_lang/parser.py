"""Parser: turns tokens into a syntax tree.

It also catches the most common beginner mistakes early, before the
program runs, and explains them in plain English.
"""

from . import nodes as N
from .errors import BeSyntaxError, suggest
from .lexer import tokenize
from .words import KEYWORDS, ENGLISH_HINTS, BUILTINS_DOC

ASSIGN_OPS = ("=", "+=", "-=", "*=", "/=")
COMPARE_OPS = ("==", "!=", "<", ">", "<=", ">=")


def describe(tok):
    """How to name a token in an error message."""
    if tok.kind == "EOF":
        return "the end of the file"
    if tok.kind == "NL":
        return "the end of the line"
    if tok.kind == "STR":
        return "text"
    if tok.kind == "NUM":
        return "the number %s" % tok.value
    return "'%s'" % tok.value


class Parser:
    def __init__(self, tokens):
        self.toks = tokens
        self.i = 0
        self.loop_depth = 0
        self.func_depth = 0

    # ------------------------------------------------------------- helpers
    @property
    def tok(self):
        return self.toks[self.i]

    def peek(self, k=1):
        j = min(self.i + k, len(self.toks) - 1)
        return self.toks[j]

    def next(self):
        t = self.toks[self.i]
        if t.kind != "EOF":
            self.i += 1
        return t

    def is_op(self, value, tok=None):
        tok = tok or self.tok
        return tok.kind == "OP" and tok.value == value

    def is_kw(self, word, tok=None):
        tok = tok or self.tok
        return tok.kind == "KW" and tok.value == word

    def skip_newlines(self):
        while self.tok.kind == "NL":
            self.next()

    def error(self, message, tok=None, code="E16", hint=None, fix=None):
        tok = tok or self.tok
        return BeSyntaxError(message, tok.line, tok.col, code=code, hint=hint,
                             fix=fix, length=tok.length)

    def expect_op(self, value, message=None, fix=None):
        if self.is_op(value):
            return self.next()
        raise self.error(message or "Expected '%s' here, but found %s." % (value, describe(self.tok)),
                         fix=fix)

    def expect_name(self, what, fix=None):
        tok = self.tok
        if tok.kind == "NAME":
            return self.next()
        if tok.kind == "KW":
            raise self.error("'%s' is a BE keyword, so it can't be used as %s." % (tok.value, what),
                             code="E25", fix=fix)
        raise self.error("Expected %s here, but found %s." % (what, describe(tok)), fix=fix)

    def end_statement(self):
        tok = self.tok
        if tok.kind in ("NL", "EOF") or self.is_op("}"):
            if tok.kind == "NL":
                self.next()
            return
        if self.is_op("="):
            raise self.error("You can't give a value to this. Only names, list positions "
                             "and fields can get a value with =.", code="E16")
        raise self.error("I didn't expect %s here. Put one statement on each line." % describe(tok),
                         code="E16")

    # ---------------------------------------------------------- statements
    def parse_program(self):
        stmts = []
        self.skip_newlines()
        while self.tok.kind != "EOF":
            if self.is_op("}"):
                raise self.error("This '}' has no matching '{'.", code="E04",
                                 fix="remove this }, or add the missing { above")
            stmts.append(self.statement())
            self.skip_newlines()
        return N.Block(stmts, line=1, col=1)

    def block(self, after, example):
        """Parse '{ ... }'. 'after' names what came before, for messages."""
        self.skip_newlines_before_brace()
        if self.is_op(":"):
            raise self.error("BE uses { } for blocks, not ':'.", code="E22",
                             fix=example)
        if not self.is_op("{"):
            raise self.error("After %s, open a block with '{'. Found %s instead." % (after, describe(self.tok)),
                             fix=example)
        open_tok = self.next()
        stmts = []
        self.skip_newlines()
        while not self.is_op("}"):
            if self.tok.kind == "EOF":
                raise BeSyntaxError(
                    "Missing '}'. The '{' opened on line %d is never closed." % open_tok.line,
                    open_tok.line, open_tok.col, code="E02",
                    fix="add a } where this block should end")
            stmts.append(self.statement())
            self.skip_newlines()
        self.next()  # }
        return N.Block(stmts, line=open_tok.line, col=open_tok.col)

    def skip_newlines_before_brace(self):
        """Allow the { of a block to be on the next line."""
        j = self.i
        while self.toks[j].kind == "NL":
            j += 1
        if self.toks[j].kind == "OP" and self.toks[j].value == "{":
            self.i = j

    def statement(self):
        tok = self.tok
        if tok.kind == "KW":
            handler = getattr(self, "stmt_" + tok.value, None)
            if handler:
                return handler()
        if tok.kind == "NAME":
            self.check_foreign_word()
        return self.simple_statement()

    def check_foreign_word(self):
        """Catch `print "hi"` or `Dekhao x`: a name followed by a value."""
        tok, nxt = self.tok, self.peek()
        brace = nxt.kind == "OP" and nxt.value in ("{", ":")
        if brace or (nxt.kind in ("STR", "NUM", "NAME", "KW")
                     and not (nxt.kind == "KW" and nxt.value in ("ebong", "othoba", "moddhe"))):
            word = tok.value
            candidates = list(KEYWORDS) + list(BUILTINS_DOC)
            hint = suggest(word, candidates, ENGLISH_HINTS)
            fix = None
            if hint == "nahole jodi":
                fix = "} nahole jodi x > 5 { ... }"
            raise self.error("'%s' is not a BE word." % word, tok, code="E01",
                             hint=hint, fix=fix)

    def simple_statement(self):
        start = self.tok
        expr = self.expression()
        if self.tok.kind == "OP" and self.tok.value in ASSIGN_OPS:
            op_tok = self.next()
            if not isinstance(expr, (N.Name, N.Index, N.Attr)):
                raise self.error("You can't give a value to this. Only names, list positions "
                                 "and fields can get a value with %s." % op_tok.value, op_tok)
            self.skip_newlines_if_continuing()
            value = self.expression()
            self.end_statement()
            return N.Assign(expr, op_tok.value, value, line=start.line, col=start.col)
        self.end_statement()
        return N.ExprStmt(expr, line=start.line, col=start.col)

    def skip_newlines_if_continuing(self):
        pass

    def stmt_dhoro(self):
        kw = self.next()
        name = self.expect_name("a name for the new variable",
                                fix="dhoro score = 0")
        if not self.is_op("="):
            if self.tok.kind in ("NL", "EOF"):
                raise self.error("dhoro needs a starting value.", code="E16",
                                 fix="dhoro %s = 0" % name.value)
            raise self.error("After 'dhoro %s', write = and a value." % name.value,
                             fix="dhoro %s = 0" % name.value)
        self.next()
        value = self.expression()
        self.end_statement()
        return N.Let(name.value, value, line=kw.line, col=kw.col)

    def stmt_dekhao(self):
        kw = self.next()
        values = []
        if self.tok.kind not in ("NL", "EOF") and not self.is_op("}"):
            values.append(self.expression())
            while self.is_op(","):
                self.next()
                values.append(self.expression())
        self.end_statement()
        return N.Print(values, line=kw.line, col=kw.col)

    def condition(self, after_word, example):
        cond = self.expression()
        if self.is_op("="):
            raise self.error("To compare two values, use == (two equals). "
                             "One = is only for giving a value.", code="E18",
                             fix=example)
        return cond

    def stmt_jodi(self):
        kw = self.next()
        branches = []
        cond = self.condition("jodi", "jodi x == 5 { ... }")
        if self.is_kw("tahole"):
            self.next()
        body = self.block("the jodi condition", "jodi x > 5 {\n         dekhao x\n     }")
        branches.append((cond, body))
        else_body = None
        while self.next_is_nahole():
            self.skip_newlines()
            self.next()  # nahole
            if self.is_kw("jodi"):
                self.next()
                c = self.condition("nahole jodi", "nahole jodi x == 5 { ... }")
                if self.is_kw("tahole"):
                    self.next()
                b = self.block("the nahole jodi condition", "} nahole jodi x > 5 { ... }")
                branches.append((c, b))
            else:
                if self.tok.kind == "NAME" and self.tok.value == "if":
                    raise self.error("For 'else if', write: nahole jodi", code="E01",
                                     hint="nahole jodi")
                else_body = self.block("nahole", "} nahole {\n         dekhao \"no\"\n     }")
                break
        return N.If(branches, else_body, line=kw.line, col=kw.col)

    def next_is_nahole(self):
        j = self.i
        while self.toks[j].kind == "NL":
            j += 1
        return self.toks[j].kind == "KW" and self.toks[j].value == "nahole"

    def stmt_nahole(self):
        raise self.error("nahole must come right after the } of a jodi block "
                         "(or a chesta block).", code="E16",
                         fix="jodi x > 5 { ... } nahole { ... }")

    def stmt_tahole(self):
        raise self.error("tahole is only used after a jodi condition.", code="E16",
                         fix="jodi x > 5 tahole { ... }")

    def loop_body(self, after, example):
        self.loop_depth += 1
        try:
            return self.block(after, example)
        finally:
            self.loop_depth -= 1

    def stmt_jotokkhon(self):
        kw = self.next()
        cond = self.condition("jotokkhon", "jotokkhon x == 5 { ... }")
        body = self.loop_body("the jotokkhon condition", "jotokkhon x < 10 { ... }")
        return N.While(cond, body, line=kw.line, col=kw.col)

    def stmt_ghuro(self):
        kw = self.next()
        # range loop: ghuro i = 1 theke 10 [porjonto] [dhap 2] { }
        if self.tok.kind == "NAME" and self.is_op("=", self.peek()):
            var = self.next().value
            self.next()  # =
            start = self.expression()
            if not self.is_kw("theke"):
                if self.tok.kind == "NAME" and self.tok.value == "to":
                    raise self.error("Use theke to count from one number to another.", code="E01",
                                     hint="theke", fix="ghuro %s = 1 theke 10 { ... }" % var)
                raise self.error("After the start number, write theke and the end number.",
                                 fix="ghuro %s = 1 theke 10 { ... }" % var)
            self.next()
            end = self.expression()
            if self.is_kw("porjonto"):
                self.next()
            step = None
            if self.is_kw("dhap"):
                self.next()
                step = self.expression()
            body = self.loop_body("the ghuro line", "ghuro %s = 1 theke 10 { ... }" % var)
            return N.ForRange(var, start, end, step, body, line=kw.line, col=kw.col)
        # wrong: ghuro x moddhe list / ghuro x in list
        if self.tok.kind == "NAME" and (self.is_kw("moddhe", self.peek()) or
                                        (self.peek().kind == "NAME" and self.peek().value == "in")):
            raise self.error("To go through every item of a list, use protiti.", code="E16",
                             fix="protiti %s fruits theke { ... }" % self.tok.value)
        # repeat loop: ghuro 3 bar { }
        count = self.expression()
        if not self.is_kw("bar"):
            raise self.error("To repeat, write: ghuro <number> bar { ... }", code="E16",
                             fix="ghuro 3 bar { ... }   or   ghuro i = 1 theke 10 { ... }")
        self.next()
        body = self.loop_body("ghuro ... bar", "ghuro 3 bar { ... }")
        return N.Repeat(count, body, line=kw.line, col=kw.col)

    def stmt_protiti(self):
        kw = self.next()
        var = self.expect_name("a name for each item", fix="protiti fol fruits theke { ... }").value
        iterable = self.expression()
        if not self.is_kw("theke"):
            raise self.error("After the list, write theke.",
                             fix="protiti %s fruits theke { ... }" % var)
        self.next()
        body = self.loop_body("protiti ... theke", "protiti %s fruits theke { ... }" % var)
        return N.ForEach(var, iterable, body, line=kw.line, col=kw.col)

    def stmt_thamo(self):
        kw = self.next()
        if self.loop_depth == 0:
            raise self.error("thamo (stop the loop) only works inside a loop.", kw, code="E07")
        self.end_statement()
        return N.Break(line=kw.line, col=kw.col)

    def stmt_agao(self):
        kw = self.next()
        if self.loop_depth == 0:
            raise self.error("agao (skip to next round) only works inside a loop.", kw, code="E07")
        self.end_statement()
        return N.Continue(line=kw.line, col=kw.col)

    def params(self):
        self.expect_op("(", "After the function name, write ( and the inputs.",
                       fix="kaj greet(naam) { ... }")
        params = []
        seen_default = False
        while not self.is_op(")"):
            name = self.expect_name("an input name", fix="kaj jog(a, b) { ... }").value
            if name in [p for p, _d in params]:
                raise self.error("The input '%s' is written twice." % name)
            default = None
            if self.is_op("="):
                self.next()
                default = self.expression()
                seen_default = True
            elif seen_default:
                raise self.error("Inputs with a default value must come last.",
                                 fix="kaj greet(naam, shuvechha = \"Hello\") { ... }")
            params.append((name, default))
            if self.is_op(","):
                self.next()
            elif not self.is_op(")"):
                raise self.error("Separate inputs with a comma, and close with ).",
                                 fix="kaj jog(a, b) { ... }")
        self.next()
        return params

    def func_body(self, after, example):
        saved = self.loop_depth
        self.loop_depth = 0
        self.func_depth += 1
        try:
            return self.block(after, example)
        finally:
            self.func_depth -= 1
            self.loop_depth = saved

    def stmt_kaj(self):
        kw = self.tok
        if self.is_op("(", self.peek()):
            return self.simple_statement()   # an unnamed kaj used as a value
        self.next()
        name = self.expect_name("a name for the function", fix="kaj greet(naam) { ... }").value
        params = self.params()
        body = self.func_body("the kaj inputs", "kaj %s() {\n         ...\n     }" % name)
        return N.FuncDef(name, params, body, line=kw.line, col=kw.col)

    def stmt_ferot(self):
        kw = self.next()
        if self.func_depth == 0:
            raise self.error("ferot (give back) only works inside a kaj.", kw, code="E08")
        value = None
        if self.tok.kind not in ("NL", "EOF") and not self.is_op("}"):
            value = self.expression()
        self.end_statement()
        return N.Return(value, line=kw.line, col=kw.col)

    def stmt_shreni(self):
        kw = self.next()
        name = self.expect_name("a name for the class", fix="shreni Manush { ... }").value
        parent = None
        if self.is_kw("theke"):
            self.next()
            parent = self.expression()
        self.skip_newlines_before_brace()
        if not self.is_op("{"):
            raise self.error("After the class name, open a block with '{'.",
                             fix="shreni %s {\n         kaj shuru(naam) { ei.naam = naam }\n     }" % name)
        open_tok = self.next()
        methods = []
        self.skip_newlines()
        while not self.is_op("}"):
            if self.tok.kind == "EOF":
                raise BeSyntaxError(
                    "Missing '}'. The '{' of shreni %s (line %d) is never closed." % (name, open_tok.line),
                    open_tok.line, open_tok.col, code="E02")
            if not self.is_kw("kaj"):
                raise self.error("Inside a shreni, only write kaj (methods). "
                                 "Set fields inside shuru with ei.name = value.",
                                 fix="kaj shuru(naam) {\n         ei.naam = naam\n     }")
            mkw = self.next()
            mname = self.expect_name("a method name").value
            params = self.params()
            body = self.func_body("the method inputs", "kaj %s() { ... }" % mname)
            methods.append(N.FuncDef(mname, params, body, line=mkw.line, col=mkw.col))
            self.skip_newlines()
        self.next()
        return N.ClassDef(name, parent, methods, line=kw.line, col=kw.col)

    def stmt_anao(self):
        kw = self.next()
        if self.tok.kind != "STR" or len(self.tok.value) != 1 or not isinstance(self.tok.value[0], str):
            raise self.error("After anao, write the file name in quotes.", fix='anao "helper.be"')
        path = self.next().value[0]
        self.end_statement()
        return N.Import(path, line=kw.line, col=kw.col)

    def stmt_chesta(self):
        kw = self.next()
        body = self.block("chesta", "chesta {\n         ...\n     } nahole bhul {\n         dekhao bhul\n     }")
        err_name, handler = None, None
        if self.next_is_nahole():
            self.skip_newlines()
            self.next()
            if self.tok.kind == "NAME":
                err_name = self.next().value
            handler = self.block("nahole", "} nahole bhul {\n         dekhao bhul\n     }")
        return N.Try(body, err_name, handler, line=kw.line, col=kw.col)

    def stmt_chhuro(self):
        kw = self.next()
        if self.tok.kind in ("NL", "EOF"):
            raise self.error("chhuro needs a message.", fix='chhuro "Something went wrong"')
        value = self.expression()
        self.end_statement()
        return N.Throw(value, line=kw.line, col=kw.col)

    # --------------------------------------------------------- expressions
    def expression(self):
        return self.or_expr()

    def after_operator(self):
        """A line may end with an operator and continue on the next line."""
        self.skip_newlines()

    def or_expr(self):
        left = self.and_expr()
        while self.is_kw("othoba"):
            t = self.next()
            self.after_operator()
            right = self.and_expr()
            left = N.Logic("othoba", left, right, line=t.line, col=t.col)
        return left

    def and_expr(self):
        left = self.not_expr()
        while self.is_kw("ebong"):
            t = self.next()
            self.after_operator()
            right = self.not_expr()
            left = N.Logic("ebong", left, right, line=t.line, col=t.col)
        return left

    def not_expr(self):
        if self.is_kw("na"):
            t = self.next()
            operand = self.not_expr()
            return N.Unary("na", operand, line=t.line, col=t.col)
        return self.comparison()

    def is_compare(self):
        return (self.tok.kind == "OP" and self.tok.value in COMPARE_OPS) or self.is_kw("moddhe")

    def comparison(self):
        left = self.additive()
        if self.is_compare():
            t = self.next()
            self.after_operator()
            right = self.additive()
            left = N.Compare(t.value, left, right, line=t.line, col=t.col)
            if self.is_compare():
                raise self.error("Compare one thing at a time. Join two comparisons with ebong.",
                                 code="E17", fix="jodi 1 < x ebong x < 10 { ... }")
        return left

    def additive(self):
        left = self.term()
        while self.tok.kind == "OP" and self.tok.value in ("+", "-"):
            t = self.next()
            self.after_operator()
            right = self.term()
            left = N.BinOp(t.value, left, right, line=t.line, col=t.col)
        return left

    def term(self):
        left = self.unary()
        while self.tok.kind == "OP" and self.tok.value in ("*", "/", "%"):
            t = self.next()
            self.after_operator()
            right = self.unary()
            left = N.BinOp(t.value, left, right, line=t.line, col=t.col)
        return left

    def unary(self):
        if self.is_op("-"):
            t = self.next()
            operand = self.unary()
            if isinstance(operand, N.Num):
                return N.Num(-operand.value, line=t.line, col=t.col)
            return N.Unary("-", operand, line=t.line, col=t.col)
        if self.is_op("+"):
            self.next()
            return self.unary()
        return self.postfix()

    def postfix(self):
        expr = self.primary()
        while True:
            if self.is_op("("):
                t = self.next()
                args = []
                while not self.is_op(")"):
                    if self.tok.kind == "EOF":
                        raise BeSyntaxError("Missing ')'. The '(' on line %d is never closed." % t.line,
                                            t.line, t.col, code="E16")
                    args.append(self.expression())
                    if self.is_op(","):
                        self.next()
                    elif not self.is_op(")"):
                        raise self.error("Separate inputs with a comma, and close with ).",
                                         fix="jog(1, 2)")
                self.next()
                expr = N.Call(expr, args, line=t.line, col=t.col)
            elif self.is_op("["):
                t = self.next()
                index = self.expression()
                self.expect_op("]", "Close the position with ].", fix="fruits[0]")
                expr = N.Index(expr, index, line=t.line, col=t.col)
            elif self.is_op("."):
                t = self.next()
                if self.tok.kind not in ("NAME", "KW"):
                    raise self.error("After '.', write a field or method name.", fix="ei.naam")
                name_tok = self.next()
                expr = N.Attr(expr, name_tok.value, line=name_tok.line, col=name_tok.col)
            else:
                return expr

    def primary(self):
        t = self.tok
        if t.kind == "NUM":
            self.next()
            return N.Num(t.value, line=t.line, col=t.col)
        if t.kind == "STR":
            self.next()
            return self.text(t)
        if t.kind == "NAME":
            self.next()
            return N.Name(t.value, line=t.line, col=t.col)
        if t.kind == "KW":
            w = t.value
            if w == "sotti":
                self.next()
                return N.Bool(True, line=t.line, col=t.col)
            if w == "mittha":
                self.next()
                return N.Bool(False, line=t.line, col=t.col)
            if w == "kichuna":
                self.next()
                return N.Null(line=t.line, col=t.col)
            if w == "ei":
                self.next()
                return N.This(line=t.line, col=t.col)
            if w == "upor":
                self.next()
                self.expect_op(".", "After upor, write a dot and the parent method.",
                               fix="upor.shuru(naam)")
                name = self.expect_name("a method name").value
                return N.SuperAttr(name, line=t.line, col=t.col)
            if w == "kaj":
                self.next()
                params = self.params()
                body = self.func_body("the kaj inputs", "kaj (x) { ferot x * 2 }")
                return N.FuncLit(params, body, line=t.line, col=t.col)
            raise self.error("'%s' is a BE keyword and can't be used here." % w, code="E16")
        if t.kind == "OP":
            if t.value == "(":
                self.next()
                self.skip_newlines()
                e = self.expression()
                self.skip_newlines()
                self.expect_op(")", "Missing ')'.")
                return e
            if t.value == "[":
                return self.list_lit()
            if t.value == "{":
                return self.dict_lit()
        if t.kind in ("NL", "EOF"):
            raise self.error("Something is missing at the end of this line.", code="E16")
        raise self.error("I didn't expect %s here." % describe(t), code="E16")

    def list_lit(self):
        t = self.next()
        items = []
        self.skip_newlines()
        while not self.is_op("]"):
            if self.tok.kind == "EOF":
                raise BeSyntaxError("Missing ']'. The '[' on line %d is never closed." % t.line,
                                    t.line, t.col, code="E16")
            items.append(self.expression())
            self.skip_newlines()
            if self.is_op(","):
                self.next()
                self.skip_newlines()
            elif not self.is_op("]"):
                raise self.error("Separate list items with commas.", fix='["aam", "kola"]')
        self.next()
        return N.ListLit(items, line=t.line, col=t.col)

    def dict_lit(self):
        t = self.next()
        pairs = []
        self.skip_newlines()
        while not self.is_op("}"):
            if self.tok.kind == "EOF":
                raise BeSyntaxError("Missing '}'. The '{' on line %d is never closed." % t.line,
                                    t.line, t.col, code="E02")
            key = self.expression()
            self.skip_newlines()
            self.expect_op(":", "In a dictionary, write key: value.", fix='{"naam": "Rahim"}')
            self.skip_newlines()
            value = self.expression()
            pairs.append((key, value))
            self.skip_newlines()
            if self.is_op(","):
                self.next()
                self.skip_newlines()
            elif not self.is_op("}"):
                raise self.error("Separate dictionary items with commas.",
                                 fix='{"naam": "Rahim", "boyosh": 20}')
        self.next()
        return N.DictLit(pairs, line=t.line, col=t.col)

    def text(self, tok):
        parts = tok.value
        if len(parts) == 1 and isinstance(parts[0], str):
            return N.Text(parts[0], line=tok.line, col=tok.col)
        out = []
        for part in parts:
            if isinstance(part, str):
                out.append(part)
            else:
                _kind, src, line, col = part
                sub = Parser(tokenize(src, line - 1, col - 1))
                sub.func_depth, sub.loop_depth = self.func_depth, self.loop_depth
                expr = sub.expression()
                sub.skip_newlines()
                if sub.tok.kind != "EOF":
                    raise sub.error("Only one value can go inside { } in text.")
                out.append(expr)
        return N.Template(out, line=tok.line, col=tok.col)


def parse(source):
    return Parser(tokenize(source)).parse_program()
