# ChoreTurn

A small software-engineering semester project for ISE4133.

ChoreTurn helps students sharing an apartment answer one question:
**"Whose turn is it to do this chore?"**

## Current scope

Included:
- Create a household
- Add 2+ roommates
- Add 2+ chores
- Generate weekly assignments
- Rotate assignments automatically
- View the current week's assignments
- Mark an assignment as completed
- Basic in-app reminder for an incomplete chore
- HTTP/JSON API
- Automated tests
- SQLite persistence

Explicitly outside the first version:
- Expense splitting
- Chat
- Calendar integration
- External push/email notification service
- Judging whether a chore was actually cleaned well

## Technology

- Python 3.10+
- Flask
- SQLite
- HTML/CSS/vanilla JavaScript
- pytest

## Run on Windows

Open PowerShell in this folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:5000

If PowerShell blocks activation:

```powershell
.\.venv\Scripts\python.exe run.py
```

## Run tests

```powershell
pytest -q
```

The starter contains eight initial test cases; additional validation and security tests are included in this version. Run the command and report the actual result. Do not assume a pass count before execution.

## Reset the demo database

Delete `choreturn.db` and restart the application.

## API examples

Create:

```http
POST /api/households
Content-Type: application/json
```

```json
{
  "name": "My Apartment",
  "members": ["Asad", "Aziz", "John"],
  "chores": ["Kitchen", "Bathroom", "Trash"]
}
```

Get household:

```http
GET /api/households/1
```

Get assignments:

```http
GET /api/households/1/assignments
```

Rotate:

```http
POST /api/households/1/rotate
```

Complete:

```http
POST /api/assignments/1/complete
```

## Security limitation

This prototype has no authentication or household-level authorization. Use fictional demo data and run it on localhost only. Do not expose it to a public network or enter real personal information. See `docs/security-check.md`.

## Midterm evidence to capture

1. Setup screen
2. Created household and assignments
3. Week 1 assignment list
4. Week 2 after pressing Rotate Week
5. Mark-as-done result
6. Invalid-input API/test result
7. `pytest -q` output
8. Repository with final commit
9. Security check showing no real secrets committed

Do not claim evidence that was not actually observed.
