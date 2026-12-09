"""Build the online BE Playground (the playground/ folder).

The online playground is a static website: the BE engine runs inside the
visitor's browser (Pyodide), so there is no server to keep awake. This
script makes the files that come from the rest of the project:

    playground/index.html    the BE Studio page, set up as the playground
    playground/be-data.json  the word list and the examples
    playground/be-lang.json  the BE engine (every be_lang/*.py file)

be-browser.js and be-worker.js are written by hand and are not touched.

Run it after changing anything in be_lang/ or examples/:

    python tools/build_playground.py           # write the files
    python tools/build_playground.py --check   # only check they are up to date
"""

import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from be_lang import __version__  # noqa: E402
from be_lang.runner import words_data  # noqa: E402
from be_lang.studio import HTML_FILE, Studio  # noqa: E402

OUT = os.path.join(ROOT, "playground")
ENGINE = os.path.join(ROOT, "be_lang")


def to_json(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"


def short_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:10]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def engine_files():
    files = {}
    for name in sorted(os.listdir(ENGINE)):
        if name.endswith(".py"):
            files["be_lang/" + name] = read(os.path.join(ENGINE, name))
    return files


def build():
    """Return {file name: text} for every generated file."""
    engine = to_json({"version": __version__, "files": engine_files()})
    data = to_json({"version": __version__, "words": words_data(),
                    "examples": Studio(ROOT, "playground").examples()})

    # Each address carries a fingerprint of its file, so browsers always
    # pick up a new version right after a deploy.
    worker = "be-worker.js?v=%s&bundle=%s" % (
        short_hash(read(os.path.join(OUT, "be-worker.js"))),
        "be-lang.json%3Fv%3D" + short_hash(engine))
    config = {"mode": "playground", "token": "", "version": __version__, "project": "playground",
              "data": "be-data.json?v=" + short_hash(data), "worker": worker}
    shim = "be-browser.js?v=" + short_hash(read(os.path.join(OUT, "be-browser.js")))

    page = read(HTML_FILE)
    marker = "<script>/*BE_CONFIG*/</script>"
    if marker not in page:
        raise SystemExit("studio.html changed: the %s line is missing." % marker)
    page = page.replace(marker, (
        "<!-- Made by tools/build_playground.py from be_lang/studio_static/studio.html."
        " Don't edit this file. -->\n"
        "<meta name=\"description\" content=\"Write and run BE, the Banglish programming"
        " language, right in your browser.\">\n"
        "<script>window.BE = %s;</script>\n"
        "<script src=\"%s\"></script>") % (json.dumps(config), shim), 1)
    page = page.replace("<title>BE Studio</title>", "<title>BE Playground</title>", 1)
    return {"index.html": page, "be-data.json": data, "be-lang.json": engine}


def main(argv):
    files = build()
    if "--check" in argv:
        stale = []
        for name, text in files.items():
            path = os.path.join(OUT, name)
            if not os.path.exists(path) or read(path) != text:
                stale.append(name)
        if stale:
            print("The playground is out of date: %s" % ", ".join(stale))
            print("Run: python tools/build_playground.py")
            return 1
        print("The playground is up to date.")
        return 0
    for name, text in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote playground/%s (%d KB)" % (name, (len(text.encode("utf-8")) + 1023) // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
