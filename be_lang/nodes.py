"""The syntax tree (AST): what the parser builds and the interpreter runs."""


class Node:
    fields = ()

    def __init__(self, *args, line=None, col=None):
        if len(args) != len(self.fields):
            raise TypeError("%s needs %d fields" % (type(self).__name__, len(self.fields)))
        for name, value in zip(self.fields, args):
            setattr(self, name, value)
        self.line = line
        self.col = col

    def __repr__(self):
        inner = ", ".join("%s=%r" % (f, getattr(self, f)) for f in self.fields)
        return "%s(%s)" % (type(self).__name__, inner)


def _node(name, fields=""):
    return type(name, (Node,), {"fields": tuple(fields.split())})


# ---- expressions
Num = _node("Num", "value")
Text = _node("Text", "value")
Template = _node("Template", "parts")         # parts: str or expression node
Bool = _node("Bool", "value")
Null = _node("Null")
Name = _node("Name", "name")
ListLit = _node("ListLit", "items")
DictLit = _node("DictLit", "pairs")           # list of (key_expr, value_expr)
FuncLit = _node("FuncLit", "params body")     # params: list of (name, default)
BinOp = _node("BinOp", "op left right")       # + - * / %
Compare = _node("Compare", "op left right")   # == != < > <= >= moddhe
Logic = _node("Logic", "op left right")       # ebong othoba
Unary = _node("Unary", "op operand")          # - na
Call = _node("Call", "func args")
Index = _node("Index", "obj index")
Attr = _node("Attr", "obj name")
This = _node("This")
SuperAttr = _node("SuperAttr", "name")

# ---- statements
Let = _node("Let", "name value")
Assign = _node("Assign", "target op value")   # op: = += -= *= /=
Print = _node("Print", "values")
If = _node("If", "branches else_body")        # branches: list of (cond, body)
While = _node("While", "cond body")
Repeat = _node("Repeat", "count body")
ForRange = _node("ForRange", "var start end step body")
ForEach = _node("ForEach", "var iterable body")
Break = _node("Break")
Continue = _node("Continue")
FuncDef = _node("FuncDef", "name params body")
Return = _node("Return", "value")
ClassDef = _node("ClassDef", "name parent methods")
Import = _node("Import", "path")
Try = _node("Try", "body err_name handler")
Throw = _node("Throw", "value")
ExprStmt = _node("ExprStmt", "expr")
Block = _node("Block", "stmts")
