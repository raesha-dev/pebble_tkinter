"""Optional Flask backend for Pebble.

The desktop app uses the same services directly. Run this file only when a
small HTTP backend is required for demos, integration, or future expansion.
"""
from flask import Flask, jsonify, request

from database.db import init_schema
from services import child_service, vaccine_service


app = Flask(__name__)


@app.before_request
def _ensure_schema():
    if not getattr(app, "_pebble_ready", False):
        init_schema()
        app._pebble_ready = True


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "Pebble"})


@app.get("/children")
def children():
    search = request.args.get("search")
    return jsonify(child_service.list_children(search))


@app.post("/children")
def create_child():
    payload = request.get_json(force=True)
    child_id = child_service.add_child(
        payload["name"],
        payload["dob"],
        payload.get("gender"),
        payload.get("blood_group"),
        payload.get("category"),
        payload.get("guardian_id"),
        payload.get("locality_id"),
    )
    return jsonify({"child_id": child_id}), 201


@app.get("/vaccines")
def vaccines():
    return jsonify(vaccine_service.all_vaccines())


@app.get("/stats")
def stats():
    return jsonify(vaccine_service.dashboard_counts())


if __name__ == "__main__":
    app.run(debug=True, port=5000)
