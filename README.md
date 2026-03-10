EPilots
======

Quick start — how to download and run this Django application locally

Prerequisites
- Git
- Python 3.9 (recommended)
- (Optional) virtualenv or venv

Clone

```bash
git clone <repo-url>
cd EPilots
```

Create and activate a virtual environment (Windows PowerShell example)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

Project layout note
- The Django `manage.py` script is located at `epilots/manage.py` relative to the repository root.

Run database migrations

```powershell
# from repository root
python epilots/manage.py migrate
```

Create a superuser (optional)

```powershell
python epilots/manage.py createsuperuser
```

Start the development server

```powershell
python epilots/manage.py runserver
```

Open your browser at http://127.0.0.1:8000

Notes & troubleshooting
- If you see missing-package errors, double-check your active virtual environment and re-run `pip install -r requirements.txt`.
- The project uses several data-science packages (pandas, numpy, scikit-learn). On Windows, some packages (numpy, scipy) may require build tools; installing from wheels (pip will generally use wheels) avoids compiling.
- For production deployment, configure a proper database (Postgres/MySQL), static files serving, and secrets via environment variables.

Contact
- If you need help running the project, share the error output and I'll assist further.
