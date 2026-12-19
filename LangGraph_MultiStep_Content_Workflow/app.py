r"""
QuillGraph Studio — Animated 3-Step LangGraph Essay Workflow Web App
Port: 5090 (http://127.0.0.1:5090)

Uses LangGraph `essay_workflow.stream(..., stream_mode="updates")` with Server-Sent Events (SSE)
so every node execution (Outline -> Draft -> Polish) animates and streams live in the browser!
"""

from __future__ import annotations

import json
import os
import threading
import time
import webbrowser
from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request, stream_with_context

from essay_graph import EssayState, essay_workflow, get_graph_mermaid


BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, template_folder=str(BASE_DIR / "templates"))

NODE_ORDER = ["plan_outline", "write_draft", "polish_essay"]
NEXT_NODE = {
    "plan_outline": "write_draft",
    "write_draft": "polish_essay",
    "polish_essay": None,
}


@app.route("/")
def index():
    return render_template("studio.html")


@app.route("/api/graph-info")
def graph_info():
    return jsonify(
        {
            "framework": "LangGraph (StateGraph)",
            "nodes": [
                {
                    "id": "plan_outline",
                    "step": 1,
                    "title": "Outline & Thesis Planner",
                    "reads": ["title", "summary", "tone"],
                    "writes": ["outline"],
                },
                {
                    "id": "write_draft",
                    "step": 2,
                    "title": "Full Essay Drafter",
                    "reads": ["title", "summary", "tone", "outline"],
                    "writes": ["draft"],
                },
                {
                    "id": "polish_essay",
                    "step": 3,
                    "title": "Editorial Review & Polisher",
                    "reads": ["title", "summary", "tone", "draft"],
                    "writes": ["final_essay", "critique_notes"],
                },
            ],
            "edges": [
                "START -> plan_outline",
                "plan_outline -> write_draft",
                "write_draft -> polish_essay",
                "polish_essay -> END",
            ],
            "mermaid": get_graph_mermaid(),
        }
    )


def _sse(event_name: str, payload: dict) -> str:
    return f"event: {event_name}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"


@app.route("/api/stream-essay", methods=["POST"])
def stream_essay():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    summary = (data.get("summary") or "").strip()
    tone = (data.get("tone") or "Academic").strip()

    if not title or not summary:
        return jsonify({"error": "Please enter both an Essay Title and a short Summary."}), 400

    initial_state: EssayState = {
        "title": title,
        "summary": summary,
        "tone": tone,
        "outline": "",
        "draft": "",
        "final_essay": "",
        "critique_notes": "",
        "step_metrics": {},
    }

    @stream_with_context
    def generate():
        t_start = time.perf_counter()
        accumulated: dict = dict(initial_state)

        yield _sse("workflow_start", {"title": title, "tone": tone})
        yield _sse("node_start", {"node": "plan_outline", "step": 1})

        try:
            for chunk in essay_workflow.stream(initial_state, stream_mode="updates"):
                for node_name, updates in chunk.items():
                    if not isinstance(updates, dict):
                        continue
                    accumulated.update(updates)
                    metrics = (updates.get("step_metrics") or {}).get(node_name, {})

                    yield _sse(
                        "node_complete",
                        {
                            "node": node_name,
                            "step": metrics.get("step", NODE_ORDER.index(node_name) + 1),
                            "label": metrics.get("label", node_name),
                            "elapsed_ms": metrics.get("elapsed_ms", 0),
                            "words": metrics.get("words", 0),
                            "model": metrics.get("model", ""),
                            "outline": accumulated.get("outline", ""),
                            "draft": accumulated.get("draft", ""),
                            "final_essay": accumulated.get("final_essay", ""),
                            "critique_notes": accumulated.get("critique_notes", ""),
                        },
                    )

                    nxt = NEXT_NODE.get(node_name)
                    if nxt:
                        yield _sse(
                            "node_start",
                            {"node": nxt, "step": NODE_ORDER.index(nxt) + 1},
                        )

            total_ms = round((time.perf_counter() - t_start) * 1000, 1)
            yield _sse(
                "workflow_done",
                {
                    "total_ms": total_ms,
                    "state": accumulated,
                },
            )
        except Exception as exc:  # noqa: BLE001
            yield _sse("workflow_error", {"error": str(exc)})

    return Response(
        generate(),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5090"))
    url = f"http://127.0.0.1:{port}"
    print(f"QuillGraph Studio (LangGraph 3-Step Essay Workflow) running at {url}")
    if os.environ.get("NO_BROWSER") != "1":
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    app.run(host="127.0.0.1", port=port, debug=False, threaded=True)
