"""
Universal Document RAG Chat Web App (PDF, HTML, Markdown, TXT -> Pinecone Vector DB + Gemini API)
Runs on http://127.0.0.1:5050
Author: Asma Yousaf
"""

import io
import json
import os
import re
import time
import webbrowser
from pathlib import Path
from threading import Timer
from typing import Dict, List

from bs4 import BeautifulSoup
from flask import Flask, jsonify, render_template, request
from pinecone import Pinecone
from pypdf import PdfReader

from embedder import MiniLMEmbedder
from ingest import chunk_markdown, load_dotenv_local
from query_rag import generate_answer_gemini, retrieve_chunks


BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"

load_dotenv_local()
cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

pc_key = os.environ.get("PINECONE_API_KEY", "").strip()
if not pc_key:
    raise RuntimeError("PINECONE_API_KEY not found in environment or RAG_Pinecone/.env.local")

gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
if gemini_key and "," in gemini_key:
    gemini_key = gemini_key.split(",")[0].strip()

print("[INFO] Loading local 384-D MiniLM embedder & connecting to Pinecone...")
embedder = MiniLMEmbedder(max_seq_length=cfg["embedding"]["max_seq_length"])
pc = Pinecone(api_key=pc_key)
index = pc.Index(cfg["pinecone"]["index_name"])

# In-memory registry of active documents -> chunks (each stored in its own Pinecone namespace)
DOC_REGISTRY: Dict[str, Dict] = {}

readme_path = (BASE_DIR / cfg["source_document"]).resolve()
readme_chunks = chunk_markdown(
    readme_path.read_text(encoding="utf-8"),
    chunk_size=cfg["chunking"]["chunk_size_chars"],
    overlap=cfg["chunking"]["chunk_overlap_chars"],
)
DEFAULT_NS = cfg["pinecone"]["namespace"]
DOC_REGISTRY[DEFAULT_NS] = {
    "namespace": DEFAULT_NS,
    "filename": "README.md (Project Default)",
    "file_type": "markdown",
    "chunks": readme_chunks,
}


def extract_text_from_upload(filename: str, raw_bytes: bytes) -> str:
    """Extract clean text from PDF, HTML, Markdown, or TXT files."""
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        reader = PdfReader(io.BytesIO(raw_bytes))
        pages = []
        for idx, page in enumerate(reader.pages, 1):
            txt = (page.extract_text() or "").strip()
            if txt:
                pages.append(f"## Page {idx}\n{txt}")
        return "\n\n".join(pages)
    elif ext in (".html", ".htm"):
        soup = BeautifulSoup(raw_bytes, "lxml")
        for tag in soup(["script", "style", "noscript", "svg"]):
            tag.decompose()
        # Preserve headings as markdown headers for smarter chunking
        for h in soup.find_all(["h1", "h2", "h3"]):
            h.insert_before("\n## ")
            h.insert_after("\n")
        text = soup.get_text(separator="\n")
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()
    else:
        return raw_bytes.decode("utf-8", errors="replace").strip()


def make_namespace(filename: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", Path(filename).stem.lower()).strip("-")[:32]
    return f"doc-{slug or 'upload'}"


app = Flask(__name__, template_folder=str(BASE_DIR / "templates"))
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024  # 25 MB max upload


@app.route("/")
def home():
    return render_template(
        "rag_chat.html",
        index_name=cfg["pinecone"]["index_name"],
        default_namespace=DEFAULT_NS,
        top_k=cfg["pinecone"]["top_k"],
    )


@app.route("/api/documents", methods=["GET"])
def list_documents():
    docs = [
        {
            "namespace": ns,
            "filename": info["filename"],
            "file_type": info["file_type"],
            "chunk_count": len(info["chunks"]),
        }
        for ns, info in DOC_REGISTRY.items()
    ]
    return jsonify({"documents": docs})


@app.route("/api/chunks", methods=["GET"])
def get_chunks():
    ns = request.args.get("namespace", DEFAULT_NS)
    doc = DOC_REGISTRY.get(ns) or DOC_REGISTRY[DEFAULT_NS]
    return jsonify(
        {
            "namespace": doc["namespace"],
            "filename": doc["filename"],
            "total": len(doc["chunks"]),
            "chunks": doc["chunks"],
        }
    )


@app.route("/api/upload", methods=["POST"])
def upload_document():
    if "file" not in request.files:
        return jsonify({"error": "No file provided."}), 400
    f = request.files["file"]
    if not f or not f.filename:
        return jsonify({"error": "Empty filename."}), 400

    filename = f.filename
    ext = Path(filename).suffix.lower()
    if ext not in (".pdf", ".html", ".htm", ".md", ".txt"):
        return jsonify({"error": "Supported formats: .pdf, .html, .htm, .md, .txt"}), 400

    t0 = time.perf_counter()
    raw_bytes = f.read()
    extracted = extract_text_from_upload(filename, raw_bytes)
    if not extracted or len(extracted) < 20:
        return jsonify({"error": "Could not extract readable text from this file."}), 400

    chunks = chunk_markdown(
        extracted,
        chunk_size=cfg["chunking"]["chunk_size_chars"],
        overlap=cfg["chunking"]["chunk_overlap_chars"],
    )
    namespace = make_namespace(filename)
    for i, c in enumerate(chunks):
        c["id"] = f"{namespace}_chunk_{i:03d}"

    # Embed all chunks with offline MiniLM ONNX (384-D, L2-normalized)
    vectors = embedder.encode([c["text"] for c in chunks])

    # Clear old vectors in same namespace if re-uploading same file, then upsert in batches of 100
    try:
        index.delete(delete_all=True, namespace=namespace)
    except Exception:
        pass

    payload = [
        {
            "id": c["id"],
            "values": vec.tolist(),
            "metadata": {
                "section": c["section"],
                "source": filename,
                "text": c["text"],
            },
        }
        for c, vec in zip(chunks, vectors)
    ]
    for start in range(0, len(payload), 100):
        index.upsert(vectors=payload[start : start + 100], namespace=namespace)

    # Brief wait so Pinecone serverless immediately serves fresh vectors
    time.sleep(1.5)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

    DOC_REGISTRY[namespace] = {
        "namespace": namespace,
        "filename": filename,
        "file_type": ext.lstrip("."),
        "chunks": chunks,
    }

    return jsonify(
        {
            "status": "indexed",
            "namespace": namespace,
            "filename": filename,
            "total_chars": len(extracted),
            "chunk_count": len(chunks),
            "elapsed_ms": elapsed_ms,
        }
    )


@app.route("/api/ask", methods=["POST"])
def ask():
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    namespace = (data.get("namespace") or DEFAULT_NS).strip()
    top_k = int(data.get("top_k", cfg["pinecone"]["top_k"]))
    if not question:
        return jsonify({"error": "Please enter a question."}), 400

    t0 = time.perf_counter()
    matches = retrieve_chunks(
        question,
        embedder,
        index,
        namespace=namespace,
        top_k=top_k,
    )
    retrieval_ms = round((time.perf_counter() - t0) * 1000, 1)

    gen_ms = 0.0
    if gemini_key:
        t1 = time.perf_counter()
        try:
            answer = generate_answer_gemini(
                question,
                matches,
                gemini_api_key=gemini_key,
                model_name=cfg["llm"]["model_name"],
                temperature=cfg["llm"]["temperature"],
            )
        except Exception as exc:
            answer = f"[Gemini API error: {exc}] — Showing retrieved Pinecone chunks below."
        gen_ms = round((time.perf_counter() - t1) * 1000, 1)
    else:
        answer = "GEMINI_API_KEY is not set — showing retrieved Pinecone chunks below."

    return jsonify(
        {
            "question": question,
            "namespace": namespace,
            "answer": answer,
            "chunks": matches,
            "retrieval_ms": retrieval_ms,
            "generation_ms": gen_ms,
        }
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5050))
    no_browser = os.environ.get("NO_BROWSER", "0") == "1"
    url = f"http://127.0.0.1:{port}"
    print(f"[INFO] Universal Document RAG Chat UI running at {url}")
    if not no_browser:
        Timer(1.2, lambda: webbrowser.open(url)).start()
    app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False)
