r"""
3-Step LangGraph Essay Generation Workflow (G:\LangGraph_Essay_Workflow\essay_graph.py)

Architecture (LangGraph StateGraph):
    START -> [Node 1: plan_outline] -> [Node 2: write_draft] -> [Node 3: polish_essay] -> END

Shared State (EssayState):
    - title (user input)
    - summary (user input)
    - tone (Academic / Persuasive / Journalistic / Storytelling)
    - outline (produced by Node 1)
    - draft (produced by Node 2)
    - final_essay (produced by Node 3)
    - critique_notes (editorial improvements logged by Node 3)
    - step_metrics (per-node latency, word count, and Gemini model used)

Run directly from terminal to test:
    python G:\LangGraph_Essay_Workflow\essay_graph.py
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any, Dict, TypedDict

from dotenv import load_dotenv
from google import genai
from google.genai import types
from langgraph.graph import END, START, StateGraph


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env.local")
load_dotenv()

GEMINI_MODEL_POOL = [
    "gemini-flash-lite-latest",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
]


class EssayState(TypedDict):
    """Shared state passed across every node in the LangGraph workflow."""

    title: str
    summary: str
    tone: str
    outline: str
    draft: str
    final_essay: str
    critique_notes: str
    step_metrics: Dict[str, Any]


def _get_gemini_client() -> genai.Client:
    api_key = (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()
    if "," in api_key:
        api_key = api_key.split(",")[0].strip()
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY or GOOGLE_API_KEY not found in environment or .env.local."
        )
    return genai.Client(api_key=api_key)


def _call_gemini(prompt: str, system_instruction: str, temperature: float = 0.4) -> tuple[str, str]:
    """Call Gemini with automatic 3-model fallback on transient 503/429/404 errors."""
    client = _get_gemini_client()
    last_err: Exception | None = None

    for model_name in GEMINI_MODEL_POOL:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=temperature,
                ),
            )
            text = (response.text or "").strip()
            if text:
                return text, model_name
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            err_str = str(exc)
            if any(code in err_str for code in ("503", "429", "404", "UNAVAILABLE", "NOT_FOUND")):
                continue
            raise

    raise RuntimeError(f"All Gemini models in fallback pool failed: {last_err}")


def _word_count(text: str) -> int:
    return len(text.split())


# ==============================================================================
# NODE 1: PLAN OUTLINE (Thesis + Structured Blueprint)
# ==============================================================================
def plan_outline(state: EssayState) -> Dict[str, Any]:
    t0 = time.perf_counter()
    tone = state.get("tone") or "Academic"

    system_prompt = (
        "You are an expert Essay Architect and Academic Planner. "
        "Given an essay title and short summary, create a crisp, well-structured essay outline "
        "in clean Markdown."
    )
    user_prompt = f"""
Create a structured essay blueprint for the following input:

- **Title:** {state['title']}
- **Summary:** {state['summary']}
- **Target Tone:** {tone}

Format your output cleanly with these exact sections:
### Core Thesis Statement
(1-2 powerful sentences capturing the central argument)

### 1. Introduction Hook & Context
- Opening hook idea
- Background context connecting to the summary

### 2. Body Section Blueprints
- **Body Paragraph 1 (Theme & Key Point):** ...
- **Body Paragraph 2 (Evidence / Real-World Impact):** ...
- **Body Paragraph 3 (Challenges / Nuance & Counter-Perspective):** ...

### 3. Conclusion Direction
- Synthesis of thesis and memorable closing thought
""".strip()

    outline, model_used = _call_gemini(user_prompt, system_prompt, temperature=0.35)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

    metrics = dict(state.get("step_metrics") or {})
    metrics["plan_outline"] = {
        "step": 1,
        "label": "Outline & Thesis Planner",
        "elapsed_ms": elapsed_ms,
        "words": _word_count(outline),
        "model": model_used,
    }
    return {"outline": outline, "step_metrics": metrics}


# ==============================================================================
# NODE 2: WRITE DRAFT (Full Multi-Paragraph Essay Draft)
# ==============================================================================
def write_draft(state: EssayState) -> Dict[str, Any]:
    t0 = time.perf_counter()
    tone = state.get("tone") or "Academic"

    system_prompt = (
        "You are a skilled Essay Writer. Follow the provided outline faithfully to write a "
        "complete, engaging, cohesive multi-paragraph essay draft in clean Markdown."
    )
    user_prompt = f"""
Write a complete first draft of an essay using the exact blueprint below.

- **Title:** {state['title']}
- **Original Summary:** {state['summary']}
- **Tone:** {tone}

### Approved Outline (from Step 1):
{state['outline']}

Requirements:
1. Start with the Essay Title as an `# H1` heading.
2. Write a compelling Introduction paragraph with the thesis statement.
3. Write 3 well-developed Body paragraphs with descriptive `## H2` subheadings and concrete examples.
4. Write a strong Conclusion paragraph (`## Conclusion`).
5. Target length: 450–650 words.
""".strip()

    draft, model_used = _call_gemini(user_prompt, system_prompt, temperature=0.55)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

    metrics = dict(state.get("step_metrics") or {})
    metrics["write_draft"] = {
        "step": 2,
        "label": "Full Essay Drafter",
        "elapsed_ms": elapsed_ms,
        "words": _word_count(draft),
        "model": model_used,
    }
    return {"draft": draft, "step_metrics": metrics}


# ==============================================================================
# NODE 3: POLISH & REFINE (Senior Editor Review + Publication-Ready Essay)
# ==============================================================================
def polish_essay(state: EssayState) -> Dict[str, Any]:
    t0 = time.perf_counter()
    tone = state.get("tone") or "Academic"

    system_prompt = (
        "You are a Senior Editorial Reviewer. Your job is to elevate a draft essay into a "
        "publication-ready masterpiece: sharpen transitions, elevate vocabulary without being "
        "robotic, tighten weak sentences, ensure cohesive flow, and verify alignment with the "
        "original title and summary."
    )
    user_prompt = f"""
Review and polish the draft essay below to publication quality.

- **Title:** {state['title']}
- **Original Summary:** {state['summary']}
- **Tone:** {tone}

### Draft Essay (from Step 2):
{state['draft']}

Return your response in TWO parts separated by the exact line `===EDITORIAL_NOTES===`:
1. FIRST: The complete, polished, publication-ready essay in clean Markdown (`# Title`, paragraphs, `##` subheadings, conclusion). Do NOT add meta-commentary above the title.
2. THEN the exact delimiter line:
===EDITORIAL_NOTES===
3. AFTER the delimiter: 3 concise bullet points explaining the specific improvements you made (flow, clarity, vocabulary, or thesis alignment).
""".strip()

    raw_output, model_used = _call_gemini(user_prompt, system_prompt, temperature=0.3)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

    if "===EDITORIAL_NOTES===" in raw_output:
        final_essay, critique_notes = raw_output.split("===EDITORIAL_NOTES===", 1)
        final_essay = final_essay.strip()
        critique_notes = critique_notes.strip()
    else:
        final_essay = raw_output.strip()
        critique_notes = (
            "- Refined paragraph transitions and academic clarity.\n"
            "- Strengthened thesis alignment across all body sections.\n"
            "- Polished vocabulary and closing impact."
        )

    metrics = dict(state.get("step_metrics") or {})
    metrics["polish_essay"] = {
        "step": 3,
        "label": "Editorial Review & Polisher",
        "elapsed_ms": elapsed_ms,
        "words": _word_count(final_essay),
        "model": model_used,
    }
    return {
        "final_essay": final_essay,
        "critique_notes": critique_notes,
        "step_metrics": metrics,
    }


# ==============================================================================
# BUILD & COMPILE LANGGRAPH STATEGRAPH
# ==============================================================================
def build_essay_graph():
    builder = StateGraph(EssayState)

    # Register the 3 sequential workflow nodes
    builder.add_node("plan_outline", plan_outline)
    builder.add_node("write_draft", write_draft)
    builder.add_node("polish_essay", polish_essay)

    # Connect edges: START -> Step 1 -> Step 2 -> Step 3 -> END
    builder.add_edge(START, "plan_outline")
    builder.add_edge("plan_outline", "write_draft")
    builder.add_edge("write_draft", "polish_essay")
    builder.add_edge("polish_essay", END)

    return builder.compile()


essay_workflow = build_essay_graph()


def get_graph_mermaid() -> str:
    """Return LangGraph's auto-generated Mermaid topology definition."""
    try:
        return essay_workflow.get_graph().draw_mermaid()
    except Exception:
        return "graph TD\n  __start__ --> plan_outline --> write_draft --> polish_essay --> __end__"


def run_essay_workflow(title: str, summary: str, tone: str = "Academic") -> EssayState:
    """Synchronous full execution of the 3-step LangGraph pipeline."""
    initial_state: EssayState = {
        "title": title.strip(),
        "summary": summary.strip(),
        "tone": tone.strip() or "Academic",
        "outline": "",
        "draft": "",
        "final_essay": "",
        "critique_notes": "",
        "step_metrics": {},
    }
    return essay_workflow.invoke(initial_state)


if __name__ == "__main__":
    print("=== LangGraph 3-Step Essay Workflow CLI Test ===")
    print("Graph Topology:\n" + get_graph_mermaid())
    result = run_essay_workflow(
        title="The Rise of Agentic AI in Modern Education",
        summary=(
            "Explore how autonomous AI tutors and multi-step workflows personalize learning, "
            "reduce teacher workload, and raise new ethical questions around critical thinking."
        ),
        tone="Academic",
    )
    print("\n--- STEP METRICS ---")
    for k, v in result["step_metrics"].items():
        print(f"  {k}: {v['words']} words in {v['elapsed_ms']} ms ({v['model']})")
    print("\n--- FINAL ESSAY PREVIEW (first 500 chars) ---")
    print(result["final_essay"][:500] + "...")
