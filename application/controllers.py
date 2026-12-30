from flask import Flask, render_template, request, redirect, session, flash
from flask import current_app as app

from .models import *
from datetime import datetime
from app_start import login_manager
from application.models import db, User
from werkzeug.security import generate_password_hash

def initialize_database():
    db.create_all()
    admin_user = User.query.filter_by(username="admin").first()
    if not admin_user:
       
        admin_user = User(
            username="admin@example.com",
            full_name="Administrator",
            type="admin",  
        )
        admin_user.set_password("admin123")  
        db.session.add(admin_user)
        db.session.commit()
        print("Admin user created with username: 'admin@example.com' and password: 'admin123'")
    else:
        print("Admin user already exists.")


#############################LOGIN AND REGISTER###############################



@login_manager.user_loader
def load_user(user_id):
    return User.query.get(user_id)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session["user_id"] = user.id
            session["username"] = user.username
            session["user_type"] = user.type  
            flash("Logged in successfully!", category="success")
            if user.type == "admin":
                return redirect("/admin_dash")
            else:
                return redirect("/user_dash")
        else:
            flash("Invalid username or password.", category="danger")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        full_name = request.form.get("full_name")
        qualification = request.form.get("qualification")
        dob = request.form.get("dob")

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash("Username already exists. Please choose a different one.", category="danger")
            return redirect("/register")
        new_user = User(
            username=username,
            full_name=full_name,
            qualification=qualification,
            dob=datetime.strptime(dob, "%Y-%m-%d").date() if dob else None,
            type="user",
        )
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash("Registration successful! Please log in.", category="success")
        return redirect("/login")
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully!", category="success")
    return redirect("/login")


#____________ADMINISTRATOR CONTROLS_________________#

@app.route("/admin_dash", methods=["GET"])
def admin_dash():
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/login")  
    user = User.query.get(user_id)
    if not user or user.type != "admin":
        flash("Unauthorized access. Admins only.", category="danger")
        return redirect("/login")  
    subjects = Subject.query.all()
    return render_template("admin_dash.html", subjects=subjects, username=user.username)


@app.route("/subject_management", methods=["GET"])
def subject_management():
    subjects = Subject.query.all()  
    return render_template("subject_management.html", subjects=subjects)


@app.route("/user_management", methods=["GET"])
def user_management():
    users = User.query.all() 
    return render_template("user_management.html", users=users)


@app.route("/delete_user/<int:user_id>", methods=["POST"])
def delete_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return "User does not exist", 404
    db.session.delete(user)
    db.session.commit()
    flash("User deleted successfully!", category="success")
    return redirect("/user_management")


@app.route("/edit_subject/<int:subject_id>", methods=["GET", "POST"])
def edit_subject(subject_id):
    subject = Subject.query.get(subject_id)
    if not subject:
        return "Subject does not exist", 404
    if request.method == "POST":
        subject.name = request.form.get("name")
        subject.description = request.form.get("description")
        db.session.commit()
        flash("Subject updated successfully!", category="success")
        return redirect("/subject_management")
    return render_template("edit_subject.html", subject=subject)


@app.route("/delete_subject/<int:subject_id>", methods=["POST"])
def delete_subject(subject_id):
    subject = Subject.query.get(subject_id)
    if not subject:
        return "Subject does not exist", 404
    db.session.delete(subject)
    db.session.commit()
    flash("Subject deleted successfully!", category="success")
    return redirect("/subject_management")


@app.route("/select_subject_for_quiz", methods=["GET"])
def select_subject_for_quiz():
    subjects = Subject.query.all()
    return render_template("select_subject_for_quiz.html", subjects=subjects)


from datetime import datetime
@app.route("/edit_user/<int:user_id>", methods=["GET", "POST"])
def edit_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return "User does not exist", 404
    if request.method == "POST":
        user.username = request.form.get("username")
        user.full_name = request.form.get("full_name")
        user.qualification = request.form.get("qualification")
        dob_str = request.form.get("dob")
        user.dob = datetime.strptime(dob_str, "%Y-%m-%d").date()
        user.type = request.form.get("type")
        db.session.commit()
        flash("User updated successfully!", category="success")
        return redirect("/user_management")
    return render_template("edit_user.html", user=user)



@app.route("/newsubject", methods=["GET", "POST"])
def newsubject():
    if request.method == "POST":
        name = request.form.get("name")
        description = request.form.get("description")
        new_subject = Subject(name=name, description=description)
        db.session.add(new_subject)
        db.session.commit()
        flash("Subject added successfully!", category="success")
        return redirect("/subject_management")
    return render_template("new_subject.html")


@app.route("/upcoming_quizzes", methods=["GET"])
def upcoming_quizzes():
    user_id = session.get('user_id')
    if not user_id:
        return redirect("/login")
    today = datetime.today().date()
    todays_quizzes = Quiz.query.filter(Quiz.date_of_quiz == today).all()
    upcoming_quizzes = Quiz.query.filter(Quiz.date_of_quiz > today).all()
    past_scores = Scores.query.filter_by(user_id=user_id).join(Quiz).filter(Quiz.date_of_quiz < today).all()
    attempted_past_quizzes = {score.quiz_id: score.quiz for score in past_scores}.values()
    attempted_quiz_ids = [score.quiz_id for score in past_scores]
    not_attempted_past_quizzes = Quiz.query.filter(
        Quiz.date_of_quiz < today,
        ~Quiz.id.in_(attempted_quiz_ids)
    ).all()
    return render_template(
        "upcoming_quizzes.html",
        todays_quizzes=todays_quizzes,
        upcoming_quizzes=upcoming_quizzes,
        attempted_past_quizzes=attempted_past_quizzes,
        not_attempted_past_quizzes=not_attempted_past_quizzes,
        attempted_quiz_ids=attempted_quiz_ids
    )


@app.route("/newchapter/<int:subject_id>", methods=["GET", "POST"])
def newchapter(subject_id):
        subject = Subject.query.get(subject_id)
        if not subject:
            return "subject does not exist", 404
        if request.method == "POST":
            chapter_name = request.form.get("name")
            chapter_description = request.form.get("description")
            new_chapter = Chapter(name=chapter_name, description=chapter_description, subject_id=subject_id)
            db.session.add(new_chapter)
            db.session.commit()
            return redirect("/subject_management")
        return render_template("new_chapter.html", subject=subject)


@app.route("/delete_chapter/<int:chapter_id>")
def delete_chapter(chapter_id):
    chapter = Chapter.query.get(chapter_id)
    db.session.delete(chapter)
    db.session.commit()
    return redirect("/subject_management")


@app.route("/add_question_to_quiz/<int:quiz_id>", methods=["GET", "POST"])
def add_question_to_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return "Quiz does not exist", 404
    if request.method == "POST":
        question_statement = request.form.get("question_statement")
        option1 = request.form.get("option1")
        option2 = request.form.get("option2")
        option3 = request.form.get("option3")
        option4 = request.form.get("option4")
        correct_option = request.form.get("correct_option")
        new_question = Question(
            quiz_id=quiz_id,
            question_statement=question_statement,
            option1=option1,
            option2=option2,
            option3=option3,
            option4=option4,
            correct_option=int(correct_option)
        )
        db.session.add(new_question)
        db.session.commit()
        flash("Question added successfully!", category="success")
        return redirect(f"/edit_quiz/{quiz_id}")
    return render_template("add_question_to_quiz.html", quiz=quiz)


@app.route("/delete_question/<int:question_id>", methods=["POST"])
def delete_question(question_id):
    question = Question.query.get(question_id)
    if not question:
        return "Question does not exist", 404
    quiz_id = question.quiz_id
    db.session.delete(question)
    db.session.commit()
    flash("Question deleted successfully!", category="success")
    return redirect(f"/edit_quiz/{quiz_id}")


@app.route("/quiz_management", methods =["GET"])
def quiz_management():
    quizzes = Quiz.query.all()
    quiz_data = []
    for quiz in quizzes:
        total_questions = len(quiz.questions)
        total_chapters = len(quiz.chapters)
        quiz_data.append({
            "quiz": quiz,
            "total_questions": total_questions,
            "total_chapters": total_chapters
        })
    return render_template("quiz_management.html", quiz_data=quiz_data)


@app.route("/delete_quiz/<int:quiz_id>", methods=["POST"])
def delete_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return "Quiz does not exist", 404
    db.session.delete(quiz)
    db.session.commit()
    flash("Quiz deleted successfully!", category="success")
    return redirect("/quiz_management")


@app.route("/new_quiz/<int:subject_id>", methods=["GET", "POST"])
def new_quiz(subject_id):
    subject = Subject.query.get(subject_id)
    if not subject:
        return "Subject does not exist", 404
    if request.method == "POST":
        title = request.form.get("title")
        date_of_quiz = request.form.get("date_of_quiz")
        time_duration = request.form.get("time_duration")
        remarks = request.form.get("remarks")

        if not time_duration.isdigit():
            return "Invalid time duration. Please enter a numeric value in minutes."

        new_quiz = Quiz(
            title=title,
            date_of_quiz=datetime.strptime(date_of_quiz, "%Y-%m-%d").date(),
            time_duration=time_duration,
            remarks=remarks
        )
        db.session.add(new_quiz)
        db.session.commit()
        return redirect("/quiz_management")

    return render_template("new_quiz.html", subject=subject)
    

@app.route("/add_chapters_to_quiz/<int:quiz_id>", methods=["GET", "POST"])
def add_chapters_to_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return "Quiz does not exist", 404
    chapters = Chapter.query.all()
    if request.method == "POST":
        selected_chapters = request.form.getlist("chapters")
        for chapter_id in selected_chapters:
            chapter = Chapter.query.get(chapter_id)
            if chapter and chapter not in quiz.chapters:
                quiz.chapters.append(chapter)
        db.session.commit()
        return redirect("/quiz_management")
    return render_template("add_chapters_to_quiz.html", quiz=quiz,chapters=chapters)



@app.route("/select_chapters_for_quiz", methods=["GET", "POST"])
def select_chapters_for_quiz():
    subjects = Subject.query.all()
    if request.method == "POST":
        selected_chapters = request.form.getlist("chapters")
        return redirect(f"/new_quiz?chapters={','.join(selected_chapters)}")
    return render_template("select_chapters.html", subjects=subjects)



@app.route("/edit_quiz/<int:quiz_id>", methods=["GET", "POST"])
def edit_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return "Quiz does not exist", 404

    if request.method == "POST":
        quiz.title = request.form.get("title")
        date_of_quiz_str = request.form.get("date_of_quiz")
        quiz.date_of_quiz = datetime.strptime(date_of_quiz_str, "%Y-%m-%d").date()
        quiz.time_duration = request.form.get("time_duration")
        quiz.remarks = request.form.get("remarks")
        db.session.commit()
        flash("Quiz updated successfully!", category="success")
        return redirect(f"/edit_quiz/{quiz_id}")
    return render_template("edit_quiz.html", quiz=quiz)

# route to display the quizzes associated wirh a subject
# take subject_id on url
# and then take that id and query and display all the quizzes associated with that id
# subject_id.quizzes

@app.route("/fetchquiz/<int:subject_id>")
def fetch(subject_id):
    chapter = Chapter.query.get(subject_id) #we have fetched maths
    if not chapter:
        return "Subject not exist", 404
    if request.method == "GET":
        #we want to show all quizzes associated with math, so maths.chapters.quiz
        return 




@app.route("/quiz_scores/<int:quiz_id>", methods=["GET"])
def quiz_scores(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return "Quiz does not exist", 404

    scores = Scores.query.filter_by(quiz_id=quiz_id).all() 
    return render_template("quiz_scores.html", quiz=quiz, scores=scores)


# _______________USER_______________#

@app.route("/user_dash", methods=["GET"])
def user_dash():
    user_id = session.get('user_id')
    if not user_id:
        return redirect("/login")
    quizzes = Quiz.query.all()  #
    scores = Scores.query.filter_by(user_id=user_id).all()  
    return render_template("user_dash.html", quizzes=quizzes, scores=scores, user_id = user_id)



@app.route("/performance_details/<int:quiz_id>", methods=["GET"])
def view_performance(quiz_id):
    print(f"Requested Quiz ID: {quiz_id}")
    print("oooof")
    user_id = session.get('user_id')
    if not user_id:
        return redirect("/login")
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return "Quiz does not exist", 404
    scores = Scores.query.filter_by(user_id=user_id, quiz_id=quiz_id).all()
    questions = quiz.questions
    user_answers = {}
    for score in scores:
        user_answers[score.id] = {
            "score": score.total_score,
            "time_stamp": score.time_stamp,
        }
    return render_template(
        "performance_details.html",
        quiz=quiz,
        questions=questions,
        user_answers=user_answers,
        scores=scores
    )


@app.route("/view_quiz_details/<int:quiz_id>", methods=["GET"])
def view_quiz_details(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return "Quiz does not exist", 404
    return render_template("quiz_details.html", quiz=quiz)


@app.route("/user_summary", methods=["GET"])
def user_summary():
    user_id = session.get('user_id')
    if not user_id:
        return redirect("/login")
    total_quizzes = Quiz.query.count()
    attempted_quizzes = Scores.query.filter_by(user_id=user_id).count() 
    total_score = db.session.query(db.func.sum(Scores.total_score)).filter_by(user_id=user_id).scalar() or 0
    return render_template("user_summary.html", total_quizzes=total_quizzes, attempted_quizzes=attempted_quizzes, total_score=total_score)



@app.route("/attempt_details/<int:score_id>", methods=["GET"])
def attempt_details(score_id):
    user_id = session.get('user_id')
    if not user_id:
        return redirect("/login")
    score = Scores.query.get(score_id)
    if not score or score.user_id != user_id:
        return "Unauthorized or Score not found", 403
    quiz = score.quiz
    questions = quiz.questions
    user_answers = {}
    for question in questions:
        user_answer = UserAnswers.query.filter_by(score_id=score_id, question_id=question.id).first()
        user_answers[question.id] = {
            "user_answer": int(user_answer.answer) if user_answer and user_answer.answer is not None else None,
            "correct_answer": int(question.correct_option),
        }
    return render_template(
        "attempt_details.html",
        score=score,
        quiz=quiz,
        questions=questions,
        user_answers=user_answers
    )



@app.route("/attempt_quiz/<int:quiz_id>", methods=["GET", "POST"])
def attempt_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return "Quiz does not exist", 404
    user_id = session.get("user_id")
    user_type = session.get("user_type")
    if not user_id:
        return redirect("/login")
    questions = quiz.questions
    if request.method == "POST":
        score = 0
        candidate_score = Scores(
            total_score=0,
            quiz_id=quiz_id,
            user_id=user_id
        )
        db.session.add(candidate_score)
        db.session.commit()
        for question in questions:
            answer_by_user = request.form.get(f"question_{question.id}")
            is_correct = answer_by_user is not None and int(answer_by_user) == int(question.correct_option)
            if is_correct:
                score += 1
            user_answer = UserAnswers(
                score_id=candidate_score.id,
                question_id=question.id,
                answer=int(answer_by_user) if answer_by_user else None
            )
            db.session.add(user_answer)
        candidate_score.total_score = score
        db.session.commit()
        flash(f"Your Score: {score} / {len(questions)}", category="success")
        if user_type == "admin":
            return redirect("/admin_dash")
        else:
            return redirect("/user_dash")
    return render_template("attempt_quiz.html", quiz=quiz, questions=questions)

#______________SCORES_____________#

@app.route("/view_score/<int:score_id>", methods=["GET"])
def view_score(score_id):
    score = Scores.query.get(score_id)
    if not score:
        return "Score does not exist", 404
    return render_template("view_score.html", score=score)


@app.route("/edit_score/<int:score_id>", methods=["GET", "POST"])
def edit_score(score_id):
    score = Scores.query.get(score_id)
    if not score:
        return "Score does not exist", 404
    if request.method == "POST":
        score.total_score = request.form.get("total_score")
        db.session.commit()
        flash("Score updated successfully!", category="success")
        return redirect(f"/quiz_scores/{score.quiz_id}")
    return render_template("edit_score.html", score=score)


@app.route("/delete_score/<int:score_id>", methods=["POST"])
def delete_score(score_id):
    score = Scores.query.get(score_id)
    if not score:
        return "Score does not exist", 404
    db.session.delete(score)
    db.session.commit()
    flash("Score deleted successfully!", category="success")
    return redirect(f"/quiz_scores/{score.quiz_id}")


@app.route("/score_management", methods=["GET"])
def score_management():
    quizzes = Quiz.query.all()
    return render_template("score_management.html", quizzes=quizzes)


@app.route("/user_scores", methods=["GET"])
def user_scores():
    user_id = session.get('user_id')
    if not user_id:
        return redirect("/login")
    scores = Scores.query.filter_by(user_id=user_id).join(Quiz).all()
    quiz_scores = {}
    for score in scores:
        if score.quiz_id not in quiz_scores:
            quiz_scores[score.quiz_id] = {
                "quiz": score.quiz,
                "attempts": [],
            }
        quiz_scores[score.quiz_id]["attempts"].append(score)
    return render_template("user_scores.html", quiz_scores=quiz_scores)