# playground/

The online BE Playground: **https://banglish-be.onrender.com**

It is a static website. BE runs inside the visitor's browser, so there is no
server: the page opens instantly at any time.

| File | What it is |
|------|------------|
| `index.html` | the BE Studio page, set up as the playground (made by the build) |
| `be-browser.js` | answers the page's `/api/...` calls inside the browser |
| `be-worker.js` | runs the real BE engine with [Pyodide](https://pyodide.org) in a Web Worker, so a loop that never ends can be stopped without freezing the page |
| `be-lang.json` | the BE engine: every `be_lang/*.py` file (made by the build) |
| `be-data.json` | the word list and the examples (made by the build) |
| `learn.html` | old address, opens the playground |

Rebuild after changing `be_lang/` or `examples/`:

```
python tools/build_playground.py           # write the files
python tools/build_playground.py --check   # only check they are up to date
```

Try it on your computer (any static server works):

```
python -m http.server 8000 --directory playground
```

then open http://localhost:8000.
