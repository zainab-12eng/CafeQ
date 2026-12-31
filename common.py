"""Helpers shared by all modules."""
from functools import wraps

from flask import abort, g, redirect

PICTURES = {"chicken samosa": "chicken", "macaroni": "macaroni", "samosa": "samosa",
            "burger": "burger", "biryani": "biryani", "fries": "fries", "shawarma": "shawarma",
            "sandwich": "sandwich", "coffee": "coffee", "chai": "chai", "drink": "drinks"}


def picture(item):
    name = item["name"].lower()
    stem = next((v for k, v in PICTURES.items() if k in name), "hero")
    return item["photo"] or f"/static/food/{stem}.jpg"


def role(*roles):
    def wrap(view):
        @wraps(view)
        def inner(*args, **kwargs):
            if not g.user:
                return redirect("/login")
            if roles and g.user["role"] not in roles:
                abort(403)
            return view(*args, **kwargs)
        return inner
    return wrap
