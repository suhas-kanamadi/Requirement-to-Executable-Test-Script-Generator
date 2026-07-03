# 🧪 GenAI Test Case Generator
### RAG + LLM based automatic test case generation from natural language requirements
**UE23CS342BA4 — Generative AI and Its Applications**

---

## What this project does

Takes a natural language software requirement like:
> "User should be able to login using valid credentials and see an error for invalid password."

And automatically generates **3 structured test cases** (positive, negative, edge case) using:
- **RAG pipeline** — retrieves relevant test patterns from a curated knowledge base, then feeds them to the LLM
- **Direct LLM pipeline** — sends the requirement directly to the LLM (used as baseline for comparison)

Then **evaluates and compares** both outputs using metrics: coverage, completeness, specificity, type diversity.

---

## Project Structure

```
testcase_generator/
├── app.py              ← Streamlit UI (main entry point)
├── rag_pipeline.py     ← Core RAG + LLM logic
├── evaluator.py        ← Evaluation metrics
├── knowledge_base.py   ← 50 curated test patterns (the RAG knowledge base)
├── kb_builder.py       ← Script to embed KB into ChromaDB (run ONCE)
├── requirements.txt    ← Python dependencies
├── README.md           ← This file
└── chroma_db/          ← Created automatically by kb_builder.py
```

---

## Setup Instructions (run these in order)

### Step 1 — Get a free Gemini API key
1. Go to: https://aistudio.google.com/app/apikey
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the key (starts with `AIza...`)

### Step 2 — Install dependencies
```bash
pip install -r requirements.txt
```

This installs:
- `google-generativeai` — Gemini API client
- `sentence-transformers` — for embedding requirements and knowledge base
- `chromadb` — local vector database
- `streamlit` — web UI
- `pandas` — for data display and export

> ⚠️ First run will download the `all-MiniLM-L6-v2` embedding model (~90MB). This is a one-time download.

### Step 3 — Build the knowledge base (run ONCE)
```bash
python kb_builder.py
```

This embeds all 50 test patterns into ChromaDB and saves them in a local `chroma_db/` folder.
You only need to run this once. If you add more patterns to `knowledge_base.py`, run it again.

Expected output:
```
===================================================
  Building Knowledge Base
===================================================
[1/3] Loading embedding model...
      Model loaded.
[2/3] Connecting to ChromaDB...
[3/3] Embedding 50 knowledge base entries...
  Done! 50 entries stored in './chroma_db/'
  You can now run: streamlit run app.py
===================================================
```

### Step 4 — Run the app
```bash
streamlit run app.py
```

Your browser will open at `http://localhost:8501`

---

## How to use the app

1. Paste your Gemini API key in the **sidebar** (left panel)
2. Type a requirement in the text box (or load a sample from the dropdown)
3. Click **"Generate Test Cases"**
4. View results in 4 tabs:
   - **RAG Test Cases** — your main output
   - **Direct LLM (Baseline)** — comparison output
   - **Evaluation & Comparison** — metrics table
   - **Export** — download as CSV or JSON

Enable **"Show debug info"** in the sidebar to see:
- Which patterns were retrieved from ChromaDB
- The full prompt sent to the LLM
- The raw text output before parsing

---

## Sample Requirements to test

| Feature | Requirement |
|---------|-------------|
| Login | "User should be able to login using valid credentials and should see an error message for invalid password." |
| Password reset | "User should be able to reset their password via a link sent to their email. The link should expire after 24 hours." |
| Search | "Users should be able to search for products using keywords. Results should appear within 3 seconds." |
| File upload | "Users should be able to upload profile pictures in JPG or PNG format with a maximum size of 5MB." |
| Registration | "New users should be able to register with a unique email and a password of at least 8 characters." |

---

## Evaluation Metrics Explained

| Metric | What it measures |
|--------|-----------------|
| **Requirement Coverage** | % of meaningful requirement keywords found in the generated test cases |
| **Completeness** | % of test case fields (ID, title, preconditions, steps, expected result) that are filled |
| **Specificity** | % of requirement keywords that appear in steps and expected results specifically |
| **Type Diversity** | Whether all 3 types (Positive, Negative, Edge Case) were generated |

---

## Troubleshooting

**"No test cases were parsed"**
→ The LLM returned output in an unexpected format. Enable "Show debug info" to see the raw output. Try again — LLM output can vary.

**"Module not found" errors**
→ Run `pip install -r requirements.txt` again.

**"Collection not found" error**
→ You haven't run `kb_builder.py` yet. Run: `python kb_builder.py`

**API key error**
→ Make sure your Gemini API key is correct and has not hit its rate limit (free tier: 15 requests/minute).

**First run is slow**
→ The embedding model (~90MB) is downloaded on first use. Subsequent runs are fast.

---

## GenAI Concepts Used (for your report)

| Concept | Where it's used |
|---------|----------------|
| Large Language Model (LLM) | Gemini 1.5 Flash for test case generation |
| Prompt Engineering | Structured prompt templates in `rag_pipeline.py` |
| RAG (Retrieval-Augmented Generation) | `retrieve_patterns()` in `rag_pipeline.py` |
| Embeddings | `sentence-transformers` encodes text into vectors |
| Vector Database | ChromaDB stores and searches embeddings |

---

*Project for UE23CS342BA4 — Generative AI and Its Applications, PES University*
