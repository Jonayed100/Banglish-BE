"""Runtime values that are not plain Python values.

BE uses normal Python values where it can:
  number -> int / float, text -> str, sotti/mittha -> bool,
  kichuna -> None, list -> list, dictionary -> dict.
"""


class BeFunction:
    def __init__(self, name, params, body, closure, interp, module=None, is_method=False):
        self.name = name
        self.params = params          # list of (name, default node)
        self.body = body
        self.closure = closure
        self.interp = interp
        self.module = module          # (filename, source) where it was written
        self.is_method = is_method

    def bind(self, instance, owner):
        return BoundMethod(self, instance, owner)

    def __call__(self, *args):
        # lets Python libraries call BE functions (for example as a sort key)
        return self.interp.call_value(self, list(args), None)

    def __repr__(self):
        return "<kaj %s>" % (self.name or "(no name)")


class BoundMethod:
    def __init__(self, func, instance, owner):
        self.func = func
        self.instance = instance
        self.owner = owner            # the class where the method was found

    @property
    def name(self):
        return self.func.name

    def __call__(self, *args):
        return self.func.interp.call_value(self, list(args), None)


class Builtin:
    def __init__(self, name, fn, min_args, max_args):
        self.name = name
        self.fn = fn
        self.min_args = min_args
        self.max_args = max_args      # None = no limit

    def __call__(self, *args):
        return self.fn(*args)

    def __repr__(self):
        return "<kaj %s>" % self.name


class BeClass:
    def __init__(self, name, parent, methods):
        self.name = name
        self.parent = parent
        self.methods = methods        # name -> BeFunction

    def find_method(self, name):
        cls = self
        while cls is not None:
            if name in cls.methods:
                return cls.methods[name], cls
            cls = cls.parent
        return None, None

    def all_method_names(self):
        names, cls = set(), self
        while cls is not None:
            names.update(cls.methods)
            cls = cls.parent
        return names

    def __repr__(self):
        return "<shreni %s>" % self.name


class BeInstance:
    def __init__(self, cls):
        self.cls = cls
        self.fields = {}

    def __repr__(self):
        return "<%s>" % self.cls.name


class NativeObject:
    """A value made by BE itself in Python: a website, a window, a request ...

    be_fields:   names BE code can read      (x.naam)
    be_methods:  names BE code can call      (x.kaj())
    be_settable: names BE code can change    (x.naam = ...)
    """
    be_type = "object"
    be_fields = ()
    be_methods = ()
    be_settable = ()

    def be_show(self):
        return "<%s>" % self.be_type


class Env:
    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent

    def find(self, name):
        env = self
        while env is not None:
            if name in env.vars:
                return env
            env = env.parent
        return None

    def define(self, name, value):
        self.vars[name] = value

    def all_names(self):
        names, env = set(), self
        while env is not None:
            names.update(env.vars)
            env = env.parent
        return names


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def type_name(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "boolean"
    if is_number(v):
        return "number"
    if isinstance(v, str):
        return "text"
    if isinstance(v, list):
        return "list"
    if isinstance(v, dict):
        return "dictionary"
    if isinstance(v, (BeFunction, Builtin, BoundMethod)):
        return "kaj"
    if isinstance(v, BeClass):
        return "shreni"
    if isinstance(v, BeInstance):
        return v.cls.name
    if isinstance(v, NativeObject):
        return v.be_type
    return "python " + type(v).__name__


def show_number(n):
    if isinstance(n, float):
        if n != n:
            return "NaN"
        if n in (float("inf"), float("-inf")):
            return "infinity" if n > 0 else "-infinity"
        if n.is_integer() and abs(n) < 1e16:
            return str(int(n))
        return repr(n)
    return str(n)


def show(v, nested=False):
    """The text BE prints for a value.

    Code is Banglish, everything BE shows is English:
    sotti -> true, mittha -> false, kichuna -> null
    """
    if v is None:
        return "null"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if is_number(v):
        return show_number(v)
    if isinstance(v, str):
        if nested:
            return '"' + v.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
        return v
    if isinstance(v, list):
        return "[" + ", ".join(show(x, True) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ", ".join("%s: %s" % (show(k, True), show(x, True)) for k, x in v.items()) + "}"
    if isinstance(v, BeInstance):
        method, _owner = v.cls.find_method("lekha")
        if method is None and v.fields:
            inner = ", ".join("%s: %s" % (k, show(x, True)) for k, x in v.fields.items())
            return "%s(%s)" % (v.cls.name, inner)
        return "<%s>" % v.cls.name
    if isinstance(v, BoundMethod):
        return "<kaj %s>" % v.func.name
    if isinstance(v, NativeObject):
        return v.be_show()
    return repr(v)


def truthy(v):
    if v is None or v is False:
        return False
    if is_number(v):
        return v != 0
    if isinstance(v, (str, list, dict)):
        return len(v) > 0
    return True
