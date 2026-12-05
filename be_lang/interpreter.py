"""Interpreter: runs the syntax tree.

Simple rules that make BE easy to learn:
  * A new variable needs dhoro the first time (this catches typos).
  * Blocks ({ }) of jodi and loops do not hide variables; only kaj does.
  * Functions can be used before the line where they are written.
  * text + anything joins them as text:  "Age: " + 20  ->  "Age: 20"
  * Division always gives the exact answer: 7 / 2 -> 3.5
"""

import os
import sys
import time

from . import nodes as N
from .errors import (BeError, BeSyntaxError, BeNameError, BeTypeError,
                     BeRuntimeError, BeThrown, suggest)
from .parser import parse
from .values import (BeFunction, BoundMethod, Builtin, BeClass, BeInstance,
                     NativeObject, Env, is_number, type_name, show, truthy)
from .words import KEYWORDS, ENGLISH_HINTS, INIT_METHOD, BUILTINS_DOC

MAX_CALL_DEPTH = 400


class BreakSignal(Exception):
    pass


class ContinueSignal(Exception):
    pass


class ReturnSignal(Exception):
    def __init__(self, value):
        super().__init__()
        self.value = value


def a_kind(v):
    """'a number', 'text', 'a list' ... for messages."""
    t = type_name(v)
    if t in ("text", "null", "boolean"):
        return {"text": "text", "null": "null (kichuna)",
                "boolean": "a true/false value"}[t]
    if t[0] in "aeiou":
        return "an " + t
    return "a " + t


def looks_like_number(v):
    if not isinstance(v, str):
        return False
    try:
        float(v.strip())
        return True
    except ValueError:
        return False


class Interpreter:
    def __init__(self, out=None, input_lines=None, echo_input=False,
                 tracer=None, time_limit=None):
        self.out = out or sys.stdout
        self.input_lines = list(input_lines) if input_lines is not None else None
        self.echo_input = echo_input
        self.tracer = tracer
        self.time_limit = time_limit
        self.deadline = None
        self.echo_exprs = False
        self.call_depth = 0
        self.modules = {}
        self.module_stack = []          # (filename, source)
        self.main_module = None
        from .builtins import make_builtins
        self.builtins_env = Env()
        for name, b in make_builtins(self).items():
            self.builtins_env.define(name, b)
        self.globals = Env(self.builtins_env)
        if sys.getrecursionlimit() < 20000:
            sys.setrecursionlimit(20000)

    # ----------------------------------------------------------- running
    def run(self, source, filename="<program>"):
        self.main_module = (filename, source)
        if self.time_limit:
            self.deadline = time.time() + self.time_limit
        return self.run_module(source, filename, self.globals)

    def run_module(self, source, filename, env):
        try:
            tree = parse(source)
        except BeError as e:
            self.annotate(e, filename, source)
            raise
        self.module_stack.append((filename, source))
        try:
            self.exec_block(tree, env)
        except BeError as e:
            self.annotate(e, filename, source)
            raise
        except RecursionError:
            raise self.annotate(BeRuntimeError(
                "The program went too deep (a kaj calls itself too many times).",
                code="E21"), filename, source)
        finally:
            self.module_stack.pop()
        return env

    @staticmethod
    def annotate(err, filename, source):
        if err.source is None:
            err.filename = filename
            err.source = source
        return err

    def current_dir(self):
        for filename, _src in reversed(self.module_stack):
            if filename and not filename.startswith("<"):
                return os.path.dirname(os.path.abspath(filename))
        return os.getcwd()

    def resolve_path(self, path):
        if os.path.isabs(path):
            return path
        return os.path.join(self.current_dir(), path)

    def write(self, text):
        self.out.write(text)
        try:
            self.out.flush()
        except Exception:
            pass

    def check_time(self, node):
        if self.deadline is not None and time.time() > self.deadline:
            raise BeRuntimeError(
                "The program ran for more than %d seconds, so it was stopped. "
                "Does a loop never end?" % self.time_limit,
                code="E26").at(node)

    # -------------------------------------------------------- statements
    def exec_block(self, block, env):
        stmts = block.stmts
        # functions can be used before the line where they are written
        for s in stmts:
            if isinstance(s, N.FuncDef):
                env.define(s.name, self.make_function(s, env))
        for s in stmts:
            if isinstance(s, N.FuncDef):
                continue
            self.exec_stmt(s, env)

    def exec_stmt(self, stmt, env):
        tracer = self.tracer
        if tracer is not None:
            tracer.before(stmt, env, self)
        try:
            getattr(self, "s_" + type(stmt).__name__)(stmt, env)
        except BeError as e:
            raise e.at(stmt)
        if tracer is not None:
            tracer.after(stmt, env, self)

    def s_Let(self, s, env):
        env.define(s.name, self.eval(s.value, env))

    def s_Assign(self, s, env):
        target = s.target
        value = self.eval(s.value, env)
        if isinstance(target, N.Name):
            home = env.find(target.name)
            if home is None or home is self.builtins_env:
                if home is self.builtins_env:
                    raise BeNameError(
                        "'%s' is a built-in BE word. To make your own variable with "
                        "this name, use dhoro." % target.name,
                        target.line, target.col, code="E06",
                        fix="dhoro %s = ..." % target.name, length=len(target.name))
                hint = suggest(target.name, [n for n in env.all_names()
                                             if n not in self.builtins_env.vars])
                raise BeNameError(
                    "'%s' doesn't exist yet. The first time, make it with dhoro." % target.name,
                    target.line, target.col, code="E06", hint=hint,
                    fix="dhoro %s = %s" % (target.name, "..." if s.op != "=" else self.short(s.value)),
                    length=len(target.name))
            if s.op != "=":
                value = self.binop(s.op[0], home.vars[target.name], value, s)
            home.vars[target.name] = value
        elif isinstance(target, N.Index):
            obj = self.eval(target.obj, env)
            key = self.eval(target.index, env)
            if s.op != "=":
                value = self.binop(s.op[0], self.get_index(obj, key, target), value, s)
            self.set_index(obj, key, value, target)
        elif isinstance(target, N.Attr):
            obj = self.eval(target.obj, env)
            if isinstance(obj, NativeObject):
                if target.name not in obj.be_settable:
                    raise BeTypeError("'%s' of %s can't be changed." % (target.name, obj.be_type),
                                      target.line, target.col, code="E15")
                if s.op != "=":
                    value = self.binop(s.op[0], getattr(obj, target.name), value, s)
                setattr(obj, target.name, value)
                return
            if not isinstance(obj, BeInstance):
                raise BeTypeError("Only objects made from a shreni have fields you can set. "
                                  "This is %s." % a_kind(obj), target.line, target.col,
                                  code="E15",
                                  fix='use x["%s"] = ... for a dictionary' % target.name
                                  if isinstance(obj, dict) else None)
            if s.op != "=":
                value = self.binop(s.op[0], self.get_attr(obj, target.name, target), value, s)
            obj.fields[target.name] = value

    @staticmethod
    def short(node):
        if isinstance(node, N.Num):
            return show(node.value)
        if isinstance(node, N.Text):
            return '"%s"' % node.value
        return "..."

    def s_Print(self, s, env):
        texts = [self.to_text(self.eval(v, env)) for v in s.values]
        self.write(" ".join(texts) + "\n")

    def s_If(self, s, env):
        for cond, body in s.branches:
            if truthy(self.eval(cond, env)):
                self.exec_block(body, env)
                return
        if s.else_body is not None:
            self.exec_block(s.else_body, env)

    def run_loop_body(self, body, env, node):
        """Returns False when the loop must stop (thamo)."""
        self.check_time(node)
        try:
            self.exec_block(body, env)
        except BreakSignal:
            return False
        except ContinueSignal:
            pass
        return True

    def s_While(self, s, env):
        while truthy(self.eval(s.cond, env)):
            if not self.run_loop_body(s.body, env, s):
                break

    def s_Repeat(self, s, env):
        count = self.eval(s.count, env)
        if not is_number(count) or count != int(count) or count < 0:
            raise BeTypeError("ghuro ... bar needs a whole number like 3, but got %s." % self.describe(count),
                              s.count.line, s.count.col, code="E10",
                              fix="ghuro shonkha(x) bar { ... }" if looks_like_number(count) else None)
        for _ in range(int(count)):
            if not self.run_loop_body(s.body, env, s):
                break

    def s_ForRange(self, s, env):
        start = self.eval(s.start, env)
        end = self.eval(s.end, env)
        step = self.eval(s.step, env) if s.step is not None else None
        for label, v, node in (("start", start, s.start), ("end", end, s.end), ("dhap", step, s.step)):
            if v is not None and not is_number(v):
                raise BeTypeError("The %s of ghuro must be a number, but got %s." % (label, self.describe(v)),
                                  node.line, node.col, code="E10")
        if step is None:
            step = 1 if start <= end else -1
        if step == 0:
            raise BeRuntimeError("dhap 0 would loop forever. Use a number like 1 or 2.",
                                 s.step.line, s.step.col, code="E10")
        i = start
        while (step > 0 and i <= end) or (step < 0 and i >= end):
            env.define(s.var, i)
            if self.tracer is not None:
                self.tracer.loop_var(s.var, i, self)
            if not self.run_loop_body(s.body, env, s):
                break
            i += step

    def s_ForEach(self, s, env):
        it = self.eval(s.iterable, env)
        if isinstance(it, list):
            items = list(it)
        elif isinstance(it, str):
            items = list(it)
        elif isinstance(it, dict):
            items = list(it.keys())
        else:
            raise BeTypeError("protiti needs a list, text or dictionary, but got %s." % self.describe(it),
                              s.iterable.line, s.iterable.col, code="E10")
        for item in items:
            env.define(s.var, item)
            if self.tracer is not None:
                self.tracer.loop_var(s.var, item, self)
            if not self.run_loop_body(s.body, env, s):
                break

    def s_Break(self, s, env):
        raise BreakSignal()

    def s_Continue(self, s, env):
        raise ContinueSignal()

    def s_Return(self, s, env):
        raise ReturnSignal(self.eval(s.value, env) if s.value is not None else None)

    def s_FuncDef(self, s, env):
        env.define(s.name, self.make_function(s, env))

    def make_function(self, s, env, is_method=False):
        module = self.module_stack[-1] if self.module_stack else None
        return BeFunction(s.name, s.params, s.body, env, self, module, is_method)

    def s_ClassDef(self, s, env):
        parent = None
        if s.parent is not None:
            parent = self.eval(s.parent, env)
            if not isinstance(parent, BeClass):
                raise BeTypeError("A shreni can only come from another shreni, but %s is %s."
                                  % (self.short(s.parent), a_kind(parent)),
                                  s.parent.line, s.parent.col, code="E10")
        methods = {}
        for m in s.methods:
            methods[m.name] = self.make_function(m, env, is_method=True)
        env.define(s.name, BeClass(s.name, parent, methods))

    def find_package(self, name):
        """anao "mathkit" looks for be_packages/mathkit in this folder or a parent."""
        folder = self.current_dir()
        while True:
            pkg = os.path.join(folder, "be_packages", name)
            if os.path.isdir(pkg):
                main = "main.be"
                manifest = os.path.join(pkg, "be.json")
                if os.path.exists(manifest):
                    import json
                    try:
                        with open(manifest, encoding="utf-8") as f:
                            main = json.load(f).get("main", main)
                    except ValueError:
                        pass
                return os.path.join(pkg, main)
            parent = os.path.dirname(folder)
            if parent == folder:
                return None
            folder = parent

    def s_Import(self, s, env):
        if os.environ.get("BE_SANDBOX"):
            raise BeRuntimeError("anao is turned off in the online playground. "
                                 "It works on your own computer.", s.line, s.col, code="E16")
        path = self.resolve_path(s.path)
        if not os.path.exists(path) and not path.endswith(".be") and os.path.exists(path + ".be"):
            path += ".be"
        if not os.path.exists(path) and "/" not in s.path and not s.path.endswith(".be"):
            found = self.find_package(s.path)
            if found and os.path.exists(found):
                path = found
        if not os.path.exists(path):
            fix = None
            if "/" not in s.path and not s.path.endswith(".be"):
                fix = "install the package first: be pkg install %s" % s.path
            raise BeRuntimeError("File or package not found: %s" % s.path, s.line, s.col,
                                 code="E19", fix=fix, length=5)
        path = os.path.abspath(path)
        if path not in self.modules:
            with open(path, encoding="utf-8") as f:
                source = f.read()
            mod_env = Env(self.builtins_env)
            self.modules[path] = mod_env     # set early so a loop of imports stops
            self.run_module(source, path, mod_env)
        for name, value in self.modules[path].vars.items():
            if not name.startswith("_"):
                env.define(name, value)

    def s_Try(self, s, env):
        try:
            self.exec_block(s.body, env)
        except BeError as e:
            if s.handler is None:
                return
            if s.err_name:
                env.define(s.err_name, e.value if isinstance(e, BeThrown) else e.message)
            self.exec_block(s.handler, env)

    def s_Throw(self, s, env):
        value = self.eval(s.value, env)
        raise BeThrown(value, self.to_text(value), line=s.line, col=s.col)

    def s_ExprStmt(self, s, env):
        value = self.eval(s.expr, env)
        if self.echo_exprs and env is self.globals and value is not None:
            self.write(show(value, nested=isinstance(value, str)) + "\n")

    # ------------------------------------------------------- expressions
    def eval(self, node, env):
        return getattr(self, "e_" + type(node).__name__)(node, env)

    def e_Num(self, n, env):
        return n.value

    def e_Text(self, n, env):
        return n.value

    def e_Template(self, n, env):
        out = []
        for part in n.parts:
            out.append(part if isinstance(part, str) else self.to_text(self.eval(part, env)))
        return "".join(out)

    def e_Bool(self, n, env):
        return n.value

    def e_Null(self, n, env):
        return None

    def e_Name(self, n, env):
        home = env.find(n.name)
        if home is not None:
            return home.vars[n.name]
        raise self.unknown_name(n, env)

    def unknown_name(self, n, env):
        name = n.name
        if name in ENGLISH_HINTS:
            return BeNameError("'%s' is not a BE word." % name, n.line, n.col,
                               code="E01", hint=ENGLISH_HINTS[name], length=len(name))
        candidates = list(env.all_names()) + list(KEYWORDS)
        hint = suggest(name, candidates)
        if hint in KEYWORDS and hint.lower() == name.lower():
            return BeNameError("BE words are written in small letters.", n.line, n.col,
                               code="E01", hint=hint, length=len(name))
        fix = None
        if hint is None:
            fix = 'make it first: dhoro %s = ...   (or if you meant text: "%s")' % (name, name)
        return BeNameError("'%s' doesn't exist yet." % name, n.line, n.col,
                           code="E05", hint=hint, fix=fix, length=len(name))

    def e_ListLit(self, n, env):
        return [self.eval(x, env) for x in n.items]

    def e_DictLit(self, n, env):
        d = {}
        for k, v in n.pairs:
            key = self.eval(k, env)
            self.check_key(key, k)
            d[key] = self.eval(v, env)
        return d

    def check_key(self, key, node):
        if isinstance(key, (list, dict)) or not (key is None or isinstance(key, (str, int, float, bool))):
            raise BeTypeError("A dictionary key must be text or a number, not %s." % a_kind(key),
                              node.line, node.col, code="E10")

    def e_FuncLit(self, n, env):
        module = self.module_stack[-1] if self.module_stack else None
        return BeFunction(None, n.params, n.body, env, self, module)

    def e_BinOp(self, n, env):
        left = self.eval(n.left, env)
        right = self.eval(n.right, env)
        return self.binop(n.op, left, right, n)

    def binop(self, op, a, b, node):
        if op == "+":
            if isinstance(a, str) or isinstance(b, str):
                return self.to_text(a) + self.to_text(b)
            if is_number(a) and is_number(b):
                return a + b
            if isinstance(a, list) and isinstance(b, list):
                return a + b
        elif is_number(a) and is_number(b):
            if op == "-":
                return a - b
            if op == "*":
                return a * b
            if op in ("/", "%"):
                if b == 0:
                    raise BeRuntimeError("Can't divide by zero.", node.line, node.col, code="E13")
                if op == "/":
                    r = a / b
                    return int(r) if isinstance(a, int) and isinstance(b, int) and a % b == 0 else r
                return a % b
        elif op == "*" and isinstance(a, (str, list)) and is_number(b) and b == int(b):
            return a * int(b)
        elif op == "*" and isinstance(b, (str, list)) and is_number(a) and a == int(a):
            return b * int(a)
        if op == "*" and (isinstance(a, (str, list)) or isinstance(b, (str, list))):
            n = b if isinstance(a, (str, list)) else a
            if is_number(n):
                raise BeTypeError("To repeat with *, use a whole number, not %s." % show(n),
                                  node.line, node.col, code="E10", fix="round it first: gol(x)")
        fix = None
        if looks_like_number(a) or looks_like_number(b):
            fix = "turn the text into a number first with shonkha(...)"
        raise BeTypeError("Can't use %s with %s and %s." % (op, a_kind(a), a_kind(b)),
                          node.line, node.col, code="E10", fix=fix)

    def e_Compare(self, n, env):
        a = self.eval(n.left, env)
        b = self.eval(n.right, env)
        op = n.op
        if op == "==":
            return self.equal(a, b)
        if op == "!=":
            return not self.equal(a, b)
        if op == "moddhe":
            if isinstance(b, str):
                if not isinstance(a, str):
                    a = self.to_text(a)
                return a in b
            if isinstance(b, list):
                return any(self.equal(a, x) for x in b)
            if isinstance(b, dict):
                return a in b if not isinstance(a, (list, dict)) else False
            raise BeTypeError("moddhe checks inside a list, text or dictionary, not %s." % a_kind(b),
                              n.line, n.col, code="E10")
        if (is_number(a) and is_number(b)) or (isinstance(a, str) and isinstance(b, str)):
            if op == "<":
                return a < b
            if op == ">":
                return a > b
            if op == "<=":
                return a <= b
            return a >= b
        fix = None
        if looks_like_number(a) or looks_like_number(b):
            fix = "turn the text into a number first with shonkha(...)"
        raise BeTypeError("Can't compare %s with %s using %s." % (a_kind(a), a_kind(b), op),
                          n.line, n.col, code="E10", fix=fix)

    def equal(self, a, b):
        if isinstance(a, bool) != isinstance(b, bool):
            return False
        if isinstance(a, list) and isinstance(b, list):
            return len(a) == len(b) and all(self.equal(x, y) for x, y in zip(a, b))
        try:
            return a == b
        except Exception:
            return a is b

    def e_Logic(self, n, env):
        left = truthy(self.eval(n.left, env))
        if n.op == "ebong":
            return left and truthy(self.eval(n.right, env))
        return left or truthy(self.eval(n.right, env))

    def e_Unary(self, n, env):
        v = self.eval(n.operand, env)
        if n.op == "na":
            return not truthy(v)
        if not is_number(v):
            raise BeTypeError("Can't put - in front of %s." % a_kind(v), n.line, n.col, code="E10")
        return -v

    def e_Call(self, n, env):
        if isinstance(n.func, N.Attr):
            obj = self.eval(n.func.obj, env)
            args = [self.eval(a, env) for a in n.args]
            if isinstance(obj, (list, str, dict)) or is_number(obj):
                # fruits.jukto("aam") is the same as jukto(fruits, "aam")
                b = self.builtins_env.vars.get(n.func.name)
                if isinstance(b, Builtin) and n.func.name not in ("python", "jiggesh", "shomoy"):
                    return self.call_value(b, [obj] + args, n, n.func.name)
                hint = suggest(n.func.name, list(BUILTINS_DOC), ENGLISH_HINTS)
                raise BeNameError("%s has no method '%s'." % (a_kind(obj).capitalize(), n.func.name),
                                  n.func.line, n.func.col, code="E15", hint=hint,
                                  length=len(n.func.name))
            func = self.get_attr(obj, n.func.name, n.func)
            return self.call_value(func, args, n, n.func.name)
        func = self.eval(n.func, env)
        args = [self.eval(a, env) for a in n.args]
        name = n.func.name if isinstance(n.func, N.Name) else None
        return self.call_value(func, args, n, name)

    def call_value(self, func, args, node, name=None):
        if isinstance(func, Builtin):
            self.check_count(func.name, len(args), func.min_args, func.max_args, None, node)
            try:
                return func.fn(*args)
            except BeError as e:
                raise e.at(node)
            except (ReturnSignal, BreakSignal, ContinueSignal, KeyboardInterrupt):
                raise
            except RecursionError:
                raise
            except Exception as e:
                raise BeRuntimeError("%s() failed: %s" % (func.name, e)).at(node)
        if isinstance(func, (BeFunction, BoundMethod)):
            return self.call_function(func, args, node)
        if isinstance(func, BeClass):
            obj = BeInstance(func)
            init, owner = func.find_method(INIT_METHOD)
            if init is not None:
                self.call_function(BoundMethod(init, obj, owner), args, node)
            elif args:
                raise BeTypeError("shreni %s has no %s method, so it takes no inputs."
                                  % (func.name, INIT_METHOD), code="E09",
                                  fix="kaj %s(naam) { ei.naam = naam }" % INIT_METHOD).at(node)
            return obj
        if callable(func) and not isinstance(func, (BeInstance,)) and type_name(func).startswith("python"):
            native = isinstance(getattr(func, "__self__", None), NativeObject)
            if native:
                self.check_native_count(func, args, node, name)
            try:
                result = func(*args)
            except BeError as e:
                raise e.at(node)
            except (ReturnSignal, BreakSignal, ContinueSignal, KeyboardInterrupt, RecursionError):
                raise
            except Exception as e:
                raise BeRuntimeError("%s error: %s" % ("BE" if native else "Python", e)).at(node)
            return list(result) if isinstance(result, tuple) else result
        what = ("'%s' is %s" % (name, a_kind(func))) if name else "This is %s" % a_kind(func)
        raise BeTypeError("%s, not a kaj, so it can't be called with ( )." % what,
                          code="E14").at(node)

    def check_native_count(self, func, args, node, name):
        import inspect
        try:
            sig = inspect.signature(func)
        except (TypeError, ValueError):
            return
        params = list(sig.parameters.values())
        if any(p.kind == p.VAR_POSITIONAL for p in params):
            return
        lo = sum(1 for p in params if p.default is p.empty)
        self.check_count(name or func.__name__, len(args), lo, len(params),
                         [p.name for p in params], node)

    def check_count(self, fname, got, lo, hi, param_names, node):
        if lo <= got and (hi is None or got <= hi):
            return
        if hi is None:
            need = "at least %d" % lo
        elif lo == hi:
            need = str(lo)
        else:
            need = "%d to %d" % (lo, hi)
        word = "input" if need == "1" else "inputs"
        names = " (%s)" % ", ".join(param_names) if param_names else ""
        raise BeTypeError("'%s' needs %s %s%s, but got %d." % (fname, need, word, names, got),
                          code="E09").at(node)

    def call_function(self, func, args, node):
        bound = None
        if isinstance(func, BoundMethod):
            bound, func = func, func.func
        params = func.params
        required = sum(1 for _p, d in params if d is None)
        fname = func.name or "kaj"
        self.check_count(fname, len(args), required, len(params), [p for p, _d in params], node)
        if self.call_depth >= MAX_CALL_DEPTH:
            raise BeRuntimeError("'%s' called itself too many times (%d deep). "
                                 "Does it have a stopping point?" % (fname, MAX_CALL_DEPTH),
                                 code="E21").at(node)
        env = Env(func.closure)
        if bound is not None:
            env.define("ei", bound.instance)
            env.define("__owner__", bound.owner)
        for i, (pname, default) in enumerate(params):
            env.define(pname, args[i] if i < len(args) else self.eval(default, env))
        if self.tracer is not None:
            self.tracer.call(fname, params, args, self)
        self.call_depth += 1
        pushed = func.module is not None
        if pushed:
            self.module_stack.append(func.module)
        result = None
        try:
            self.exec_block(func.body, env)
        except ReturnSignal as r:
            result = r.value
        except BeError as e:
            if pushed:
                self.annotate(e, *func.module)
            raise
        finally:
            self.call_depth -= 1
            if pushed:
                self.module_stack.pop()
        if self.tracer is not None:
            self.tracer.returned(fname, result, self)
        return result

    def e_Index(self, n, env):
        obj = self.eval(n.obj, env)
        key = self.eval(n.index, env)
        return self.get_index(obj, key, n)

    def position(self, obj, key, node, what):
        if not is_number(key) or key != int(key):
            raise BeTypeError("A position must be a whole number like 0 or 1, not %s." % self.describe(key),
                              node.line, node.col, code="E10")
        i = int(key)
        size = len(obj)
        if -size <= i < size:
            return i
        if size == 0:
            msg = "The %s is empty, so there is no position %d." % (what, i)
        else:
            msg = ("The %s has %d item%s, so positions go from 0 to %d. You asked for %d."
                   % (what, size, "" if size == 1 else "s", size - 1, i))
        raise BeRuntimeError(msg, node.line, node.col, code="E11")

    def get_index(self, obj, key, node):
        if isinstance(obj, list):
            return obj[self.position(obj, key, node, "list")]
        if isinstance(obj, str):
            return obj[self.position(obj, key, node, "text")]
        if isinstance(obj, dict):
            if key in obj and not isinstance(key, (list, dict)):
                return obj[key]
            keys = [k for k in obj if isinstance(k, str)]
            hint = suggest(key, keys) if isinstance(key, str) else None
            raise BeRuntimeError("The dictionary has no key %s." % show(key, True),
                                 node.line, node.col, code="E12",
                                 hint=show(hint, True) if hint else None)
        raise BeTypeError("Can't use [ ] on %s." % a_kind(obj), node.line, node.col, code="E10")

    def set_index(self, obj, key, value, node):
        if isinstance(obj, list):
            obj[self.position(obj, key, node, "list")] = value
            return
        if isinstance(obj, dict):
            self.check_key(key, node)
            obj[key] = value
            return
        if isinstance(obj, str):
            raise BeTypeError("Text can't be changed letter by letter. Make a new text instead.",
                              node.line, node.col, code="E10",
                              fix='bodlao(text, "old", "new")')
        raise BeTypeError("Can't use [ ] on %s." % a_kind(obj), node.line, node.col, code="E10")

    def e_Attr(self, n, env):
        obj = self.eval(n.obj, env)
        if isinstance(obj, (list, str, dict)) and n.name in self.builtins_env.vars:
            raise BeTypeError("'%s' is a kaj. Add ( ) to use it." % n.name, n.line, n.col,
                              code="E14", fix="x.%s()" % n.name)
        return self.get_attr(obj, n.name, n)

    def get_attr(self, obj, name, node):
        if isinstance(obj, BeInstance):
            if name in obj.fields:
                return obj.fields[name]
            method, owner = obj.cls.find_method(name)
            if method is not None:
                return BoundMethod(method, obj, owner)
            candidates = list(obj.fields) + list(obj.cls.all_method_names())
            raise BeNameError("%s has no field or method '%s'." % (obj.cls.name, name),
                              node.line, node.col, code="E15",
                              hint=suggest(name, candidates), length=len(name))
        if isinstance(obj, BeClass):
            method, _owner = obj.find_method(name)
            if method is not None:
                return method
            raise BeNameError("shreni %s has no method '%s'." % (obj.name, name),
                              node.line, node.col, code="E15",
                              hint=suggest(name, list(obj.all_method_names())), length=len(name))
        if isinstance(obj, NativeObject):
            if name in obj.be_fields or name in obj.be_methods:
                return getattr(obj, name)
            candidates = list(obj.be_fields) + list(obj.be_methods)
            raise BeNameError("%s has no field or method '%s'." % (obj.be_type, name),
                              node.line, node.col, code="E15",
                              hint=suggest(name, candidates, ENGLISH_HINTS), length=len(name))
        if isinstance(obj, dict):
            raise BeTypeError("Dictionaries use [ ] to get a value.", node.line, node.col,
                              code="E15", fix='x["%s"]' % name)
        if type_name(obj).startswith("python"):
            try:
                return getattr(obj, name)
            except AttributeError:
                raise BeNameError("The Python value has no '%s'." % name, node.line, node.col,
                                  code="E15")
        raise BeTypeError("%s has no field '%s'." % (a_kind(obj).capitalize(), name),
                          node.line, node.col, code="E15")

    def e_This(self, n, env):
        home = env.find("ei")
        if home is None:
            raise BeNameError("ei only works inside a method of a shreni.", n.line, n.col,
                              code="E05")
        return home.vars["ei"]

    def e_SuperAttr(self, n, env):
        home = env.find("__owner__")
        if home is None:
            raise BeNameError("upor only works inside a method of a shreni.", n.line, n.col,
                              code="E05")
        owner = home.vars["__owner__"]
        instance = env.find("ei").vars["ei"]
        if owner.parent is None:
            raise BeNameError("shreni %s has no parent, so upor can't be used." % owner.name,
                              n.line, n.col, code="E15")
        method, found = owner.parent.find_method(n.name)
        if method is None:
            raise BeNameError("The parent shreni has no method '%s'." % n.name,
                              n.line, n.col, code="E15")
        return BoundMethod(method, instance, found)

    # ----------------------------------------------------------- helpers
    def to_text(self, v):
        if isinstance(v, BeInstance):
            method, owner = v.cls.find_method("lekha")
            if method is not None:
                return self.to_text(self.call_function(BoundMethod(method, v, owner), [], None))
        return show(v)

    def describe(self, v):
        if isinstance(v, str):
            return 'the text "%s"' % v
        if v is None:
            return "null (kichuna)"
        if is_number(v):
            return "the number %s" % show(v)
        return a_kind(v)
