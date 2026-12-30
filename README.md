<div align="center">

# Quiz Master

**Admins build timed quizzes. Students take them and see exactly what they got wrong.**

A server-rendered quiz platform with separate admin and student areas,
automatic grading and a full review of every attempt.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?logo=sqlalchemy&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-zero--setup-003B57?logo=sqlite&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white)
![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)

[**Features**](#features) · [**Architecture**](#architecture) · [**Quick start**](#quick-start) · [**Security**](#security) · [**Tests**](#tests) · [**Design document**](docs/DESIGN.md)

<br />

<img src="docs/screenshots/take-quiz.png" alt="A student taking a quiz with the countdown running" width="100%" />

</div>

> Individual project for Modern Application Development I, IIT Madras BS in Data Science and Applications.
> **Grade: S (90%+).**

## Features

| Role | What they can do |
|---|---|
| **Student** | See today's, upcoming and past quizzes, take them against a countdown, review each answer, retry and track best scores |
| **Admin** | Manage subjects, chapters, quizzes, questions and users, and see attempts and average scores for each quiz |

<table>
<tr>
<td width="50%"><img src="docs/screenshots/results.png" alt="Results page marking each answer" /></td>
<td width="50%"><img src="docs/screenshots/admin-quiz.png" alt="Admin page for editing a quiz" /></td>
</tr>
<tr>
<td><b>Student.</b> Every answer marked, with the correct one shown.</td>
<td><b>Admin.</b> Questions, schedule and chapters on one page.</td>
</tr>
</table>

## Architecture

```mermaid
flowchart LR
    Browser -->|page or form| Flask
    Flask --> Auth[auth.py<br/>login, register]
    Flask --> Admin[admin.py<br/>admins only]
    Flask --> Quizzes[quizzes.py<br/>logged-in users]
    Auth --> Models[SQLAlchemy models]
    Admin --> Models
    Quizzes --> Models
    Models --> DB[(SQLite)]
```

### Data model

```mermaid
erDiagram
    SUBJECT ||--o{ CHAPTER : has
    QUIZ }o--o{ CHAPTER : covers
    QUIZ ||--o{ QUESTION : contains
    USER ||--o{ SCORES : earns
    QUIZ ||--o{ SCORES : "is attempted in"
    SCORES ||--o{ USER_ANSWERS : records
    QUESTION ||--o{ USER_ANSWERS : "is answered in"
```

### Design decisions

- **One check guards all admin pages.** It runs before every route in `admin.py`, so a new page there is protected
  as soon as it is added.
- **Every answer is saved, not just the total.** That is what makes the review page possible.
- **Deleting cleans up after itself.** Removing a quiz also removes its questions, attempts and answers.

## Quick start

You need Python 3.12.

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe seed_demo.py     # demo accounts and quizzes
.\venv\Scripts\python.exe app_start.py
```

Open http://127.0.0.1:5000.

| Demo role | Email | Password |
|---|---|---|
| Admin | `admin@example.com` | `admin-demo` |
| Student | `student@example.com` | `student-demo` |

Set the `SECRET_KEY` environment variable to stay logged in across restarts.

## Security

- Passwords are stored as salted hashes.
- Forms carry a CSRF token, so another site can't submit them on a user's behalf.
- Registration always creates a student, whatever the form sends.
- Students can open only their own attempts, and can't start a quiz before its date.

This is a course project. The countdown runs in the browser, so the server doesn't enforce the time limit.

## Tests

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\venv\Scripts\python.exe -m pytest -q
```

The tests try every admin route as a visitor and as a student, and cover grading, closed quizzes, private attempts,
cascading deletes and CSRF protection. They use an in-memory database.

## Project structure

```text
app_start.py     app setup
seed_demo.py     demo data
application/     routes, models and form checks
templates/       Jinja pages
static/          styles and countdown
tests/           pytest suite
```

Built by [Zuhair Khatib](https://www.linkedin.com/in/zuhair-khatib) in March 2025.
Security, tests and interface updated in December 2026 with Claude Code as a coding assistant.
