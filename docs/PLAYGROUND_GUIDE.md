# BE Playground — Project Aethrix

The BE Playground is a browser-based editor and runner for Banglish (BE) programs.

## Run it locally on Windows

1. Extract the Project Aethrix source ZIP.
2. Open the extracted `be-lang` folder in File Explorer.
3. Open `playground`.
4. Double-click `index.html` to open the playground in your browser.

No Python installation or server is required for the basic browser playground. The JavaScript interpreter (`be.js`) and generated example/keyword files are loaded locally from the same folder.

If your browser blocks local-file features, start a simple local web server from the `be-lang` folder:

```powershell
py -m http.server 8000
```

Then open:

```text
http://localhost:8000/playground/
```

Press `Ctrl + C` in PowerShell to stop the local server.

## Use the editor

- Write Banglish code in the editor.
- Select an example from the examples list to load a working program.
- Click **Run** or press **Ctrl + Enter** to execute.
- Read printed values and runtime errors in the Output panel.
- For programs that call `jiggesh()`, enter one answer per line in the Answers box.
- BE apps and websites can render in the Preview panel.
- **Stop** stops active app/website timers and event handling.
- **Reset example** reloads the selected example.
- **Clear output** clears the Output panel.
- **Copy code** copies the current source.
- **Download .be** saves the editor contents as a `.be` file.

The editor automatically saves a draft in the browser's local storage when available.

## Publish the playground

The repository includes `.github/workflows/pages.yml`. To publish:

1. Push the repository to GitHub with the updated `playground/` directory.
2. In the repository, open **Settings → Pages**.
3. Set the deployment source to **GitHub Actions**.
4. Push to the configured `main` branch, or manually run the **Deploy Playground** workflow from the Actions tab.
5. Open the Pages URL shown by the deployment.

The workflow publishes the `playground/` folder as a static website. No backend server is required for browser execution.

## Runtime note

The playground runs the browser implementation in `playground/be.js`. It is intended for learning and experimentation. Do not paste or run code from people you do not trust, and do not treat the public-preview runtime as a security boundary for sensitive data.
