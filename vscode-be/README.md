# BE for VS Code

Everything you need to write BE (`.be`) code in VS Code:

- **Colors** for BE words, text, numbers and comments
- **Live errors**: a red line under mistakes while you type, with *Did you mean* and *Try* (the real BE parser checks your code)
- **Hover help**: point at any BE word to see what it means and an example
- **Completion**: BE words and built-ins as you type; methods after a `.`
- **Snippets**: type `jodi`, `ghuro`, `protiti`, `kaj`, `shreni`, `chesta` and press Tab
- **Run and Step buttons** at the top right of a `.be` file (or **Cmd+Enter** to run)
- Comment a line with **Cmd+/**, auto-closing brackets and smart indenting

## Install (one time)

In VS Code: open the Command Palette (**Cmd+Shift+P**), run
**Developer: Install Extension from Location...** and choose this `vscode-be`
folder. Then reload the window (**Cmd+Shift+P → Developer: Reload Window**).

If that command is missing in your VS Code, copy the folder instead, then restart VS Code:

```
cp -R vscode-be ~/.vscode/extensions/jonayedhossain.be-language-4.0.0
```

## Settings

- `be.pythonPath` – the Python that runs BE (default `python3`)
- `be.enginePath` – the folder that contains `be_lang` (found automatically inside the banglish-be folder)
- `be.liveErrors` – turn live error checking on or off
