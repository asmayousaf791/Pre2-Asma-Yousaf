# Universal Document RAG System with Pinecone & Google Gemini

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Pinecone](https://img.shields.io/badge/Vector%20DB-Pinecone%20Serverless-000000.svg)](https://www.pinecone.io/)
[![Embeddings](https://img.shields.io/badge/Embeddings-all--MiniLM--L6--v2%20(384--D)-10b981.svg)](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
[![LLM](https://img.shields.io/badge/LLM-Google%20Gemini%20API-4285F4.svg)](https://ai.google.dev/)
[![Flask UI](https://img.shields.io/badge/Web%20UI-Flask%20Live%20Upload-f59e0b.svg)](https://flask.palletsprojects.com/)

A production-ready **Retrieval-Augmented Generation (RAG)** system built on **Pinecone Serverless Vector Database**, offline **384-dimensional Sentence-BERT ONNX embeddings (`all-MiniLM-L6-v2`)**, and **Google Gemini API**. It supports both **README/Markdown knowledge indexing** (43 structured chunks from our News NLP project) and **dynamic live document upload (`.pdf`, `.html`, `.md`, `.txt`)** with isolated Pinecone namespaces and grounded source citations.

---

## 1. System Architecture (2-Phase RAG Pipeline)

```mermaid
flowchart LR
    subgraph P1 ["Phase 1: Offline Indexing (Runs Once Per Document)"]
        A["Load Document<br/>(PDF / HTML / MD / TXT)"] --> B["Section-Aware Chunking<br/>(650 chars · 120 overlap)"]
        B --> C["all-MiniLM-L6-v2<br/>(384-D ONNX · L2 Norm)"]
        C --> D[("Pinecone Serverless<br/>metric = cosine · namespaces")]
    end

    subgraph P2 ["Phase 2: Live Retrieval & Grounded Generation"]
        E["User Question"] --> F["Same 384-D Embedder"]
        F --> G["Pinecone Top-K Search<br/>(top_k = 5 · Cosine)"]
        D -.-> G
        G --> H["Google Gemini LLM<br/>(temp = 0.1 · Grounded Prompt)"]
        H --> I["Cited Answer +<br/>Source Chunk Scores"]
    end
```

---

## 2. Key Features

- **Universal File Ingestion:** Upload any `.pdf` (`pypdf`), `.html` (`BeautifulSoup4`), `.md`, or `.txt` file directly in the browser — automatically parsed, chunked, embedded, and upserted into its own dedicated Pinecone namespace.
- **Zero-Hallucination Grounded Generation:** Strict system prompt forces Google Gemini (`temperature = 0.1`) to answer **only** from retrieved Top-K Pinecone chunks, returning cosine similarity scores and exact section citations.
- **Offline Fast ONNX Embeddings:** Uses `sentence-transformers/all-MiniLM-L6-v2` (384-D, Attention-Mask-Weighted Mean Pooling + L2 Normalization) — fast, consistent, and zero embedding API cost.
- **Interactive Web App + Executed Notebook:** Includes both a clean Flask Chat UI (`rag_web_app.py`) and a fully executed Jupyter Notebook (`README_RAG_Pinecone.ipynb`) demonstrating ingestion, Top-K retrieval, and grounded Q&A.

---

## 3. Configuration & Hyperparameters (`config.json`)

| Parameter | Value | Purpose |
| :--- | :--- | :--- |
| `embedding_model` | `all-MiniLM-L6-v2` (`384-D`) | Compact, fast semantic encoder matching Pinecone index dimension (`384`). |
| `metric` | `cosine` | Measures semantic angle between L2-normalized document and query vectors. |
| `chunk_size` | `650` characters | Preserves complete paragraphs/tables without exceeding context focus. |
| `chunk_overlap` | `120` characters | Prevents important facts from being split across chunk boundaries. |
| `top_k` | `5` | Retrieves the 5 most semantically relevant chunks (tuned from `3 → 5` to improve recall on multi-table documents). |
| `temperature` | `0.1` | Low temperature ensures deterministic, factual, non-hallucinated answers. |
| `namespace` | Per-document (`readme-v1`, etc.) | Isolates uploaded documents cleanly inside a single Pinecone Serverless index. |

---

## 4. Project Structure

```text
Pinecone_Document_RAG_System/
├── README.md                  # Project documentation & architecture guide
├── config.json                # Vector DB, chunking, embedding & retrieval config
├── embedder.py                # 384-D ONNX all-MiniLM-L6-v2 encoder (Mean Pool + L2)
├── ingest.py                  # Section-aware chunker & Pinecone batch upserter (43 chunks)
├── ingest_summary.json        # Verified ingestion metadata & namespace stats
├── query_rag.py               # CLI Retrieval + Google Gemini grounded QA runner
├── rag_web_app.py             # Universal PDF/HTML/MD/TXT Upload RAG Web App (Port 5050)
├── README_RAG_Pinecone.ipynb  # Executed end-to-end RAG walkthrough notebook
├── templates/
│   └── rag_chat.html          # Interactive Document Upload & Cited QA interface
├── launch_rag_app.bat         # One-click Windows launcher
├── requirements.txt           # Python dependencies
└── .env.example               # API key template (no real secrets committed)
```

---

## 5. Setup & How to Run

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Configure API Keys
Copy `.env.example` to `.env.local` and add your keys:
```env
PINECONE_API_KEY=your_pinecone_api_key_here
GEMINI_API_KEY=your_google_gemini_api_key_here
```

### Step 3: Run Ingestion, CLI Query, or Live Web App
```bash
# 1. Index the knowledge document into Pinecone Serverless
python ingest.py

# 2. Ask a grounded question via CLI
python query_rag.py "What was the final RoBERTa test accuracy and why did DBSCAN fail?"

# 3. Launch the Universal Document Upload RAG Web App (http://127.0.0.1:5050)
python rag_web_app.py
```
