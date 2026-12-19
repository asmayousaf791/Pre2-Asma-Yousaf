"""
Stage 2 (Retrieval & Generation):
Embed User Question -> Query Pinecone Top-K Relevant README Chunks ->
Augment Prompt -> Generate Grounded Answer via Google Gemini API.

Usage:
    python RAG_Pinecone/query_rag.py --question "What was the final RoBERTa test accuracy?"
    python RAG_Pinecone/query_rag.py   # Interactive Q&A loop
"""

import argparse
import json
import os
from pathlib import Path
from typing import Dict, List, Optional

import requests
from pinecone import Pinecone

from embedder import MiniLMEmbedder


BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"


def load_dotenv_local() -> None:
    for env_path in [BASE_DIR / ".env.local", BASE_DIR / ".env", BASE_DIR.parent / ".env"]:
        if not env_path.is_file():
            continue
        for raw in env_path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k and k not in os.environ and "enter_your_" not in v.lower():
                os.environ[k] = v


def retrieve_chunks(
    question: str,
    embedder: MiniLMEmbedder,
    index,
    namespace: str,
    top_k: int = 3,
) -> List[Dict]:
    """Embed the question and retrieve Top-K most similar chunks from Pinecone."""
    q_vec = embedder.encode([question])[0].tolist()
    res = index.query(
        vector=q_vec,
        top_k=top_k,
        namespace=namespace,
        include_metadata=True,
    )
    matches = []
    for m in res.get("matches", []):
        meta = m.get("metadata", {})
        matches.append(
            {
                "id": m.get("id"),
                "score": round(float(m.get("score", 0.0)), 4),
                "section": meta.get("section", "Unknown"),
                "text": meta.get("text", ""),
            }
        )
    return matches


def generate_answer_gemini(
    question: str,
    chunks: List[Dict],
    gemini_api_key: str,
    model_name: str = "gemini-flash-lite-latest",
    temperature: float = 0.1,
) -> str:
    """Generate a grounded, hallucination-free answer using ONLY the retrieved Pinecone chunks."""
    context = "\n\n---\n\n".join(
        f"[Chunk {i+1} | Section: {c['section']} | Score: {c['score']}]\n{c['text']}"
        for i, c in enumerate(chunks)
    )
    prompt = (
        "You are a helpful AI assistant answering questions strictly based on the provided README context "
        "from Asma Yousaf's News NLP Project. If the answer is not present in the context, clearly say so.\n\n"
        f"CONTEXT:\n{context}\n\n"
        f"QUESTION: {question}\n\n"
        "ANSWER (concise, accurate, cite key numbers from the context):"
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={gemini_api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temperature, "maxOutputTokens": 512},
    }
    resp = requests.post(url, json=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data["candidates"][0]["content"]["parts"][0]["text"].strip()


def answer_question(
    question: str,
    embedder: MiniLMEmbedder,
    index,
    cfg: Dict,
    gemini_api_key: Optional[str] = None,
) -> None:
    pc_cfg = cfg["pinecone"]
    llm_cfg = cfg["llm"]

    print(f"\n{'='*72}\nQUESTION: {question}\n{'='*72}")
    matches = retrieve_chunks(
        question, embedder, index, namespace=pc_cfg["namespace"], top_k=pc_cfg["top_k"]
    )

    print(f"\n[RETRIEVED TOP-{len(matches)} CHUNKS FROM PINECONE]")
    for i, m in enumerate(matches, 1):
        preview = m["text"].replace("\n", " ")[:180]
        print(f"  {i}. [{m['id']}] Cosine Score={m['score']:.4f} | Section: {m['section']}")
        print(f"     Preview: {preview}...")

    if gemini_api_key:
        print("\n[LLM GENERATED ANSWER (Google Gemini API)]")
        ans = generate_answer_gemini(
            question,
            matches,
            gemini_api_key=gemini_api_key,
            model_name=llm_cfg["model_name"],
            temperature=llm_cfg["temperature"],
        )
        print(ans)
    else:
        print("\n[INFO] GEMINI_API_KEY not set — showing retrieved Pinecone context only.")
        print("       Set GEMINI_API_KEY to enable full LLM answer generation.")


def main() -> None:
    load_dotenv_local()
    parser = argparse.ArgumentParser(description="Query README RAG Pipeline via Pinecone + Gemini")
    parser.add_argument("--question", "-q", type=str, default=None, help="Single question to ask")
    args = parser.parse_args()

    pc_key = os.environ.get("PINECONE_API_KEY", "").strip()
    if not pc_key:
        raise RuntimeError("PINECONE_API_KEY is not set!")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if gemini_key and "," in gemini_key:
        gemini_key = gemini_key.split(",")[0].strip()

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    embedder = MiniLMEmbedder(max_seq_length=cfg["embedding"]["max_seq_length"])
    pc = Pinecone(api_key=pc_key)
    index = pc.Index(cfg["pinecone"]["index_name"])

    if args.question:
        answer_question(args.question, embedder, index, cfg, gemini_key or None)
    else:
        print("Interactive README RAG Q&A (type 'exit' to quit)")
        while True:
            q = input("\nAsk a question about the project README: ").strip()
            if not q or q.lower() in ("exit", "quit"):
                break
            answer_question(q, embedder, index, cfg, gemini_key or None)


if __name__ == "__main__":
    main()
