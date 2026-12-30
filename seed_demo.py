"""Adds demo accounts, subjects and quizzes. Run once: python seed_demo.py"""

from datetime import date, datetime, timedelta

from app_start import create_app
from application.database import db
from application.models import Chapter, Question, Quiz, Scores, Subject, User, UserAnswers

QUIZZES = [
    # title, days from today, minutes, chapter, questions (text, four options, correct option)
    ("Python Basics", 0, 10, "Core Python", [
        ("Which type can't be changed after it is created?", ["list", "dict", "tuple", "set"], 3),
        ("What does len({'a': 1, 'b': 2}) return?", ["1", "2", "4", "An error"], 2),
        ("Which keyword defines a function?", ["func", "def", "lambda x", "function"], 2),
        ("What is 7 // 2?", ["3.5", "4", "3", "1"], 3),
    ]),
    ("SQL Joins", -3, 15, "Queries", [
        ("Which join keeps only the rows that match in both tables?", ["LEFT JOIN", "INNER JOIN", "FULL JOIN", "CROSS JOIN"], 2),
        ("Which clause filters groups after GROUP BY?", ["WHERE", "HAVING", "ORDER BY", "LIMIT"], 2),
        ("What fills the unmatched right side of a LEFT JOIN?", ["0", "An empty string", "NULL", "The row is dropped"], 3),
    ]),
    ("Database Design", 4, 20, "Schema design", [
        ("What does a foreign key point to?", ["A key in a table", "An index file", "A view", "A trigger"], 1),
        ("How is a many-to-many relationship usually stored?", ["A longer row", "A link table", "Two databases", "A JSON file"], 2),
    ]),
]


def person(username, name, qualification, password, kind="user"):
    user = User(username=username, full_name=name, qualification=qualification, dob=date(2002, 5, 5), type=kind)
    user.set_password(password)
    db.session.add(user)
    return user


def seed():
    if User.query.filter_by(username="admin@example.com").first():
        print("Demo data is already there.")
        return
    person("admin@example.com", "Demo Admin", "MSc", "admin-demo", "admin")
    students = [
        person("student@example.com", "Asha Rao", "BSc", "student-demo"),
        person("student2@example.com", "Leo Martin", "BSc", "student-demo"),
    ]
    chapters = {}
    for subject, description, names in [
        ("Programming", "Writing and reading code", ["Core Python"]),
        ("Databases", "Storing and querying data", ["Queries", "Schema design"]),
    ]:
        chapters.update({name: Chapter(name=name, description=f"{name} for beginners") for name in names})
        db.session.add(Subject(name=subject, description=description, chapters=[chapters[n] for n in names]))

    for title, days, minutes, chapter, questions in QUIZZES:
        db.session.add(Quiz(
            title=title, date_of_quiz=date.today() + timedelta(days=days), time_duration=minutes,
            chapters=[chapters[chapter]],
            questions=[
                Question(question_statement=text, option1=o[0], option2=o[1], option3=o[2], option4=o[3], correct_option=correct)
                for text, o, correct in questions
            ],
        ))
    db.session.flush()

    # A few finished attempts, so the score pages have something to show.
    sql = Quiz.query.filter_by(title="SQL Joins").one()
    for student, days_ago, answers in [(students[0], 3, [2, 1, 3]), (students[1], 2, [2, 1, 1]), (students[0], 1, [2, 2, 3])]:
        marks = [UserAnswers(question_id=q.id, answer=a) for q, a in zip(sql.questions, answers)]
        total = sum(a == q.correct_option for q, a in zip(sql.questions, answers))
        db.session.add(Scores(quiz=sql, user_id=student.id, total_score=total, answers=marks,
                              time_stamp=datetime.now() - timedelta(days=days_ago)))
    db.session.commit()
    print("Demo data added. See the README for the logins.")


if __name__ == "__main__":
    with create_app().app_context():
        seed()
