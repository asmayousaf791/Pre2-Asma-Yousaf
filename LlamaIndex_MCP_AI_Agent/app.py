"""
Live Dual-Tool AI Agent Web UI (G:\AI_Agent_Project\app.py)
Runs on http://127.0.0.1:5060
Shows live Agent Q&A, real-time Tool Call Traces, and the Live Student Database Table!
"""

import os
import webbrowser
from pathlib import Path
from threading import Timer

from flask import Flask, jsonify, render_template, request

from agent import ask_agent
from student_db import fetch_all_students, get_db_summary, init_db


BASE_DIR = Path(__file__).resolve().parent
init_db()

app = Flask(__name__, template_folder=str(BASE_DIR / "templates"))


@app.route("/")
def home():
    return render_template("agent_ui.html")


@app.route("/api/students", methods=["GET"])
def api_students():
    return jsonify(
        {
            "summary": get_db_summary(),
            "students": fetch_all_students(),
        }
    )


@app.route("/api/reset_db", methods=["POST"])
def api_reset_db():
    init_db(reset=True)
    return jsonify({"status": "reset", "summary": get_db_summary()})


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    if not question:
        return jsonify({"error": "Please enter a question for the AI Agent."}), 400
    try:
        result = ask_agent(question)
        return jsonify(result)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5080))
    no_browser = os.environ.get("NO_BROWSER", "0") == "1"
    url = f"http://127.0.0.1:{port}"
    print(f"[INFO] Dual-Tool AI Agent UI running at {url}")
    if not no_browser:
        Timer(1.2, lambda: webbrowser.open(url)).start()
    app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False)
