"""Small helpers that read and check submitted form values."""

from datetime import datetime

from flask import abort, request


def text(name, required=True):
    value = request.form.get(name, "").strip()
    if required and not value:
        abort(400, f"Please fill in {name.replace('_', ' ')}.")
    return value


def number(name, low, high):
    try:
        value = int(request.form.get(name, ""))
    except ValueError:
        value = None
    if value is None or not low <= value <= high:
        abort(400, f"{name.replace('_', ' ').capitalize()} must be a number from {low} to {high}.")
    return value


def day(name):
    try:
        return datetime.strptime(request.form.get(name, ""), "%Y-%m-%d").date()
    except ValueError:
        abort(400, f"Please enter a valid date for {name.replace('_', ' ')}.")
