"""
Stage 1 (Indexing): Load README.md -> Markdown-Aware Overlapping Chunking ->
384-D MiniLM Embeddings -> Create Pinecone Serverless Index -> Upsert Vectors + Metadata.

Usage:
    set PINECONE_API_KEY=your_key_here
    python RAG_Pinecone/ingest.py
"""

import json
import os
import re
import time
from pathlib import Path
from typing import Dict, List

from pinecone import Pinecone, ServerlessSpec

from embedder import MiniLMEmbedder


BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"


def load_dotenv_local() -> None:
    """Load optional .env.local or project .env without overwriting active environment variables."""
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


def chunk_markdown(text: str, chunk_size: int = 650, overlap: int = 120) -> List[Dict]:
    """
    Markdown-aware overlapping chunker:
    Splits README.md by '## ' section headers first so each chunk retains its section context,
    then subdivides long sections with sliding character overlap.
    """
    sections = re.split(r"(?m)^(?=##\s+)", text)
    chunks: List[Dict] = []
    chunk_idx = 0

    for sec in sections:
        sec = sec.strip()
        if not sec:
            continue
        first_line = sec.splitlines()[0].strip()
        section_title = first_line.lstrip("#").strip() if first_line.startswith("#") else "Overview"

        if len(sec) <= chunk_size:
            chunks.append(
                {
                    "id": f"readme_chunk_{chunk_idx:03d}",
                    "section": section_title,
                    "text": sec,
                }
            )
            chunk_idx += 1
        else:
            start = 0
            while start < len(sec):
                end = min(len(sec), start + chunk_size)
                # Try breaking cleanly at a newline near the end
                if end < len(sec):
                    nl = sec.rfind("\n", start + int(chunk_size * 0.6), end)
                    if nl != -1:
                        end = nl
                piece = sec[start:end].strip()
                if piece:
                    prefixed = (
                        piece
                        if piece.startswith("#")
                        else f"[Section: {section_title}]\n{piece}"
                    )
                    chunks.append(
                        {
                            "id": f"readme_chunk_{chunk_idx:03d}",
                            "section": section_title,
                            "text": prefixed,
                        }
                    )
                    chunk_idx += 1
                if end >= len(sec):
                    break
                start = max(end - overlap, start + 1)

    return chunks


def main() -> None:
    load_dotenv_local()
    api_key = os.environ.get("PINECONE_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "PINECONE_API_KEY is not set! Set it in your environment or RAG_Pinecone/.env.local."
        )

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    doc_path = (BASE_DIR / cfg["source_document"]).resolve()
    print(f"[1/4] Reading document: {doc_path}")
    raw_text = doc_path.read_text(encoding="utf-8")

    chunks = chunk_markdown(
        raw_text,
        chunk_size=cfg["chunking"]["chunk_size_chars"],
        overlap=cfg["chunking"]["chunk_overlap_chars"],
    )
    print(f"[2/4] Created {len(chunks)} Markdown-aware overlapping chunks.")

    print("[3/4] Generating 384-D semantic embeddings (all-MiniLM-L6-v2 ONNX)...")
    embedder = MiniLMEmbedder(max_seq_length=cfg["embedding"]["max_seq_length"])
    vectors = embedder.encode([c["text"] for c in chunks])
    print(f"      Embedding matrix shape: {vectors.shape} (L2-normalized)")

    pc_cfg = cfg["pinecone"]
    index_name = pc_cfg["index_name"]
    namespace = pc_cfg["namespace"]

    print(f"[4/4] Connecting to Pinecone & ensuring index '{index_name}' exists...")
    pc = Pinecone(api_key=api_key)
    existing = [idx["name"] for idx in pc.list_indexes()]
    if index_name not in existing:
        print(f"      Creating serverless index '{index_name}' (dim={pc_cfg['dimension']}, metric={pc_cfg['metric']})...")
        pc.create_index(
            name=index_name,
            dimension=pc_cfg["dimension"],
            metric=pc_cfg["metric"],
            spec=ServerlessSpec(cloud=pc_cfg["cloud"], region=pc_cfg["region"]),
        )
        # Wait until index is ready
        while not pc.describe_index(index_name).status["ready"]:
            print("      Waiting for Pinecone index to initialize...")
            time.sleep(2)
    else:
        print(f"      Index '{index_name}' already exists.")

    index = pc.Index(index_name)

    upsert_payload = []
    for chunk, vec in zip(chunks, vectors):
        upsert_payload.append(
            {
                "id": chunk["id"],
                "values": vec.tolist(),
                "metadata": {
                    "section": chunk["section"],
                    "source": "README.md",
                    "text": chunk["text"],
                },
            }
        )

    index.upsert(vectors=upsert_payload, namespace=namespace)
    time.sleep(2)  # Allow serverless index stats to reflect upsert
    stats = index.describe_index_stats()
    print(f"[DONE] Upserted {len(upsert_payload)} chunks into '{index_name}' (namespace='{namespace}').")
    print(f"       Pinecone Index Total Vectors: {stats.get('total_vector_count')}")

    # Save local manifest of indexed chunks for quick inspection
    summary_out = {
        "index_name": index_name,
        "namespace": namespace,
        "source_document": str(doc_path),
        "total_chunks_indexed": len(chunks),
        "embedding_model": cfg["embedding"]["model_name"],
        "embedding_dim": cfg["embedding"]["dimension"],
        "metric": pc_cfg["metric"],
        "sample_sections": sorted(list({c["section"] for c in chunks})),
    }
    (BASE_DIR / "ingest_summary.json").write_text(json.dumps(summary_out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
