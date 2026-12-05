"""Desktop apps (windows) in BE, using Python's tkinter.

    dhoro w = janala("Counter", 360, 220)
    dhoro lekha_ti = w.lekha("0")
    lekha_ti.akar(32)
    dhoro sari_ti = w.sari()
    sari_ti.botam("+1", kaj () { ... })
    dhoro ghor_ti = w.ghor("type here")
    ghor_ti.man()                 # what the user typed
    lekha_ti.bodlao("new text")   # change the text
    w.pechon("#16201b")           # background color
    w.chabi_chap(kaj (chabi_ti) { dekhao chabi_ti })   # key presses
    w.pore(2, kaj () { ... })     # run after 2 seconds
    w.bondho()                    # close

The window opens when your program reaches its end.
"""

import os
import sys

from .errors import BeError, BeRuntimeError, BeTypeError, format_error
from .values import NativeObject, is_number

KEY_NAMES = {"Return": "enter", "KP_Enter": "enter", "BackSpace": "backspace",
             "Escape": "escape", "Tab": "tab", "space": "space", "Left": "left",
             "Right": "right", "Up": "up", "Down": "down", "Delete": "delete"}


class _App:
    """One Tk root for the whole program."""
    root = None
    windows = []


def _tk():
    if os.environ.get("BE_NO_SERVER"):
        raise BeRuntimeError("Windows can't open here. Run this file from the terminal: "
                             "./be run yourfile.be", code="E16")
    try:
        import tkinter
        return tkinter
    except ImportError:
        raise BeRuntimeError("Windows need Python's tkinter, which is not installed. "
                             "On a Mac: brew install python-tk", code="E19")


def _call(interp, func, args):
    """Run a BE kaj from a button or timer. Errors are shown, the app keeps going."""
    try:
        return interp.call_value(func, list(args), None)
    except BeError as e:
        if e.source is None and interp.module_stack:
            e.filename, e.source = interp.module_stack[0]
        elif e.source is None and interp.main_module:
            e.filename, e.source = interp.main_module
        sys.stderr.write(format_error(e) + "\n")
        sys.stderr.flush()
    return None


def _color(value, what):
    if not isinstance(value, str):
        raise BeTypeError('%s needs a color as text, like "red" or "#16201b".' % what, code="E10")
    return value


class Widget(NativeObject):
    be_methods = ("bodlao", "man", "rong", "pechon", "akar", "dane", "lukao", "dekhao_abar")

    def __init__(self, interp, kind, tkwidget, var=None):
        self.interp = interp
        self.be_type = kind
        self.w = tkwidget
        self.var = var
        self.packed = {}

    def bodlao(self, text):
        text = self.interp.to_text(text)
        if self.var is not None:
            self.var.set(text)
        else:
            self.w.configure(text=text)
        return None

    def man(self):
        if self.var is not None:
            value = self.var.get()
        else:
            value = self.w.cget("text")
        from .web import _maybe_number
        return _maybe_number(value) if isinstance(value, str) else value

    def rong(self, color):
        self.w.configure(fg=_color(color, "rong"))
        return None

    def pechon(self, color):
        self.w.configure(bg=_color(color, "pechon"))
        return None

    def akar(self, size):
        if not is_number(size):
            raise BeTypeError("akar needs a number, like 24.", code="E10")
        self.w.configure(font=("Helvetica", int(size)))
        return None

    def dane(self):
        self.w.pack_configure(anchor="e")
        return None

    def lukao(self):
        self.w.pack_forget()
        return None

    def dekhao_abar(self):
        self.w.pack(**self.packed)
        return None


class _Container(NativeObject):
    def _parent(self):
        raise NotImplementedError

    def _pack(self, widget):
        raise NotImplementedError

    def lekha(self, text=""):
        tk = _tk()
        w = tk.Label(self._parent(), text=self.interp.to_text(text), bg=self._bg(), fg=self._fg(),
                     font=("Helvetica", 15), justify="left")
        return self._add(Widget(self.interp, "lekha", w))

    def botam(self, text, kaj=None):
        tk = _tk()
        interp = self.interp
        command = (lambda: _call(interp, kaj, [])) if kaj is not None else None
        w = tk.Button(self._parent(), text=interp.to_text(text), command=command,
                      font=("Helvetica", 15), highlightbackground=self._bg())
        return self._add(Widget(interp, "botam", w))

    def ghor(self, text=""):
        tk = _tk()
        var = tk.StringVar(value=self.interp.to_text(text))
        w = tk.Entry(self._parent(), textvariable=var, font=("Helvetica", 15))
        return self._add(Widget(self.interp, "ghor", w, var))

    def sari(self):
        tk = _tk()
        frame = tk.Frame(self._parent(), bg=self._bg())
        row = Row(self.interp, frame, self)
        self._pack_widget(frame, side=None)
        return row

    def _add(self, widget):
        widget.packed = self._pack_widget(widget.w, side="left" if isinstance(self, Row) else None)
        return widget

    def _pack_widget(self, w, side=None):
        opts = {"padx": 8, "pady": 4}
        if side:
            opts["side"] = side
        else:
            opts["anchor"] = "w"
        w.pack(**opts)
        return opts


class Row(_Container):
    be_type = "sari"
    be_methods = ("lekha", "botam", "ghor", "sari", "pechon")

    def __init__(self, interp, frame, owner):
        self.interp = interp
        self.frame = frame
        self.owner = owner

    def _parent(self):
        return self.frame

    def _bg(self):
        return self.frame.cget("bg")

    def _fg(self):
        return self.owner._fg()

    def pechon(self, color):
        self.frame.configure(bg=_color(color, "pechon"))
        return None


class Window(_Container):
    be_type = "janala"
    be_methods = ("lekha", "botam", "ghor", "sari", "pechon", "chabi_chap", "pore", "bondho",
                  "shironam")

    def __init__(self, interp, title="BE", width=400, height=300):
        tk = _tk()
        self.interp = interp
        if _App.root is None:
            _App.root = tk.Tk()
            self.win = _App.root
        else:
            self.win = tk.Toplevel(_App.root)
        self.win.title(interp.to_text(title))
        if is_number(width) and is_number(height):
            self.win.geometry("%dx%d" % (int(width), int(height)))
        self.bg = "#f5f5f5"
        self.fg = "#111111"
        self.win.configure(bg=self.bg)
        _App.windows.append(self)

    def _parent(self):
        return self.win

    def _bg(self):
        return self.bg

    def _fg(self):
        return self.fg

    def pechon(self, color):
        self.bg = _color(color, "pechon")
        self.win.configure(bg=self.bg)
        # pick a readable text color for new labels
        light = self.bg.startswith("#") and len(self.bg) == 7 and \
            sum(int(self.bg[i:i + 2], 16) for i in (1, 3, 5)) > 384
        self.fg = "#111111" if light or not self.bg.startswith("#") else "#f5f5f5"
        return None

    def shironam(self, title):
        self.win.title(self.interp.to_text(title))
        return None

    def chabi_chap(self, kaj):
        interp = self.interp

        def on_key(event):
            name = KEY_NAMES.get(event.keysym, event.keysym.lower() if len(event.keysym) > 1 else event.char)
            _call(interp, kaj, [name])
        self.win.bind("<Key>", on_key)
        return None

    def pore(self, seconds, kaj):
        if not is_number(seconds):
            raise BeTypeError("pore needs seconds as a number, like pore(2, kaj () { ... }).",
                              code="E10")
        interp = self.interp
        self.win.after(int(seconds * 1000), lambda: _call(interp, kaj, []))
        return None

    def bondho(self):
        self.win.destroy()
        return None


def make_window(interp):
    def janala(title="BE", width=400, height=300):
        return Window(interp, title, width, height)
    return janala


def run_windows():
    """Called after the program ends: keep the windows open until they are closed."""
    if _App.root is not None:
        try:
            _App.root.mainloop()
        except KeyboardInterrupt:
            pass
        _App.root = None
        _App.windows = []
