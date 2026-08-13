# Contributing

Thanks for your interest in **Cline AutoPilot**! Contributions of all kinds are welcome:
bug reports, feature ideas, documentation, and code.

## Ways to contribute

- **Report a bug** — open an issue with a minimal reproduction and the output of the failing command.
- **Suggest a feature** — open an issue and describe the workflow you want to enable.
- **Fix or improve code** — fork, branch, commit, open a pull request.
- **Translate / document** — English and Russian docs are both maintained.

## Development setup

```bash
git clone <your-fork-url> cline-autopilot
cd cline-autopilot
python --version   # need 3.10+
```

No dependencies to install — the project uses only the Python standard library.

## Validation before submitting

Run the rules validator and the test suite:

```bash
python tools/validate_rules.py
python -m unittest discover -s tests -v
```

## Commit conventions

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add support for pyproject.toml detection
fix: handle GitHub rate limit during discovery
docs: clarify installer usage
test: cover scanner with package.json fixture
```

## Pull request checklist

- [ ] Code uses only the standard library (no new runtime dependencies).
- [ ] `python tools/validate_rules.py` passes.
- [ ] Tests added/updated and passing.
- [ ] `CHANGELOG.md` updated.
- [ ] `VERSION` bumped if the change is user-visible.

## Code of conduct

Be respectful. Disagreement is fine, personal attacks are not.
