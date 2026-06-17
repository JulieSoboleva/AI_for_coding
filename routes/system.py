import threading

from flask import Blueprint, jsonify

from services.tasks import long_running_task

system_bp = Blueprint("system", __name__)


@system_bp.route("/slow", methods=["GET"])
def slow():
    def worker():
        long_running_task(10_000)

    threading.Thread(target=worker, daemon=True).start()
    return jsonify({"status": "processing"}), 202


@system_bp.route("/wrong", methods=["GET"])
def wrong():
    try:
        result = 10 / 0
    except ZeroDivisionError:
        return jsonify({"error": "division by zero"}), 500
    return jsonify({"data": result}), 200
