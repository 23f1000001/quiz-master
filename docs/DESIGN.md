# Design document: Quiz Master

By Zuhair Khatib, for Modern Application Development I (IIT Madras BS).
Based on the original project report and updated to match the current code.

## 1. Purpose

Teachers need a simple way to publish quizzes, and students need more than a score at the end.
Quiz Master lets an admin build a question bank and schedule quizzes. Students take them, see which answers were wrong,
and try again.

## 2. Approach

1. **Requirements:** list what admins and students each need to do.
2. **Database:** design the tables around quizzes, questions and attempts.
3. **Backend:** build the pages and form handling in Flask.
4. **Frontend:** build the pages with Jinja templates and Bootstrap.

## 3. Technology choices

| Part | Choice | Why |
|---|---|---|
| Server | Flask | Small, and enough for a server-rendered app |
| Data | SQLAlchemy and SQLite | Relational data with no database server to install |
| Login | Flask-Login | Handles sessions and the current user |
| Forms | Flask-WTF | Protects every form with a CSRF token |
| Pages | Jinja and Bootstrap 5 | Shared layouts that also work on phones |

## 4. Data model

| Table | What it stores |
|---|---|
| `User` | Email, password hash, name, qualification, date of birth and type (student or admin) |
| `Subject` | Name and description |
| `Chapter` | Name and description, inside one subject |
| `Quiz` | Title, date, duration and remarks |
| `quiz_chapter` | Which chapters a quiz covers (many to many) |
| `Question` | Question text, four options and the correct one |
| `Scores` | One row per attempt: who, which quiz, score and time |
| `UserAnswers` | The option chosen for each question in an attempt |

Keeping `Scores` and `UserAnswers` separate allows unlimited retries, each with its own answers.
The [README](../README.md#data-model) has a diagram.

## 5. Pages and actions

| Who | Main routes |
|---|---|
| **Everyone** | `/login`, `/register`, `/logout` |
| **Students** | `/user_dash`, `/upcoming_quizzes`, `/attempt_quiz/<id>`, `/attempt_details/<id>`, `/performance_details/<id>`, `/user_scores` |
| **Admins: content** | `/subject_management`, `/newchapter/<id>`, `/quiz_management`, `/new_quiz`, `/edit_quiz/<id>`, `/add_question_to_quiz/<id>` |
| **Admins: people and results** | `/admin_dash`, `/user_management`, `/score_management`, `/quiz_scores/<id>`, `/edit_score/<id>` |

## 6. Taking a quiz

```mermaid
sequenceDiagram
    actor Student
    participant Page
    participant Flask
    participant DB as SQLite
    Student->>Flask: Open a quiz
    Flask->>Flask: Logged in? Has the date arrived?
    Flask-->>Page: Questions and time limit
    Page->>Page: Count down
    Page->>Flask: Submit (by the student or when time runs out)
    Flask->>DB: Save every answer and the score
    Flask-->>Student: Results, question by question
```

## 7. Possible next steps

- Enforce the time limit on the server as well as in the browser.
- Show admins which questions students get wrong most often.
- Notify students when a new quiz opens.
