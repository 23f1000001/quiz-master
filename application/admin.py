"""Admin pages: users, subjects, chapters, quizzes, questions and scores."""

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request
from flask_login import current_user

from . import forms
from .database import db
from .models import Chapter, Question, Quiz, Scores, Subject, User

bp = Blueprint("admin", __name__)


@bp.before_request
def admins_only():
    """Runs before every route in this file, so no admin page can be left open by mistake."""
    if not current_user.is_authenticated:
        return current_app.login_manager.unauthorized()
    if not current_user.is_admin:
        abort(403, "This page is for admins only.")


def save(message, next_page):
    db.session.commit()
    flash(message, "success")
    return redirect(next_page)


@bp.route("/admin_dash")
def admin_dash():
    counts = {
        "Students": User.query.filter(User.type != "admin").count(),
        "Subjects": Subject.query.count(),
        "Quizzes": Quiz.query.count(),
        "Attempts": Scores.query.count(),
    }
    recent = Scores.query.order_by(Scores.time_stamp.desc()).limit(5).all()
    return render_template("admin_dash.html", counts=counts, recent=recent)


# ---------------------------- Users ----------------------------


@bp.route("/user_management")
def user_management():
    return render_template("user_management.html", users=User.query.all())


@bp.route("/edit_user/<int:user_id>", methods=["GET", "POST"])
def edit_user(user_id):
    user = db.get_or_404(User, user_id)
    if request.method == "POST":
        username = forms.text("username")
        if User.query.filter(User.username == username, User.id != user.id).first():
            flash("Another user already has that email.", "danger")
            return redirect(f"/edit_user/{user.id}")
        user.username = username
        user.full_name = forms.text("full_name")
        user.qualification = forms.text("qualification")
        user.dob = forms.day("dob")
        if user.id != current_user.id:  # admins can't lock themselves out
            user.type = "admin" if request.form.get("type") == "admin" else "user"
        return save("User updated.", "/user_management")
    return render_template("edit_user.html", user=user)


@bp.route("/delete_user/<int:user_id>", methods=["POST"])
def delete_user(user_id):
    user = db.get_or_404(User, user_id)
    if user.id == current_user.id:
        flash("You can't delete your own account.", "danger")
        return redirect("/user_management")
    db.session.delete(user)
    return save("User deleted.", "/user_management")


# ---------------------------- Subjects and chapters ----------------------------


@bp.route("/subject_management")
def subject_management():
    return render_template("subject_management.html", subjects=Subject.query.all())


@bp.route("/newsubject", methods=["GET", "POST"])
def newsubject():
    if request.method == "POST":
        db.session.add(Subject(name=forms.text("name"), description=forms.text("description")))
        return save("Subject added.", "/subject_management")
    return render_template("name_form.html", heading="New subject", item=None)


@bp.route("/edit_subject/<int:subject_id>", methods=["GET", "POST"])
def edit_subject(subject_id):
    subject = db.get_or_404(Subject, subject_id)
    if request.method == "POST":
        subject.name = forms.text("name")
        subject.description = forms.text("description")
        return save("Subject updated.", "/subject_management")
    return render_template("name_form.html", heading="Edit subject", item=subject)


@bp.route("/delete_subject/<int:subject_id>", methods=["POST"])
def delete_subject(subject_id):
    db.session.delete(db.get_or_404(Subject, subject_id))
    return save("Subject deleted.", "/subject_management")


@bp.route("/newchapter/<int:subject_id>", methods=["GET", "POST"])
def newchapter(subject_id):
    subject = db.get_or_404(Subject, subject_id)
    if request.method == "POST":
        subject.chapters.append(
            Chapter(name=forms.text("name"), description=forms.text("description"))
        )
        return save("Chapter added.", "/subject_management")
    return render_template("name_form.html", heading=f"New chapter in {subject.name}", item=None)


@bp.route("/edit_chapter/<int:chapter_id>", methods=["GET", "POST"])
def edit_chapter(chapter_id):
    chapter = db.get_or_404(Chapter, chapter_id)
    if request.method == "POST":
        chapter.name = forms.text("name")
        chapter.description = forms.text("description")
        return save("Chapter updated.", "/subject_management")
    return render_template("name_form.html", heading="Edit chapter", item=chapter)


@bp.route("/delete_chapter/<int:chapter_id>", methods=["POST"])
def delete_chapter(chapter_id):
    db.session.delete(db.get_or_404(Chapter, chapter_id))
    return save("Chapter deleted.", "/subject_management")


# ---------------------------- Quizzes and questions ----------------------------


def fill_quiz(quiz):
    quiz.title = forms.text("title")
    quiz.date_of_quiz = forms.day("date_of_quiz")
    quiz.time_duration = forms.number("time_duration", 1, 600)
    quiz.remarks = forms.text("remarks", required=False)


@bp.route("/quiz_management")
def quiz_management():
    quizzes = Quiz.query.order_by(Quiz.date_of_quiz.desc()).all()
    return render_template("quiz_management.html", quizzes=quizzes)


@bp.route("/new_quiz", methods=["GET", "POST"])
def new_quiz():
    if request.method == "POST":
        quiz = Quiz()
        fill_quiz(quiz)
        db.session.add(quiz)
        db.session.commit()
        return save("Quiz created. Now choose its chapters.", f"/add_chapters_to_quiz/{quiz.id}")
    return render_template("new_quiz.html")


@bp.route("/edit_quiz/<int:quiz_id>", methods=["GET", "POST"])
def edit_quiz(quiz_id):
    quiz = db.get_or_404(Quiz, quiz_id)
    if request.method == "POST":
        fill_quiz(quiz)
        return save("Quiz updated.", f"/edit_quiz/{quiz.id}")
    return render_template("edit_quiz.html", quiz=quiz)


@bp.route("/delete_quiz/<int:quiz_id>", methods=["POST"])
def delete_quiz(quiz_id):
    db.session.delete(db.get_or_404(Quiz, quiz_id))
    return save("Quiz deleted.", "/quiz_management")


@bp.route("/add_chapters_to_quiz/<int:quiz_id>", methods=["GET", "POST"])
def add_chapters_to_quiz(quiz_id):
    quiz = db.get_or_404(Quiz, quiz_id)
    if request.method == "POST":
        # The ticked boxes are the full list, so unticking a chapter removes it.
        quiz.chapters = Chapter.query.filter(
            Chapter.id.in_(request.form.getlist("chapters", type=int))
        ).all()
        return save("Chapters saved.", f"/edit_quiz/{quiz.id}")
    return render_template("add_chapters_to_quiz.html", quiz=quiz, subjects=Subject.query.all())


@bp.route("/add_question_to_quiz/<int:quiz_id>", methods=["GET", "POST"])
def add_question_to_quiz(quiz_id):
    quiz = db.get_or_404(Quiz, quiz_id)
    if request.method == "POST":
        quiz.questions.append(
            Question(
                question_statement=forms.text("question_statement"),
                option1=forms.text("option1"),
                option2=forms.text("option2"),
                option3=forms.text("option3"),
                option4=forms.text("option4"),
                correct_option=forms.number("correct_option", 1, 4),
            )
        )
        return save("Question added.", f"/edit_quiz/{quiz.id}")
    return render_template("add_question_to_quiz.html", quiz=quiz)


@bp.route("/delete_question/<int:question_id>", methods=["POST"])
def delete_question(question_id):
    question = db.get_or_404(Question, question_id)
    quiz_id = question.quiz_id
    db.session.delete(question)
    return save("Question deleted.", f"/edit_quiz/{quiz_id}")


# ---------------------------- Scores ----------------------------


@bp.route("/score_management")
def score_management():
    rows = []
    for quiz in Quiz.query.order_by(Quiz.date_of_quiz.desc()).all():
        possible = len(quiz.questions) * len(quiz.scores)
        earned = sum(score.total_score for score in quiz.scores)
        rows.append((quiz, round(100 * earned / possible) if possible else None))
    return render_template("score_management.html", rows=rows)


@bp.route("/quiz_scores/<int:quiz_id>")
def quiz_scores(quiz_id):
    return render_template("quiz_scores.html", quiz=db.get_or_404(Quiz, quiz_id))


@bp.route("/edit_score/<int:score_id>", methods=["GET", "POST"])
def edit_score(score_id):
    score = db.get_or_404(Scores, score_id)
    if request.method == "POST":
        score.total_score = forms.number("total_score", 0, len(score.quiz.questions))
        return save("Score updated.", f"/quiz_scores/{score.quiz_id}")
    return render_template("edit_score.html", score=score)


@bp.route("/delete_score/<int:score_id>", methods=["POST"])
def delete_score(score_id):
    score = db.get_or_404(Scores, score_id)
    quiz_id = score.quiz_id
    db.session.delete(score)
    return save("Score deleted.", f"/quiz_scores/{quiz_id}")
