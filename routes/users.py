import sqlite3
import threading

from flask import Blueprint, jsonify, request

from services.active_users import get_active_users_snapshot, set_active
from services.user_service import add_user, get_user_by_id

users_bp = Blueprint("users", __name__, url_prefix="/users")


@users_bp.route("", methods=["POST"])
def create_user():
    payload = request.get_json(silent=True) or {}
    name = (payload.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name is required"}), 400

    tags = payload.get("tags")
    if tags is not None and not isinstance(tags, list):
        return jsonify({"error": "tags must be a list"}), 400

    try:
        user_id = add_user(name, tags=tags)
    except sqlite3.IntegrityError:
        return jsonify({"error": "user already exists"}), 409

    return jsonify({"id": user_id, "name": name}), 201


@users_bp.route("/<int:uid>", methods=["GET"])
def get_user(uid: int):
    user = get_user_by_id(uid)
    if user is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(user.to_dict()), 200


@users_bp.route("/<int:uid>/activate", methods=["POST"])
def activate(uid: int):
    def worker():
        set_active(uid)

    threading.Thread(target=worker, daemon=True).start()
    return jsonify(
        {
            "status": "processing",
            "active": get_active_users_snapshot(),
        }
    ), 202
