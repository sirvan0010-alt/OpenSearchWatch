# Local setup (Windows)

1. Install Python 3.11 or newer from https://www.python.org/downloads/ and enable the Python launcher.
2. Open PowerShell in the cloned repository.
3. Create and activate a virtual environment:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

4. Run the tests:

```powershell
python -m unittest discover -s tests -v
```

5. Refresh the local index:

```powershell
python -m opensearchwatch.collector --output data/notices-index.json
```

The `data` folder is excluded from Git. Do not remove that exclusion or commit the local index to a public repository.

## Optional daily refresh with Task Scheduler

Create a basic task in Windows Task Scheduler:
- Trigger: Daily, at a time convenient to you.
- Action: Start a program.
- Program: the full path to `.venv\Scripts\python.exe`.
- Arguments: `-m opensearchwatch.collector --output data/notices-index.json`
- Start in: the repository folder.

A failed or incomplete upstream refresh exits with an error and preserves the previous successful cache. Always inspect the refresh time and verify a notice on INTERPOL's own website before relying on it.
