# Library Management System

A desktop application for managing library books, members, and book
issue/return transactions, built with Python, SQLite, and Tkinter.

## Requirements

- Python 3.10 or higher
- No external packages are required. `sqlite3` and `tkinter` are part of
  the Python standard library.

## Running the application

```bash
python main.py
```

On first run, the application creates `library.db` in the same folder and
seeds a default administrator account:

- **Username:** admin
- **Password:** admin123

## Building a Windows EXE (Option 1 — Locally)

Install PyInstaller, then use the included spec file:

```bash
pip install pyinstaller
pyinstaller LibraryManagementSystem.spec
```

The ready-to-run `LibraryManagementSystem.exe` will appear in the `dist/`
folder. The `library.db` database file is created next to the `.exe` on
first launch, so your data is never lost between runs.

## Building a Windows EXE (Option 2 — GitHub Actions)

Push this project to a GitHub repository. The workflow at
`.github/workflows/build.yml` will automatically build the `.exe` and
upload it as a downloadable artifact.

1. Go to your repository on GitHub.
2. Click **Actions** → **Build Windows EXE**.
3. Click **Run workflow**.
4. After it finishes, download `LibraryManagementSystem-exe` from the
   Artifacts section.

## Project structure

```
lms_app/
├── main.py                          Entry point; login screen and app shell
├── requirements.txt                 Dependency notes (standard library only)
├── LibraryManagementSystem.spec     PyInstaller build spec
├── database/
│   └── db_manager.py                SQLite connection and schema creation
├── logic/
│   ├── auth.py                      Login verification, password hashing
│   ├── book_manager.py              Book CRUD and search
│   ├── member_manager.py            Member CRUD and eligibility checks
│   ├── transaction_manager.py       Issue / return / fine calculation
│   └── report_manager.py            Report generation
├── gui/
│   ├── dashboard.py                 Dashboard with statistics and navigation
│   ├── book_screen.py               Book management screen
│   ├── member_screen.py             Member management screen
│   ├── issue_return_screen.py       Issue / return screen
│   └── reports_screen.py            Reports screen (tabbed view)
└── .github/
    └── workflows/
        └── build.yml                Auto-build EXE on push to main/master
```

## Business rules

- A member may not have more than **3** books issued at the same time.
- The loan period is **14 days** from the issue date.
- The fine for a late return is **₹5 per day** late.
- Passwords are stored as SHA-256 hashes, never in plain text.
