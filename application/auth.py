"""Login, registration and logout."""

from flask import Blueprint, flash, redirect, render_template, request
from flask_login import current_user, login_user, logout_user

from . import forms
from .database import db
from .models import User

bp = Blueprint("auth", __name__)


def home_for(user):
    return "/admin_dash" if user.is_admin else "/user_dash"


@bp.route("/")
def index():
    return redirect(home_for(current_user) if current_user.is_authenticated else "/login")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=forms.text("username")).first()
        if user and user.check_password(request.form.get("password", "")):
            login_user(user)
            return redirect(home_for(user))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = forms.text("username")
        password = request.form.get("password", "")
        if len(password) < 8:
            flash("Please choose a password with at least 8 characters.", "danger")
            return redirect("/register")
        if User.query.filter_by(username=username).first():
            flash("That email is already registered.", "danger")
            return redirect("/register")
        # The account type is set here and never read from the form.
        user = User(
            username=username,
            full_name=forms.text("full_name"),
            qualification=forms.text("qualification"),
            dob=forms.day("dob"),
            type="user",
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Registration successful! Please log in.", "success")
        return redirect("/login")
    return render_template("register.html")


@bp.route("/logout")
def logout():
    logout_user()
    flash("You have been logged out.", "success")
    return redirect("/login")
