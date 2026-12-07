# STUDENT LIFE360 – Your Personal Student Life Manager

A responsive Flask + SQLite student-life organizer. It includes registration/login, a personal dashboard, study subjects, tasks, calendar events, wellness logs, habits, expenses and analytics.

## 1. Requirements
- Windows 11
- Python 3.10 or newer
- VS Code (recommended)
- Internet connection for Chart.js and FullCalendar CDN libraries

## 2. Install on Windows 11
1. Extract `student_life360.zip`.
2. Open the extracted `student_life360` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Create a virtual environment:
   ```powershell
   py -m venv .venv
   ```
5. Activate it:
   ```powershell
   .venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks activation, run this once in the terminal:
   `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
   Then activate again.
6. Install packages:
   ```powershell
   py -m pip install -r requirements.txt
   ```
7. Start the website:
   ```powershell
   py app.py
   ```
8. Open `http://127.0.0.1:5000` in Chrome or Edge.
9. Select **Create account**. Your data is saved in `instance/student_life360.db`.

## 3. First use
- Register with your name, email and a password of at least 8 characters.
- Add subjects under Study Planner.
- Add tasks and due dates under Tasks.
- Add health readings under Health.
- Record expenses under Finance.
- Add events under Calendar.
- Tick habits each day under Habit Tracker.

## 4. Project structure
```text
student_life360/
├── app.py
├── requirements.txt
├── README.md
├── PROJECT_REPORT.md
├── PRESENTATION_OUTLINE.md
├── instance/                 # SQLite database is created here on first run
├── static/
│   ├── css/style.css
│   └── js/app.js
└── templates/
    ├── base.html
    ├── auth.html
    ├── dashboard.html
    └── section.html
```

## 5. Security notes
Passwords are stored as Werkzeug password hashes, never as plain text. Every data query is scoped to the signed-in user's ID. For a public deployment, set a long random `SECRET_KEY`, disable Flask debug mode, use HTTPS, add CSRF protection (for example Flask-WTF), rate-limit login attempts, and back up the SQLite database. This educational starter runs locally and is not yet hardened for public multi-user hosting.

## 6. Troubleshooting
- **`py` is not recognized:** install Python from python.org and enable “Add Python to PATH”, then reopen VS Code.
- **No module named flask:** activate `.venv` and run `py -m pip install -r requirements.txt`.
- **PowerShell script disabled:** use the temporary execution-policy command above, only for the current terminal process.
- **Port 5000 is busy:** change `app.run(debug=True)` to `app.run(debug=True, port=5001)` and visit `http://127.0.0.1:5001`.
- **Calendar/charts not loading:** check your internet connection; their libraries load from public CDNs.
- **Data missing:** use the same extracted project folder. The database is stored in `instance/student_life360.db`; deleting it deletes your local records.
- **Login forgotten:** this starter has no password-reset email flow. For a local demo, create a new account with another email.

## 7. Beginner explanation
- `app.py` is the backend. Flask receives browser requests, checks login status, validates form data and reads/writes SQLite through SQLAlchemy.
- A **model** is a Python class describing a database table. `Task`, `Subject`, `Habit`, `Expense`, `Event` and `HealthLog` are models.
- A **route** is a URL such as `/dashboard` or `/finance`.
- `templates/` contains HTML pages. Jinja placeholders insert values from Python.
- `static/css/style.css` controls colors, layout and responsive behavior.
- `static/js/app.js` handles browser interactions such as adding, editing, deleting and chart rendering.
- SQLite stores the data in one local database file.

## 8. Testing checklist
Run the app, then verify:
1. Register and log out; log back in.
2. Add a task, refresh, mark complete, edit its title and delete it.
3. Add a subject and update completed study hours.
4. Add a habit and check/uncheck it for today.
5. Save a wellness log and confirm it remains after refresh.
6. Add and delete an expense.
7. Create an event in Calendar and confirm it appears.
8. Sign in as a second account and verify the first account's records are not visible.

The project is supplied as runnable source code. These checks should be performed in your local Windows environment before presenting it as tested on your machine.
