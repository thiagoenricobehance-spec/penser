# PENSER

PENSER is a native desktop note and PDF annotation app prototype inspired by Xournal.

This first structure is intentionally small:

- native Qt/PySide6 desktop window;
- no web app;
- no localhost server;
- black workspace background;
- rounded left menu using `#0C1217`.
- local Lucide SVG icons for the first drawing tools.

## Run

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Start the app:

```powershell
python -m penser
```

Or from this folder:

```powershell
.\run.ps1
```

## Development mode

Use this while editing the app:

```powershell
.\dev.ps1
```

It keeps PENSER open, reloads `styles.qss` inside the running window, and restarts
the desktop app automatically when Python files change.
