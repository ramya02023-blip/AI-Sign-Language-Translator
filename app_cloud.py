import os
import sqlite3
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "gestures.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS gestures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                gesture TEXT NOT NULL,
                time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


init_db()


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/recognition")
def recognition():
    return render_template("index.html")


@app.route("/save_gesture", methods=["POST"])
def save_gesture():
    data = request.get_json(silent=True) or {}
    gesture = str(data.get("gesture", "")).strip()

    if not gesture or len(gesture) > 100:
        return jsonify({"error": "Invalid gesture"}), 400

    with get_db() as conn:
        conn.execute(
            "INSERT INTO gestures (gesture) VALUES (?)",
            (gesture,)
        )

    return jsonify({"status": "saved", "gesture": gesture})


@app.route("/history")
def history():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, gesture, time FROM gestures ORDER BY id DESC LIMIT 20"
        ).fetchall()

    return jsonify([
        [row["id"], row["gesture"], row["time"]]
        for row in rows
    ])


@app.route("/emergency_alert", methods=["POST"])
def emergency_alert():
    return jsonify({
        "message": "Emergency Alert requested. No external alert has been sent."
    })


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)