# Security

Thank you for taking the time to improve the security of **Cline AutoPilot**.

## Reporting a vulnerability

Please **do not** open a public issue for security problems.

Instead, report privately by opening a [security advisory](https://github.com/Shilopy/cline-autopilot/security/advisories/new)
or by contacting the maintainers directly (see repository metadata).

We will acknowledge reports within 48 hours and coordinate a fix and disclosure.

## Built-in protections

Cline AutoPilot is designed with safety in mind:

- **No dangerous patterns in generated rules** — discovery filters out rules containing
  `eval(`, `exec(`, `os.system(`, `rm -rf`, `DROP TABLE`, `TRUNCATE`, `shutil.rmtree`, `subprocess.call`.
- **Local-only Git** — during project initialization the remote `origin` is removed,
  so the agent cannot `git push` to a remote repository without explicit user permission.
- **Secrets stay out of the repo** — `.gitignore` excludes `.env`, key files and caches;
  `.env.example` documents the only supported environment variables.
- **No runtime dependencies** — the engine uses only the Python standard library,
  which minimizes the supply-chain attack surface.

## What to do if you find a secret

If you find an accidentally committed secret (API key, token, password):

1. **Revoke it immediately** at the provider side.
2. Report it so we can purge it from history.
3. Never post the secret value in an issue.

## Scope

This policy covers the repository contents. Third-party rules discovered from GitHub
are downloaded as text and filtered for dangerous patterns — always review new rules
before onboarding them into a project.
