# AI / ML & Generative AI Pre-Internship Portfolio — Asma Yousaf

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![NLP & Transformers](https://img.shields.io/badge/NLP-RoBERTa%2096.40%25%20Acc-10b981.svg)](./News_Scraping_NLP_Project)
[![RAG](https://img.shields.io/badge/RAG-Pinecone%20%2B%20MiniLM-000000.svg)](./Pinecone_Document_RAG_System)
[![AI Agents & MCP](https://img.shields.io/badge/Agents-LlamaIndex%20%2B%20MCP%20v2-7c3aed.svg)](./LlamaIndex_MCP_AI_Agent)
[![LangGraph](https://img.shields.io/badge/Workflows-LangGraph%20StateGraph-0b5d47.svg)](./LangGraph_MultiStep_Content_Workflow)

Welcome to my **AI / Machine Learning & Generative AI Pre-Internship Repository** at **LimeoX**. This repository showcases **4 end-to-end production AI/ML & GenAI projects** (covering Classical NLP/Transformers, Vector DB RAG, Autonomous Multi-Tool AI Agents with Official MCP Servers, and Stateful LangGraph Workflows) alongside **11 foundational ML/DL tasks**.

---

## Major AI / ML & GenAI Projects

| # | Project Folder | Core Technology Stack | Key Highlights & Verified Outcomes |
| :---: | :--- | :--- | :--- |
| **1** | [**`News_Scraping_NLP_Project/`**](./News_Scraping_NLP_Project) | Hybrid RSS/Selenium, **Google Gemini API**, **`all-MiniLM-L6-v2`** (384-D ONNX), **Spherical K-Means**, **PyTorch `roberta-base`** | End-to-end 9-stage NLP pipeline (`77,000 → 59,779` pure articles) with Data-Centric Outlier Audit achieving **`96.40%` Test Accuracy**, **`96.34%` Macro-F1**, and **`99.67%` ROC-AUC**. |
| **2** | [**`Pinecone_Document_RAG_System/`**](./Pinecone_Document_RAG_System) | **Pinecone Serverless**, **`all-MiniLM-L6-v2`** (384-D ONNX), **Google Gemini API**, `pypdf`, `BS4`, Flask UI & Notebook | Universal Document RAG supporting dynamic **PDF / HTML / MD / TXT** uploads with per-file Pinecone namespaces, Cosine Top-K (`k=5`) retrieval, and zero-hallucination cited answers. |
| **3** | [**`LlamaIndex_MCP_AI_Agent/`**](./LlamaIndex_MCP_AI_Agent) | **LlamaIndex `FunctionAgent`**, **Official `mcp` v2 (`stdio`)**, **Google Drive/Docs OAuth 2.0 MCP**, **Firecrawl v2 MCP**, SQLite, Yahoo Finance, Flask | **CampusPulse AI** — Autonomous 11-tool AI Agent chaining SQLite DB CRUD, live web/stock APIs, **Firecrawl scraping MCP**, and **real Google Doc creation MCP** with live tool traces. |
| **4** | [**`LangGraph_MultiStep_Content_Workflow/`**](./LangGraph_MultiStep_Content_Workflow) | **LangGraph `StateGraph`**, **Google Gemini API** (3-Model Fallback), **Real-Time SSE Streaming**, Animated Flask UI | **QuillGraph Studio** — Stateful 3-node workflow (`START → plan_outline → write_draft → polish_essay → END`) with live animated node execution, editorial notes, and Mermaid topology inspector. |

---

## Pre-Internship Foundational Tasks (`Task1` – `Task_11`)

| Task Folder | Focus Area |
| :--- | :--- |
| [`Task1/`](./Task1) – [`Task_5/`](./Task_5) | Python foundations, data preprocessing, exploratory data analysis, and core supervised ML pipelines. |
| [`Task_6/`](./Task_6) – [`Task_11/`](./Task_11) | Model evaluation, AutoML & unsupervised clustering experiments, deep learning foundations, and applied NLP exercises. |

---

## Security & Reproducibility Practices

- **Zero Secrets Committed:** All API keys (`.env.local`), OAuth credentials (`credentials.json`, `token.json`), and local temporary databases are strictly excluded via `.gitignore`. Every project provides a clean `.env.example` template and `requirements.txt`.
- **Modular & Documented:** Every project folder contains its own dedicated `README.md` with architecture diagrams, configuration tables, and step-by-step run instructions.

---

*Maintained by **Asma Yousaf** · AI / ML & GenAI Pre-Internship Portfolio*
