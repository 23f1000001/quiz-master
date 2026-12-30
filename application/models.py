from .database import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


class User(db.Model, UserMixin):
    id = db.Column(db.Integer(), primary_key=True)
    username = db.Column(db.String(), unique=True, nullable=False)
    password_hash = db.Column(db.String(), nullable=False)
    full_name = db.Column(db.String(), nullable=False)
    qualification = db.Column(db.String(), nullable=False)
    dob = db.Column(db.Date(), nullable=False)
    type = db.Column(db.String(), default='general')
    def set_password(self, password):
        self.password_hash=generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    score = db.relationship('Scores', backref=db.backref('user', lazy=True), cascade="all, delete")


class Subject(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    name = db.Column(db.String(), nullable=False)
    description = db.Column(db.String(), nullable=False)
    chapters = db.relationship('Chapter', backref='subject', lazy=True, cascade="all, delete")



class Chapter(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    name = db.Column(db.String(), nullable=False)
    description = db.Column(db.String(), nullable=False)
    subject_id = db.Column(db.Integer(), db.ForeignKey('subject.id'), nullable=False)

quiz_chapter = db.Table('quiz_chapter',
    db.Column('quiz_id', db.Integer, db.ForeignKey('quiz.id'), primary_key=True),
    db.Column('chapter_id', db.Integer, db.ForeignKey('chapter.id'), primary_key=True)
)

class Quiz(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    title = db.Column(db.String(), nullable=False)
    date_of_quiz = db.Column(db.Date(), nullable=False)
    title = db.Column(db.String(), nullable=False)
    time_duration = db.Column(db.Integer(), nullable=False) 
    remarks = db.Column(db.String(), nullable=True)  
    chapters = db.relationship('Chapter', secondary='quiz_chapter', backref='quiz', lazy=True)
    questions = db.relationship('Question', backref='quiz', lazy=True, cascade="all, delete-orphan")
    scores = db.relationship('Scores', backref='quiz', cascade="all, delete-orphan", lazy=True)


class Question(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    quiz_id = db.Column(db.Integer(), db.ForeignKey('quiz.id'), nullable=False) 
    question_statement = db.Column(db.String(), nullable=False)
    option1 = db.Column(db.String(), nullable=False)
    option2 = db.Column(db.String(), nullable=False)
    option3 = db.Column(db.String(), nullable=False)
    option4 = db.Column(db.String(), nullable=False)
    correct_option = db.Column(db.Integer(), nullable=False)  

user_quiz = db.Table('user_quiz',
                     db.Column('user_id', db.Integer(), db.ForeignKey('user.id'),primary_key=True),
                     db.Column('quiz_id', db.Integer(), db.ForeignKey('quiz.id'), primary_key=True)
                     )

class Scores(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    quiz_id = db.Column(db.Integer(), db.ForeignKey('quiz.id'), nullable=False)  
    user_id = db.Column(db.Integer(), db.ForeignKey('user.id'), nullable=False)  
    total_score = db.Column(db.Integer(), nullable=False)
    time_stamp = db.Column(db.DateTime(), nullable=False, default=datetime.utcnow)
    

class UserAnswers(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    score_id = db.Column(db.Integer, db.ForeignKey('scores.id'), nullable=False) 
    question_id = db.Column(db.Integer, db.ForeignKey('question.id'), nullable=False) 
    answer = db.Column(db.Integer, nullable=True)