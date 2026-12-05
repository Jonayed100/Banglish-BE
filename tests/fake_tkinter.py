"""A tiny stand-in for tkinter so window code can be tested without a screen."""

log = []
created = []   # keeps widgets alive, like real Tk does


class _W:
    def __init__(self, parent=None, **opts):
        self.parent = parent
        self.opts = dict(opts)
        self.pack_opts = None
        self.bindings = {}
        self.timers = []
        log.append((type(self).__name__, opts.get("text")))
        created.append(self)

    def configure(self, **opts):
        self.opts.update(opts)

    config = configure

    def cget(self, key):
        return self.opts.get(key, "")

    def pack(self, **opts):
        self.pack_opts = opts

    def pack_configure(self, **opts):
        (self.pack_opts or {}).update(opts)

    def pack_forget(self):
        self.pack_opts = None

    def title(self, text):
        self.opts["title"] = text

    def geometry(self, text):
        self.opts["geometry"] = text

    def bind(self, event, fn):
        self.bindings[event] = fn

    def after(self, ms, fn):
        self.timers.append((ms, fn))

    def mainloop(self):
        pass

    def destroy(self):
        self.opts["destroyed"] = True


class Tk(_W):
    pass


class Toplevel(_W):
    pass


class Label(_W):
    pass


class Button(_W):
    def invoke(self):
        return self.opts["command"]()


class Entry(_W):
    pass


class Frame(_W):
    pass


class StringVar:
    def __init__(self, value=""):
        self.value = value

    def get(self):
        return self.value

    def set(self, value):
        self.value = value
