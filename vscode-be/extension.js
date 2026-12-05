// BE for VS Code: live errors, hover help, completion and Run/Step buttons.
// Uses the real BE parser, so the red lines match what `be run` says.
"use strict";
const vscode = require("vscode");
const cp = require("child_process");
const fs = require("fs");
const path = require("path");

const WORDS = JSON.parse(fs.readFileSync(path.join(__dirname, "words.json"), "utf8"));
let diagnostics;
const timers = new Map();

function config() { return vscode.workspace.getConfiguration("be"); }

// Find the folder that holds be_lang (the BE engine).
function enginePath(doc) {
  const set = config().get("enginePath");
  if (set && fs.existsSync(path.join(set, "be_lang"))) return set;
  const candidates = [];
  for (const f of vscode.workspace.workspaceFolders || []) candidates.push(f.uri.fsPath);
  if (doc) { let d = path.dirname(doc.uri.fsPath); for (let i = 0; i < 8; i++) { candidates.push(d); d = path.dirname(d); } }
  candidates.push(path.dirname(__dirname));
  for (const c of candidates) if (fs.existsSync(path.join(c, "be_lang", "__init__.py"))) return c;
  return null;   // fall back to a `pip install`ed be_lang
}

function runPython(args, input, doc) {
  return new Promise((resolve) => {
    const root = enginePath(doc);
    const env = Object.assign({}, process.env);
    if (root) env.PYTHONPATH = root + (env.PYTHONPATH ? path.delimiter + env.PYTHONPATH : "");
    const p = cp.spawn(config().get("pythonPath") || "python3", ["-m", "be_lang"].concat(args), {env});
    let out = "";
    p.stdout.on("data", (d) => (out += d));
    p.on("error", () => resolve(null));
    p.on("close", () => { try { resolve(JSON.parse(out)); } catch (e) { resolve(null); } });
    p.stdin.end(input);
  });
}

async function check(doc) {
  if (doc.languageId !== "be" || !config().get("liveErrors")) return;
  const result = await runPython(["_diagnose"], doc.getText(), doc);
  if (!result) return;
  const err = result.error;
  if (!err || !err.line) { diagnostics.set(doc.uri, []); return; }
  const line = Math.max(0, Math.min(err.line - 1, doc.lineCount - 1));
  const col = Math.max(0, (err.col || 1) - 1);
  const range = new vscode.Range(line, col, line, col + Math.max(1, err.length || 1));
  let message = err.message;
  if (err.hint) message += "\nDid you mean: " + err.hint;
  if (err.fix) message += "\nTry: " + err.fix;
  const d = new vscode.Diagnostic(range, message, vscode.DiagnosticSeverity.Error);
  d.source = "BE";
  if (err.code) d.code = err.code;
  diagnostics.set(doc.uri, [d]);
}

function schedule(doc) {
  clearTimeout(timers.get(doc.uri.toString()));
  timers.set(doc.uri.toString(), setTimeout(() => check(doc), 400));
}

function describe(word) {
  if (WORDS.keywords[word]) {
    const k = WORDS.keywords[word];
    return "**" + word + "** (BE keyword): " + k.meaning + "\n\n```be\n" + k.example + "\n```";
  }
  if (WORDS.builtins[word]) {
    const b = WORDS.builtins[word];
    return "**" + word + "** (like `" + b.english + "`): " + b.meaning + "\n\n```be\n" + b.example + "\n```";
  }
  if (WORDS.methods[word]) {
    const m = WORDS.methods[word];
    return "**" + word + "** (method of a " + m.owner + "): " + m.meaning + "\n\n```be\n" + m.example + "\n```";
  }
  return null;
}

function terminalRun(cmd) {
  const editor = vscode.window.activeTextEditor;
  if (!editor) return;
  editor.document.save().then(() => {
    const root = enginePath(editor.document);
    let term = vscode.window.terminals.find((t) => t.name === "BE");
    if (!term) term = vscode.window.createTerminal({name: "BE", cwd: path.dirname(editor.document.uri.fsPath)});
    term.show(true);
    const py = config().get("pythonPath") || "python3";
    const prefix = root ? 'PYTHONPATH="' + root + '" ' : "";
    term.sendText(prefix + py + ' -m be_lang ' + cmd + ' "' + editor.document.uri.fsPath + '"');
  });
}

function activate(context) {
  diagnostics = vscode.languages.createDiagnosticCollection("be");
  context.subscriptions.push(diagnostics);
  context.subscriptions.push(vscode.workspace.onDidOpenTextDocument(check));
  context.subscriptions.push(vscode.workspace.onDidChangeTextDocument((e) => schedule(e.document)));
  context.subscriptions.push(vscode.workspace.onDidCloseTextDocument((d) => diagnostics.delete(d.uri)));
  vscode.workspace.textDocuments.forEach(check);

  context.subscriptions.push(vscode.languages.registerHoverProvider("be", {
    provideHover(doc, pos) {
      const range = doc.getWordRangeAtPosition(pos, /[A-Za-z_][A-Za-z0-9_]*/);
      if (!range) return null;
      const text = describe(doc.getText(range));
      return text ? new vscode.Hover(new vscode.MarkdownString(text), range) : null;
    }
  }));

  context.subscriptions.push(vscode.languages.registerCompletionItemProvider("be", {
    provideCompletionItems(doc, pos) {
      const items = [];
      const before = doc.lineAt(pos.line).text.slice(0, pos.character);
      const afterDot = /\.\s*[A-Za-z_]*$/.test(before);
      const add = (word, kind, detail) => {
        const item = new vscode.CompletionItem(word, kind);
        item.detail = detail;
        item.documentation = new vscode.MarkdownString(describe(word) || "");
        items.push(item);
      };
      if (afterDot) {
        for (const w of Object.keys(WORDS.methods)) add(w, vscode.CompletionItemKind.Method, WORDS.methods[w].meaning);
        for (const w of Object.keys(WORDS.builtins)) add(w, vscode.CompletionItemKind.Method, WORDS.builtins[w].meaning);
      } else {
        for (const w of Object.keys(WORDS.keywords)) add(w, vscode.CompletionItemKind.Keyword, WORDS.keywords[w].meaning);
        for (const w of Object.keys(WORDS.builtins)) add(w, vscode.CompletionItemKind.Function, WORDS.builtins[w].meaning);
      }
      return items;
    }
  }, "."));

  context.subscriptions.push(vscode.commands.registerCommand("be.run", () => terminalRun("run")));
  context.subscriptions.push(vscode.commands.registerCommand("be.step", () => terminalRun("step")));
  context.subscriptions.push(vscode.commands.registerCommand("be.learn", () => {
    const term = vscode.window.createTerminal({name: "BE lessons"});
    term.show(); term.sendText((config().get("pythonPath") || "python3") + " -m be_lang learn");
  }));
  context.subscriptions.push(vscode.commands.registerCommand("be.studio", () => {
    const root = enginePath(vscode.window.activeTextEditor && vscode.window.activeTextEditor.document);
    const term = vscode.window.createTerminal({name: "BE Studio", cwd: root || undefined});
    term.show(); term.sendText((config().get("pythonPath") || "python3") + " -m be_lang studio");
  }));
}

function deactivate() {}

module.exports = {activate, deactivate};
