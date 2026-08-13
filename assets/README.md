# Assets

Visual assets for the project.

## Files

| File | Purpose |
|---|---|
| `logo.svg` | Project logo (dark, gradient). Used in README and repo social preview. |
| `demo.gif` | Terminal demo GIF shown in the README (`![Demo](assets/demo.gif)`). |
| `gen_demo.ps1` | Portable generator (PowerShell + System.Drawing + ffmpeg) — regenerates `demo.gif`. |
| `demo.tape` | [VHS](https://github.com/charmbracelet/vhs) script (illustrative recording). |
| `terminalizer-config.yml` | [Terminalizer](https://github.com/terminalizer/terminalizer) config (real recording). |

## Regenerating the demo GIF

### Option 1 — `gen_demo.ps1` (portable, recommended)

Requires ffmpeg in PATH (https://ffmpeg.org):

```powershell
cd assets
powershell -ExecutionPolicy Bypass -File gen_demo.ps1
```

### Option 2 — VHS (scripted)

Install VHS on Windows:

```powershell
winget install charmbracelet.vhs
# or download the binary from https://github.com/charmbracelet/vhs/releases/latest
```

Then, from the `assets` directory:

```powershell
vhs demo.tape
```

`demo.tape` types a realistic output — it works on any machine without a real project.

### Option 3 — Terminalizer (real recording)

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

Keep the GIF small (< 2 MB) so the README stays fast.
