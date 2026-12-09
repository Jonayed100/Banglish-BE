// BE Playground - the engine room.
//
// This worker runs the real BE engine (the Python code in be_lang/) inside the
// browser, using Pyodide (Python compiled to WebAssembly). It runs in a Web
// Worker so a program that never ends can't freeze the page: be-browser.js
// simply stops this worker and starts a fresh one.
//
// Messages in:  {id, kind: "run" | "check", payload: {...}}
// Messages out: {type: "ready"} once, then {id, ok, data | message} per job.

"use strict";

const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.29.3/full/";
const BUNDLE_URL = new URL(self.location.href).searchParams.get("bundle") || "be-lang.json";
const HOME = "/home/pyodide/be";

// The server playground allows Python 20000 levels; the browser has a smaller
// stack, so keep a safe ceiling (a BE program can still go a few hundred deep).
const MAX_RECURSION = 6000;

importScripts(PYODIDE_URL + "pyodide.js");

const ready = (async () => {
  const [py, bundle] = await Promise.all([
    loadPyodide({ indexURL: PYODIDE_URL }),
    fetch(BUNDLE_URL).then((res) => {
      if (!res.ok) throw new Error("could not download BE (" + res.status + ")");
      return res.json();
    }),
  ]);
  for (const [path, text] of Object.entries(bundle.files)) {
    const full = HOME + "/" + path;
    py.FS.mkdirTree(full.slice(0, full.lastIndexOf("/")));
    py.FS.writeFile(full, text);
  }
  py.runPython(`
import json, os, sys
os.environ["BE_SANDBOX"] = "1"      # same safe limits as the online playground
os.environ["BE_NO_SERVER"] = "1"    # no websites or windows in the browser
sys.path.insert(0, ${JSON.stringify(HOME)})

_set_limit = sys.setrecursionlimit
sys.setrecursionlimit = lambda n: _set_limit(min(n, ${MAX_RECURSION}))

from be_lang.runner import exec_request, syntax_check

def be_answer(kind, request_json):
    req = json.loads(request_json)
    if kind == "run":
        answer = exec_request(req)
    else:
        answer = {"error": syntax_check(req.get("code", ""))}
    return json.dumps(answer, ensure_ascii=False)
`);
  return { py, answer: py.globals.get("be_answer") };
})();

ready.then(
  () => postMessage({ type: "ready" }),
  (err) => postMessage({ type: "failed", message: String((err && err.message) || err) })
);

self.onmessage = async (event) => {
  const { id, kind, payload } = event.data;
  let engine;
  try {
    engine = await ready;
  } catch (err) {
    postMessage({ id, ok: false, message: "BE could not start in this browser: " + ((err && err.message) || err) });
    return;
  }
  try {
    const text = engine.answer(kind, JSON.stringify(payload));
    postMessage({ id, ok: true, data: JSON.parse(text) });
  } catch (err) {
    // Python itself broke (for example the browser ran out of stack):
    // tell the page, which starts a fresh worker.
    postMessage({ id, ok: false, fatal: true, message: String((err && err.message) || err) });
  }
};
