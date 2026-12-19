<p align="center">
  <img src="assets/portfolio_hero_banner.svg" alt="Asma Yousaf AI/ML & GenAI Portfolio Banner" width="100%" />
</p>

<p align="center">
  <a href="#-major-ai--ml--genai-projects"><strong>🚀 Major Projects</strong></a> ·
  <a href="#-interactive-project-deep-dives-click-to-expand"><strong>🔍 Interactive Deep-Dives</strong></a> ·
  <a href="#-technology-stack"><strong>🛠️ Tech Stack</strong></a> ·
  <a href="#-pre-internship-foundational-tasks-task_01--task_15"><strong>📚 15 Tasks</strong></a> ·
  <a href="#-security--engineering-standards"><strong>🔒 Security</strong></a>
</p>

---

## 👋 About This Portfolio

Welcome to my **AI / Machine Learning & Generative AI Pre-Internship Portfolio** at **LimeoX**. This repository brings together **4 end-to-end production AI/ML & GenAI systems** — spanning **Large-Scale NLP & Transformer Fine-Tuning**, **Pinecone Serverless RAG**, **Autonomous Multi-Tool AI Agents with Official MCP v2 Servers**, and **Stateful LangGraph Workflows** — alongside **15 foundational ML, RL, DL & Computer Vision tasks**.

---

## 🚀 Major AI / ML & GenAI Projects

| # | Project | Focus Area | Verified Outcome | Explore |
| :---: | :--- | :--- | :--- | :---: |
| **1** | **News Scraping & Transformer NLP Pipeline** | Scraping · Clustering · RoBERTa | **`96.40%` Test Acc** · `96.34%` Macro-F1 · `99.67%` ROC-AUC (`77K → 59.7K`) | [**Open Project →**](./News_Scraping_NLP_Project) |
| **2** | **Pinecone Universal Document RAG** | Vector DB · Embeddings · Grounded QA | Live **PDF / HTML / MD / TXT** Upload · `384-D` ONNX · `top_k=5` Cited QA | [**Open Project →**](./Pinecone_Document_RAG_System) |
| **3** | **CampusPulse AI (LlamaIndex + MCP v2)** | Autonomous Agents · Official MCP | **11 Live Tools** · Google Drive/Docs MCP + Firecrawl v2 MCP · `149s → 8.2s` fix | [**Open Project →**](./LlamaIndex_MCP_AI_Agent) |
| **4** | **QuillGraph Studio (LangGraph Workflow)** | Stateful Graph · Live SSE UI | **3-Node `StateGraph`** (`Outline → Draft → Polish`) + Real-Time Animated Studio | [**Open Project →**](./LangGraph_MultiStep_Content_Workflow) |

---

## 🔍 Interactive Project Deep-Dives *(Click to Expand)*

<details>
<summary><strong>📰 1. News_Scraping_NLP_Project — 77,000 Articles → 96.40% RoBERTa Classifier</strong></summary>
<br/>

- **End-to-End 9-Stage Pipeline:** Hybrid RSS/`requests`/Selenium Scraping (`77,000`) → 3-Level Deduplication (`72,493`) → 100% Pure Gemini API Summarization (avg `2.95` sentences) → Named Entities + `all-MiniLM-L6-v2` 384-D ONNX Embeddings → Spherical K-Means (`K=7`, `0%` noise vs DBSCAN `94%+` noise) → Gemini Labeling → Data-Centric Outlier Audit (`59,779` pure rows, `2.11:1` balance) → `roberta-base` Fine-Tuning (`6` epochs, `label_smoothing=0.05`).
- **Key Engineering Story:** Diagnosed `Cluster 0 (Music)` 55% boundary noise, rescued `3,618` valid articles (`1,100` Sports), removed `12,714` OOD outliers, and jumped Test Accuracy from **`93.66% → 96.40%`** (beating even a 4-model ensemble!).
- 👉 [**View Full README, Plots & Code →**](./News_Scraping_NLP_Project)

</details>

<details>
<summary><strong>📚 2. Pinecone_Document_RAG_System — Universal PDF / HTML / MD / TXT Grounded QA</strong></summary>
<br/>

- **2-Phase Architecture:** Section-aware chunking (`650` chars, `120` overlap) → Offline `all-MiniLM-L6-v2` (384-D ONNX, L2-normalized) → **Pinecone Serverless** (`cosine`, per-file namespaces) → Top-5 Retrieval + **Google Gemini (`temp=0.1`)** grounded answers with similarity scores.
- **Includes:** Live Universal Document Upload Flask Web UI + Executed Jupyter Notebook (`README_RAG_Pinecone.ipynb`) + Animated Architecture Diagram.
- 👉 [**View Full README, Animated Diagram & Code →**](./Pinecone_Document_RAG_System)

</details>

<details>
<summary><strong>🤖 3. LlamaIndex_MCP_AI_Agent — 2-Phase Autonomous Agent + Dual Official MCP v2 Servers</strong></summary>
<br/>

- **Phase 1 (Local Tool-Calling Agent):** `LlamaIndex FunctionAgent` + Google Gemini (`temp=0.0`, 3-model fallback) orchestrating 6 local tools (SQLite Student DB CRUD, `ddgs` Web Search, Yahoo Finance `get_stock_price`).
- **Phase 2 (Official MCP v2 Upgrade):** Connected **Google Drive & Docs MCP** (OAuth 2.0) and **Firecrawl v2 Scraper MCP** via `BasicMCPClient + McpToolSpec` over `stdio` JSON-RPC — enabling live **Firecrawl Scrape → Gemini Summary → Real Google Doc Creation** in a single prompt!
- 👉 [**View Full 2-Phase README, Animated Diagrams & Code →**](./LlamaIndex_MCP_AI_Agent)

</details>

<details>
<summary><strong>✨ 4. LangGraph_MultiStep_Content_Workflow — Stateful 3-Node Pipeline + QuillGraph Studio</strong></summary>
<br/>

- **Stateful Graph (`StateGraph`):** `START → plan_outline → write_draft → polish_essay → END` reading and updating a strongly-typed `EssayState` with per-node latency, word counts, and 3 editorial improvement notes.
- **Real-Time Animated UI:** Flask streams `stream_mode="updates"` live via Server-Sent Events (SSE) to **QuillGraph Studio**, animating every node transition and displaying LangGraph's auto-generated Mermaid topology.
- 👉 [**View Full README, Animated Diagram & Code →**](./LangGraph_MultiStep_Content_Workflow)

</details>

---

## 🛠️ Technology Stack

<p align="left">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/PyTorch-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white" />
  <img src="https://img.shields.io/badge/HuggingFace-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black" />
  <img src="https://img.shields.io/badge/Google%20Gemini-4285F4?style=for-the-badge&logo=google&logoColor=white" />
  <img src="https://img.shields.io/badge/Pinecone-000000?style=for-the-badge&logo=pinecone&logoColor=white" />
  <img src="https://img.shields.io/badge/LlamaIndex-7C3AED?style=for-the-badge&logoColor=white" />
  <img src="https://img.shields.io/badge/LangGraph-0B5D47?style=for-the-badge&logoColor=white" />
  <img src="https://img.shields.io/badge/MCP%20v2%20Protocol-059669?style=for-the-badge&logoColor=white" />
  <img src="https://img.shields.io/badge/Scikit--Learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" />
  <img src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white" />
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" />
</p>

---

## 📚 Pre-Internship Foundational Tasks (`Task_01` – `Task_15`)

<details>
<summary><strong>Click to view all 15 Foundational ML, Unsupervised, RL, DL &amp; CNN Tasks</strong></summary>
<br/>

| Task | Folder Link | Core Topic |
| :---: | :--- | :--- |
| **01** | [`Task_01_News_Web_Scraping/`](./Task_01_News_Web_Scraping) | News Web Scraping (100K dataset collection & source summaries). |
| **02** | [`Task_02_PostgreSQL_Data_Ingestion/`](./Task_02_PostgreSQL_Data_Ingestion) | Automated PostgreSQL CSV data ingestion pipeline. |
| **03** | [`Task_03_Data_Preprocessing/`](./Task_03_Data_Preprocessing) | Text cleaning, normalization & preprocessing pipeline. |
| **04** | [`Task_04_Data_Validation_Quality/`](./Task_04_Data_Validation_Quality) | Data validation & quality engineering checks. |
| **05** | [`Task_05_Exploratory_Data_Analysis/`](./Task_05_Exploratory_Data_Analysis) | Exploratory Data Analysis (EDA) on 100K news articles. |
| **06** | [`Task_06_Feature_Engineering/`](./Task_06_Feature_Engineering) | TF-IDF & NLP feature engineering for classification. |
| **07** | [`Task_07_Logistic_Regression/`](./Task_07_Logistic_Regression) | Logistic Regression baseline classifier. |
| **08** | [`Task_08_KNN_DecisionTree_RandomForest/`](./Task_08_KNN_DecisionTree_RandomForest) | KNN, Decision Tree &amp; Random Forest classification models. |
| **09** | [`Task_09_SVM_LazyPredict_AutoGluon/`](./Task_09_SVM_LazyPredict_AutoGluon) | SVM, LazyPredict &amp; AutoGluon model benchmarking. |
| **10** | [`Task_10_SMOTE_Data_Augmentation/`](./Task_10_SMOTE_Data_Augmentation) | SMOTE data augmentation &amp; Before/After model comparison. |
| **11** | [`Task_11_AutoML_Benchmark_Suite/`](./Task_11_AutoML_Benchmark_Suite) | Full AutoML benchmark suite (PyCaret, FLAML, H2O, TPOT). |
| **12** | [`Task_12_Unsupervised_PCA_Clustering/`](./Task_12_Unsupervised_PCA_Clustering) | Unsupervised Learning — PCA, Hierarchical &amp; DBSCAN clustering. |
| **13** | [`Task_13_Reinforcement_Learning_QLearning/`](./Task_13_Reinforcement_Learning_QLearning) | Reinforcement Learning — Value-based Q-Learning recommendation agent. |
| **14** | [`Task_14_Deep_Learning_News_Classifier/`](./Task_14_Deep_Learning_News_Classifier) | Deep Learning — Multi-Layer Perceptron (ANN) news classifier. |
| **15** | [`Task_15_CNN_Image_Detection_Sobel/`](./Task_15_CNN_Image_Detection_Sobel) | Computer Vision / CNN — Sobel edge detection kernels &amp; stride. |

</details>

---

## 🔒 Security & Engineering Standards

- **Zero Secrets Committed:** All API keys (`.env.local`), OAuth credentials (`credentials.json`, `token.json`), local SQLite databases, and large model weights are strictly excluded via `.gitignore`.
- **100% Reproducible:** Every project includes its own dedicated `README.md`, animated architecture diagram, `requirements.txt`, and `.env.example` template.

---

<p align="center">
  <strong>Maintained by Asma Yousaf</strong> · AI / ML & Generative AI Pre-Internship Portfolio · <em>LimeoX</em>
</p>
