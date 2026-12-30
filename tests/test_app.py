import re
from datetime import date, timedelta

import pytest
from flask import g
from flask.testing import FlaskClient

from app_start import create_app
from application.database import db
from application.models import Quiz, Scores, User, UserAnswers
from seed_demo import seed

ADMIN = ("admin@example.com", "admin-demo")
STUDENT = ("student@example.com", "student-demo")
OTHER = ("student2@example.com", "student-demo")


class Browser(FlaskClient):
    """Forgets the cached user before each request, because the tests share one app context."""

    def open(self, *args, **kwargs):
        if g:
            g.pop("_login_user", None)
        return super().open(*args, **kwargs)


def make_app(**config):
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://", **config})
    app.test_client_class = Browser
    with app.app_context():
        seed()
    return app


@pytest.fixture
def app():
    app = make_app(WTF_CSRF_ENABLED=False)
    with app.app_context():
        yield app


def client_for(app, account):
    client = app.test_client()
    response = client.post("/login", data={"username": account[0], "password": account[1]})
    assert response.status_code == 302
    return client


def quiz(title):
    return Quiz.query.filter_by(title=title).one()


def answers_for(quiz, right):
    """Answer the first `right` questions correctly and the rest wrongly."""
    return {
        f"question_{q.id}": q.correct_option if i < right else q.correct_option % 4 + 1
        for i, q in enumerate(quiz.questions)
    }


def admin_routes(app):
    for rule in app.url_map.iter_rules():
        if rule.endpoint.startswith("admin."):
            for method in rule.methods & {"GET", "POST"}:
                yield method, re.sub(r"<int:\w+>", "1", rule.rule)


def test_every_admin_route_needs_an_admin(app):
    routes = list(admin_routes(app))
    assert len(routes) > 20
    visitor, student = app.test_client(), client_for(app, STUDENT)
    for method, url in routes:
        assert "/login" in visitor.open(url, method=method).headers.get("Location", ""), url
        assert student.open(url, method=method).status_code == 403, url


@pytest.mark.parametrize("account", [ADMIN, STUDENT])
def test_pages_load(app, account):
    client = client_for(app, account)
    urls = ["/user_dash", "/upcoming_quizzes", "/user_scores", "/view_quiz_details/1",
            "/attempt_quiz/1", "/performance_details/2"]
    if account == ADMIN:
        urls += [url for method, url in admin_routes(app) if method == "GET"]
    else:
        urls.append("/attempt_details/1")
    for url in urls:
        assert client.get(url).status_code == 200, url


def test_registration_cannot_create_an_admin(app):
    app.test_client().post("/register", data={
        "username": "new@example.com", "password": "long-enough", "full_name": "New",
        "qualification": "BSc", "dob": "2003-01-01", "type": "admin"})
    assert not User.query.filter_by(username="new@example.com").one().is_admin


def test_wrong_password_is_rejected(app):
    client = app.test_client()
    client.post("/login", data={"username": ADMIN[0], "password": "nope"})
    assert client.get("/admin_dash").status_code == 302


def test_quiz_is_graded_and_answers_are_saved(app):
    client, python = client_for(app, STUDENT), quiz("Python Basics")
    answers = answers_for(python, right=2)
    answers.popitem()  # skip the last question
    client.post(f"/attempt_quiz/{python.id}", data=answers)
    attempt = Scores.query.filter_by(quiz_id=python.id).one()
    assert attempt.total_score == 2
    assert len(attempt.answers) == 4 and attempt.answers[-1].answer is None


def test_todays_quiz_shows_as_attempted(app):
    client, python = client_for(app, STUDENT), quiz("Python Basics")
    client.post(f"/attempt_quiz/{python.id}", data=answers_for(python, 4))
    page = client.get("/upcoming_quizzes").text
    assert "Attempted" in page.split("Upcoming")[0]


def test_future_quiz_is_closed_to_students(app):
    future = quiz("Database Design")
    client = client_for(app, STUDENT)
    client.post(f"/attempt_quiz/{future.id}", data=answers_for(future, 2))
    assert Scores.query.filter_by(quiz_id=future.id).count() == 0


def test_students_cannot_see_each_others_attempts(app):
    attempt = Scores.query.join(User).filter(User.username == STUDENT[0]).first()
    assert client_for(app, STUDENT).get(f"/attempt_details/{attempt.id}").status_code == 200
    assert client_for(app, OTHER).get(f"/attempt_details/{attempt.id}").status_code == 404


def test_deleting_a_quiz_removes_its_attempts_and_answers(app):
    client_for(app, ADMIN).post(f"/delete_quiz/{quiz('SQL Joins').id}")
    assert Scores.query.count() == 0
    assert UserAnswers.query.count() == 0


def test_admin_builds_a_quiz(app):
    client = client_for(app, ADMIN)
    client.post("/new_quiz", data={"title": "Loops", "date_of_quiz": str(date.today() + timedelta(1)), "time_duration": "5"})
    new = quiz("Loops")
    client.post(f"/add_chapters_to_quiz/{new.id}", data={"chapters": ["1", "2"]})
    client.post(f"/add_chapters_to_quiz/{new.id}", data={"chapters": ["1"]})
    question = {"question_statement": "?", "option1": "a", "option2": "b", "option3": "c", "option4": "d"}
    assert client.post(f"/add_question_to_quiz/{new.id}", data={**question, "correct_option": "9"}).status_code == 400
    client.post(f"/add_question_to_quiz/{new.id}", data={**question, "correct_option": "2"})
    db.session.refresh(new)
    assert [c.id for c in new.chapters] == [1]
    assert len(new.questions) == 1


def test_admin_cannot_delete_or_demote_themselves(app):
    client, admin = client_for(app, ADMIN), User.query.filter_by(username=ADMIN[0]).one()
    client.post(f"/delete_user/{admin.id}")
    client.post(f"/edit_user/{admin.id}", data={"username": ADMIN[0], "full_name": "A", "qualification": "B", "dob": "2000-01-01", "type": "user"})
    db.session.refresh(admin)
    assert admin.is_admin


def test_forms_without_a_csrf_token_are_rejected():
    client = make_app().test_client()
    assert client.post("/login", data={"username": ADMIN[0], "password": ADMIN[1]}).status_code == 400
    token = re.search(r'name="csrf_token" value="([^"]+)"', client.get("/login").text).group(1)
    response = client.post("/login", data={"username": ADMIN[0], "password": ADMIN[1], "csrf_token": token})
    assert response.status_code == 302
