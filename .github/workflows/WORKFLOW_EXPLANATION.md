Workflow Explanation - EPilots CI

Overview

This document explains how the `ci.yml` GitHub Actions workflow works, and the rationale behind each step.

1) Checkout
- Uses `actions/checkout` to pull the repository source into the runner workspace.

2) Setup Python
- Uses `actions/setup-python` to install the specified Python version (3.9). This ensures a reproducible interpreter for installing packages and running Django commands.

3) Install dependencies
- Runs `pip install -r requirements.txt` to install pinned package versions. Pinning versions reduces nondeterministic failures.

4) Django checks
- Runs `python epilots/manage.py check` to surface configuration issues early.

5) Migrations
- Applies migrations with `--noinput`. On the runner, the default DB (usually SQLite) will be used unless `DATABASE_URL` or other settings are provided via secrets.

6) Tests
- Runs `python epilots/manage.py test` so CI fails if tests fail.

Security & Secrets
- Any production credentials (DB, cloud providers) must be supplied via GitHub repository secrets. Do not commit credentials in code.

Notes
- The runner is ephemeral; any files created during the job are discarded after the job finishes.
- For speed, consider caching pip packages via `actions/cache` (not included here for brevity).
