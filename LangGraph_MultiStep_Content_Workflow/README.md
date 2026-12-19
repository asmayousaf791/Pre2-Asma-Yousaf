# QuillGraph Studio — LangGraph 3-Step Stateful Content Generation Workflow

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph%20StateGraph-0b5d47.svg)](https://www.langchain.com/langgraph)
[![Google Gemini](https://img.shields.io/badge/LLM-Google%20Gemini%20(3--Model%20Fallback)-4285F4.svg)](https://ai.google.dev/)
[![Streaming](https://img.shields.io/badge/Streaming-Real--Time%20SSE-c68b2c.svg)](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events)
[![Web UI](https://img.shields.io/badge/UI-QuillGraph%20Studio%20(Port%205090)-107a5c.svg)](https://flask.palletsprojects.com/)

A stateful, multi-step **LangGraph `StateGraph`** workflow that transforms a user's **Title** and short **Summary** into a publication-ready, long-form article through **3 specialized sequential nodes** — **Outline & Thesis Planner → Full Content Drafter → Senior Editorial Polisher** — streamed live to an animated editorial web studio (**QuillGraph Studio**) via Server-Sent Events (SSE).

---

## 1. LangGraph Workflow Architecture (`StateGraph`)

Instead of relying on a single generic LLM call, **LangGraph** breaks content generation into 3 focused reasoning stages that read from and update a shared strongly-typed `EssayState` (`TypedDict`):

```mermaid
flowchart LR
    S(["START<br/>(title, summary, tone)"]) --> N1["Node 1: plan_outline<br/>Thesis Statement +<br/>3-Section Blueprint<br/>(temp = 0.35)"]
    N1 --> N2["Node 2: write_draft<br/>Full Multi-Paragraph<br/>First Draft<br/>(temp = 0.55)"]
    N2 --> N3["Node 3: polish_essay<br/>Editorial Refinement +<br/>3 Critique Notes<br/>(temp = 0.30)"]
    N3 --> E(["END<br/>Publication-Ready Output<br/>+ Per-Node Metrics"])
```

---

## 2. Shared State Schema & Node Breakdown

| Node / Step | Reads From `State` | Writes To `State` | Temperature | Verified Live Benchmark |
| :--- | :--- | :--- | :---: | :--- |
| **Step 1: `plan_outline`** | `title`, `summary`, `tone` | `outline`, `step_metrics` | `0.35` | `~307 words` in `7.9s` |
| **Step 2: `write_draft`** | `title`, `summary`, `tone`, `outline` | `draft`, `step_metrics` | `0.55` | `~648 words` in `4.6s` |
| **Step 3: `polish_essay`** | `title`, `summary`, `tone`, `draft` | `final_essay`, `critique_notes`, `step_metrics` | `0.30` | `~649 words` in `7.5s` |

---

## 3. Key Features

- **True LangGraph Streaming (`stream_mode="updates"`):** The Flask backend streams every node transition live over **Server-Sent Events (SSE)** so the browser animates each node (`Queued → Running → ✓ Done`) and displays word counts & latency in real time.
- **QuillGraph Studio Animated Editorial UI:** Forest-emerald & parchment studio design featuring:
  - Live animated **`START → 3 Nodes → END`** pipeline visualizer with flowing gradient edges.
  - 4 writing tone presets (`Academic`, `Persuasive`, `Journalistic`, `Storytelling`) + 3 one-click demo topics.
  - 4 interactive reader tabs: **Final Polished Output** (with Editorial Improvement Notes + Copy & `.md` Download), **Step 1 Outline**, **Step 2 Draft**, and **Live Graph State & Auto-Generated Mermaid Topology** (`essay_workflow.get_graph().draw_mermaid()`).
- **Resilient 3-Model Gemini Fallback Pool:** Automatically falls back across `gemini-flash-lite-latest` → `gemini-3.5-flash-lite` → `gemini-3.1-flash-lite` on transient `503`/`429`/`404` errors.

---

## 4. Project Structure

```text
LangGraph_MultiStep_Content_Workflow/
├── README.md                  # Architecture, StateGraph breakdown & setup guide
├── essay_graph.py             # Core LangGraph StateGraph (State, 3 Nodes, Edges, CLI test)
├── app.py                     # Flask SSE streaming backend (Port 5090)
├── templates/
│   └── studio.html            # QuillGraph Studio animated Web UI
├── launch_studio.bat          # One-click Windows launcher
├── requirements.txt           # Python dependencies
└── .env.example               # API key template (no real secrets committed)
```

---

## 5. Setup & How to Run

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Configure Gemini API Key
Copy `.env.example` to `.env.local` and set your key:
```env
GEMINI_API_KEY=your_google_gemini_api_key_here
```

### Step 3: Run CLI Verification or Launch QuillGraph Studio
```bash
# Option A: Run end-to-end LangGraph CLI test (prints Mermaid graph + step metrics)
python essay_graph.py

# Option B: Launch the Animated Web Studio (http://127.0.0.1:5090)
python app.py
```
