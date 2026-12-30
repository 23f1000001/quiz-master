from datetime import date, datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .database import db


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, unique=True, nullable=False)
    password_hash = db.Column(db.String, nullable=False)
    full_name = db.Column(db.String, nullable=False)
    qualification = db.Column(db.String, nullable=False)
    dob = db.Column(db.Date, nullable=False)
    type = db.Column(db.String, default="user")
    scores = db.relationship("Scores", backref="user", cascade="all, delete-orphan")

    @property
    def is_admin(self):
        return self.type == "admin"

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    description = db.Column(db.String, nullable=False)
    chapters = db.relationship("Chapter", backref="subject", cascade="all, delete-orphan")


# A quiz can cover many chapters, and a chapter can appear in many quizzes.
quiz_chapter = db.Table(
    "quiz_chapter",
    db.Column("quiz_id", db.Integer, db.ForeignKey("quiz.id"), primary_key=True),
    db.Column("chapter_id", db.Integer, db.ForeignKey("chapter.id"), primary_key=True),
)


class Chapter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    description = db.Column(db.String, nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subject.id"), nullable=False)


class Quiz(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False)
    date_of_quiz = db.Column(db.Date, nullable=False)
    time_duration = db.Column(db.Integer, nullable=False)  # minutes
    remarks = db.Column(db.String)
    chapters = db.relationship("Chapter", secondary=quiz_chapter, backref="quizzes")
    questions = db.relationship("Question", backref="quiz", cascade="all, delete-orphan")
    scores = db.relationship("Scores", backref="quiz", cascade="all, delete-orphan")

    @property
    def is_open(self):
        return self.date_of_quiz <= date.today()


class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quiz.id"), nullable=False)
    question_statement = db.Column(db.String, nullable=False)
    option1 = db.Column(db.String, nullable=False)
    option2 = db.Column(db.String, nullable=False)
    option3 = db.Column(db.String, nullable=False)
    option4 = db.Column(db.String, nullable=False)
    correct_option = db.Column(db.Integer, nullable=False)  # 1 to 4
    answers = db.relationship("UserAnswers", backref="question", cascade="all, delete-orphan")

    @property
    def options(self):
        return [self.option1, self.option2, self.option3, self.option4]


class Scores(db.Model):
    """One attempt at a quiz."""

    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quiz.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    total_score = db.Column(db.Integer, nullable=False)
    time_stamp = db.Column(db.DateTime, nullable=False, default=datetime.now)
    answers = db.relationship("UserAnswers", backref="score", cascade="all, delete-orphan")


class UserAnswers(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    score_id = db.Column(db.Integer, db.ForeignKey("scores.id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("question.id"), nullable=False)
    answer = db.Column(db.Integer)  # empty when the question was skipped
