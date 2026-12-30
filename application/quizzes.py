"""Student pages: find quizzes, attempt them and review the results."""

from datetime import date

from flask import Blueprint, current_app, flash, redirect, render_template, request
from flask_login import current_user

from .database import db
from .models import Quiz, Scores, UserAnswers

bp = Blueprint("quizzes", __name__)


@bp.before_request
def must_be_logged_in():
    if not current_user.is_authenticated:
        return current_app.login_manager.unauthorized()


def my_results():
    """The current user's attempts, grouped by quiz, with the best score as a percentage."""
    results = {}
    for score in sorted(current_user.scores, key=lambda s: s.time_stamp, reverse=True):
        results.setdefault(score.quiz, []).append(score)
    return [
        {
            "quiz": quiz,
            "attempts": attempts,
            "best": max(a.total_score for a in attempts),
            "percent": round(
                100 * max(a.total_score for a in attempts) / max(len(quiz.questions), 1)
            ),
        }
        for quiz, attempts in results.items()
    ]


@bp.route("/user_dash")
def user_dash():
    results = my_results()
    average = round(sum(r["percent"] for r in results) / len(results)) if results else 0
    stats = {
        "Quizzes available": Quiz.query.count(),
        "Quizzes attempted": len(results),
        "Total attempts": len(current_user.scores),
        "Average best score": f"{average}%",
    }
    todays = Quiz.query.filter(Quiz.date_of_quiz == date.today()).all()
    return render_template("user_dash.html", stats=stats, todays=todays)


@bp.route("/upcoming_quizzes")
def upcoming_quizzes():
    today = date.today()
    quizzes = Quiz.query.order_by(Quiz.date_of_quiz).all()
    sections = {
        "Today": [q for q in quizzes if q.date_of_quiz == today],
        "Upcoming": [q for q in quizzes if q.date_of_quiz > today],
        "Past": [q for q in quizzes if q.date_of_quiz < today],
    }
    attempted = {score.quiz_id for score in current_user.scores}
    return render_template("upcoming_quizzes.html", sections=sections, attempted=attempted)


@bp.route("/view_quiz_details/<int:quiz_id>")
def view_quiz_details(quiz_id):
    return render_template("quiz_details.html", quiz=db.get_or_404(Quiz, quiz_id))


@bp.route("/attempt_quiz/<int:quiz_id>", methods=["GET", "POST"])
def attempt_quiz(quiz_id):
    quiz = db.get_or_404(Quiz, quiz_id)
    if not quiz.is_open and not current_user.is_admin:
        flash(f"This quiz opens on {quiz.date_of_quiz}.", "danger")
        return redirect("/upcoming_quizzes")
    if not quiz.questions:
        flash("This quiz has no questions yet.", "danger")
        return redirect("/upcoming_quizzes")

    if request.method == "POST":
        attempt = Scores(quiz=quiz, user_id=current_user.id, total_score=0)
        for question in quiz.questions:
            answer = request.form.get(f"question_{question.id}", type=int)
            attempt.answers.append(UserAnswers(question_id=question.id, answer=answer))
            if answer == question.correct_option:
                attempt.total_score += 1
        db.session.add(attempt)
        db.session.commit()
        flash("Quiz submitted. Here are your results.", "success")
        return redirect(f"/attempt_details/{attempt.id}")
    return render_template("attempt_quiz.html", quiz=quiz)


@bp.route("/user_scores")
def user_scores():
    return render_template("user_scores.html", results=my_results())


@bp.route("/performance_details/<int:quiz_id>")
def performance_details(quiz_id):
    quiz = db.get_or_404(Quiz, quiz_id)
    scores = Scores.query.filter_by(user_id=current_user.id, quiz_id=quiz_id).all()
    return render_template("performance_details.html", quiz=quiz, scores=scores)


@bp.route("/attempt_details/<int:score_id>")
def attempt_details(score_id):
    # Someone else's attempt looks the same as one that doesn't exist.
    score = Scores.query.filter_by(id=score_id, user_id=current_user.id).first_or_404()
    return render_template("attempt_details.html", score=score)
