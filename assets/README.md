# Assets

Visual assets for the project.

## Files

| File | Purpose |
|---|---|
| `logo.svg` | Project logo (dark, gradient). Used in README and repo social preview. |
| `demo.gif` | Terminal demo GIF shown in README (`![Demo](assets/demo.gif)`). Not committed yet — generate it with the steps below. |
| `demo.tape` | [VHS](https://github.com/charmbracelet/vhs) script used to record `demo.gif`. |

## How to generate the demo GIF

Install [VHS](https://github.com/charmbracelet/vhs):

```sh
go install github.com/charmbracelet/vhs@latest
# or via Homebrew:
brew install vhs
```

Then, from the `assets` directory:

```sh
cd assets
vhs demo.tape
```

The script records a realistic run of `python _autopilot/start.py --auto`.
Adjust `demo.tape` (font, size, typing speed) to match your preferences.

### Alternatives

- [terminalizer](https://github.com/terminalizer/terminalizer) — record and render terminal GIFs.
- [ScreenToGif](https://github.com/NickeManarin/ScreenToGif) (Windows GUI).
- [asciinema](https://asciinema.org) — terminal session recorder (web player, no GIF).

Keep the GIF small (< 2 MB) so the README stays fast.
