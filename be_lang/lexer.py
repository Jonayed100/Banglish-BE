"""Lexer: turns BE source text into a list of tokens.

Token kinds:
  NUM   a number            42, 3.5
  STR   text                "Hello {naam}"   (value = list of parts)
  NAME  a name              naam, fruits
  KW    a BE keyword        dhoro, jodi ...  (value = the keyword)
  OP    a symbol            + - == { } ...
  NL    end of a statement  (a new line or ;)
  EOF   end of the file
"""

from .errors import BeSyntaxError
from .words import KEYWORDS

TWO_CHAR_OPS = ("==", "!=", "<=", ">=", "+=", "-=", "*=", "/=")
ONE_CHAR_OPS = "+-*/%<>=()[]{},.:"

ESCAPES = {"n": "\n", "t": "\t", "\\": "\\", '"': '"', "'": "'",
           "0": "\0", "{": "{", "}": "}"}

# A line that starts with one of these continues the line before it.
CONTINUE_STARTS = ("+", "*", "/", "%", "==", "!=", "<", ">", ".")
CONTINUE_WORDS = ("ebong", "othoba")


class Token:
    __slots__ = ("kind", "value", "line", "col", "length")

    def __init__(self, kind, value, line, col, length=1):
        self.kind = kind
        self.value = value
        self.line = line
        self.col = col
        self.length = length

    def __repr__(self):
        return "Token(%s, %r, %d:%d)" % (self.kind, self.value, self.line, self.col)


def _is_name_start(ch):
    return ch == "_" or ch.isalpha()


def _is_name_char(ch):
    return ch == "_" or ch.isalnum()


class Lexer:
    def __init__(self, source, line_offset=0, col_offset=0):
        self.src = source
        self.pos = 0
        self.line = 1 + line_offset
        self.col = 1 + col_offset
        self.tokens = []
        self.stack = []         # open brackets: ( [ {

    # -- helpers
    def peek(self, k=0):
        p = self.pos + k
        return self.src[p] if p < len(self.src) else ""

    def advance(self):
        ch = self.src[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def add(self, kind, value, line, col, length=1):
        self.tokens.append(Token(kind, value, line, col, length))

    def add_newline(self, line, col):
        if self.tokens and self.tokens[-1].kind != "NL":
            self.add("NL", None, line, col)

    # -- main loop
    def tokenize(self):
        while self.pos < len(self.src):
            ch = self.peek()
            if ch in " \t\r":
                self.advance()
            elif ch == "#":
                while self.pos < len(self.src) and self.peek() != "\n":
                    self.advance()
            elif ch == "\n":
                line, col = self.line, self.col
                self.advance()
                inside_parens = self.stack and self.stack[-1] in "(["
                if not inside_parens and not self._next_line_continues():
                    self.add_newline(line, col)
            elif ch == ";":
                self.add_newline(self.line, self.col)
                self.advance()
            elif ch.isdigit():
                self.read_number()
            elif ch in "\"'":
                self.read_string()
            elif _is_name_start(ch):
                self.read_name()
            else:
                self.read_op()
        self.add_newline(self.line, self.col)
        self.add("EOF", None, self.line, self.col)
        return self.tokens

    def _next_line_continues(self):
        """True when the next real line starts with an operator like + or ebong."""
        p = self.pos
        src = self.src
        while p < len(src):
            # skip blank and comment-only lines
            q = p
            while q < len(src) and src[q] in " \t\r":
                q += 1
            if q < len(src) and src[q] == "#":
                while q < len(src) and src[q] != "\n":
                    q += 1
            if q < len(src) and src[q] == "\n":
                p = q + 1
                continue
            rest = src[q:q + 8]
            if rest.startswith(CONTINUE_STARTS):
                return True
            for w in CONTINUE_WORDS:
                if rest.startswith(w) and (len(rest) == len(w) or not _is_name_char(rest[len(w)])):
                    return True
            return False
        return False

    def read_number(self):
        line, col, start = self.line, self.col, self.pos
        while self.peek().isdigit():
            self.advance()
        is_float = False
        if self.peek() == "." and self.peek(1).isdigit():
            is_float = True
            self.advance()
            while self.peek().isdigit():
                self.advance()
        text = self.src[start:self.pos]
        value = float(text) if is_float else int(text)
        self.add("NUM", value, line, col, len(text))

    def read_name(self):
        line, col, start = self.line, self.col, self.pos
        while self.pos < len(self.src) and _is_name_char(self.peek()):
            self.advance()
        word = self.src[start:self.pos]
        if word in KEYWORDS:
            self.add("KW", word, line, col, len(word))
        else:
            self.add("NAME", word, line, col, len(word))

    def read_op(self):
        line, col = self.line, self.col
        two = self.peek() + self.peek(1)
        if two in TWO_CHAR_OPS:
            self.advance()
            self.advance()
            self.add("OP", two, line, col, 2)
            return
        ch = self.peek()
        if ch in ONE_CHAR_OPS:
            self.advance()
            if ch in "([{":
                self.stack.append(ch)
            elif ch in ")]}" and self.stack:
                self.stack.pop()
            self.add("OP", ch, line, col, 1)
            return
        if ch == "!":
            raise BeSyntaxError("'!' is not used in BE. To say 'not', write na.",
                                line, col, code="E16", fix="jodi na pass { ... }")
        if ch == "&" or ch == "|":
            word = "ebong" if ch == "&" else "othoba"
            raise BeSyntaxError("'%s' is not used in BE. Write %s instead." % (ch, word),
                                line, col, code="E01", hint=word)
        raise BeSyntaxError("BE does not understand the symbol '%s'." % ch,
                            line, col, code="E16")

    def read_string(self):
        quote = self.advance()
        line, col = self.line, self.col - 1
        parts = []          # list of str or ("expr", source, line, col)
        buf = []
        while True:
            if self.pos >= len(self.src) or self.peek() == "\n":
                raise BeSyntaxError(
                    "This text is not closed. It starts with %s but never ends." % quote,
                    line, col, code="E03",
                    fix="put a %s at the end of the text" % quote)
            ch = self.advance()
            if ch == quote:
                break
            if ch == "\\":
                if self.pos >= len(self.src):
                    continue
                nxt = self.advance()
                buf.append(ESCAPES.get(nxt, "\\" + nxt))
            elif ch == "{":
                if buf:
                    parts.append("".join(buf))
                    buf = []
                e_line, e_col = self.line, self.col
                start = self.pos
                depth = 1
                while True:
                    if self.pos >= len(self.src) or self.peek() == "\n":
                        raise BeSyntaxError(
                            "The '{' inside this text is never closed with '}'.",
                            line, col, code="E03",
                            fix="write \\{ if you want to show a real { in text")
                    c = self.peek()
                    if c == "{":
                        depth += 1
                    elif c == "}":
                        depth -= 1
                        if depth == 0:
                            break
                    self.advance()
                expr_src = self.src[start:self.pos]
                self.advance()  # the closing }
                if not expr_src.strip():
                    raise BeSyntaxError("Empty {} inside text. Put a name inside, like {naam}.",
                                        e_line, e_col - 1, code="E16")
                parts.append(("expr", expr_src, e_line, e_col))
            else:
                buf.append(ch)
        if buf or not parts:
            parts.append("".join(buf))
        length = self.col - col
        self.add("STR", parts, line, col, length)


def tokenize(source, line_offset=0, col_offset=0):
    return Lexer(source, line_offset, col_offset).tokenize()
