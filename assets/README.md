# Assets

Visual assets for the project.

## Files

| File | Purpose |
|---|---|
| `logo.svg` | Project logo (dark, gradient). Used in README and repo social preview. |
| `demo.gif` | Terminal demo GIF shown in README. Not committed yet — generate it (see below). |
| `demo.tape` | [VHS](https://github.com/charmbracelet/vhs) script (illustrative recording). |
| `terminalizer-config.yml` | [Terminalizer](https://github.com/terminalizer/terminalizer) config (real recording). |

## How to generate the demo GIF

### Option 1 — VHS (recommended, scripted)

Install VHS on Windows:

```powershell
# via WinGet (if available)
winget install charmbracelet.vhs

# or download the binary from:
#   https://github.com/charmbracelet/vhs/releases/latest
```

Then, from the `assets` directory:

```powershell
vhs demo.tape
```

`demo.tape` types a realistic output — it works on any machine without a real project.

### Option 2 — Terminalizer (real recording, Windows-friendly via npm)

```powershell
npm install -g terminalizer
cd assets
terminalizer record demo --config terminalizer-config.yml
#   -> run the commands you want to show, e.g.:
#      cd ~/my-project
#      python _autopilot/start.py --auto
#   -> then type:  exit
terminalizer render demo --config terminalizer-config.yml
```

The recording is real — the engine actually runs. Tune `terminalizer-config.yml`
(colors, font, title) to your taste.

### Alternatives

- [ScreenToGif](https://github.com/NickeManarin/ScreenToGif) — Windows GUI recorder.
- [asciinema](https://asciinema.org) — terminal session recorder (web player, no GIF).

## After you have `demo.gif`

Put it into README by replacing the "Demo" section:

```md
## Demo

![Demo](assets/demo.gif)
```

Keep the GIF small (< 2 MB) so the README stays fast.
