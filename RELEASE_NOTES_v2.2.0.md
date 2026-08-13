# Release notes — v2.2.0

## What's new

**Cline AutoPilot 2.2.0** is the first public release — everything you need to
install the rules engine in any project, in one command.

### ✨ Highlights

- **One-command installers** — `install.bat` (Windows) and `install.sh` (macOS/Linux)
  copy the template into your project and run the full cycle automatically.
- **Zero dependencies** — pure Python standard library, Python 3.10+ and Git only.
- **Tested** — 13 unit tests cover stack detection, rules validation and the index generator.

### 🚀 Features

- Auto-detect your stack (language, framework, database, testing tools)
- Generate a complete `.clinerules/` set for your project
- Discover best practices from GitHub (with a safety filter that blocks
  `eval`, `exec`, `rm -rf`, `DROP TABLE`, `os.system` and other dangerous patterns)
- Validate and auto-heal rules integrity
- Build `RULES_INDEX.md` and `NAPOMINALKA.md` automatically
- Remind you to refresh rules every 5 days

### 📦 What's inside

- `README.md` (EN) and `README.ru.md` (RU) with Mermaid diagram of the 8-step cycle
- `SECURITY.md`, `CONTRIBUTING.md`
- `assets/` — logo, VHS and Terminalizer scripts for the demo GIF

## Quick start

```bash
# copy the template into your project root:
# Windows:  install.bat
# macOS/Linux:  ./install.sh

# or manually:
xcopy /e /i template\* .        # Windows
cp -R template/. .              # macOS / Linux

# run
python _autopilot/start.py --auto
```

## Requirements

- Python 3.10+
- Git

---

Full changelog: [CHANGELOG.md](CHANGELOG.md)
