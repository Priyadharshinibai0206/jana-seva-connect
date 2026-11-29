from functools import wraps
from flask import session, jsonify


def admin_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            return jsonify({"error": "Municipality login required"}), 401
        return function(*args, **kwargs)
    return wrapper
