# Assignment 02 - Bano Qabil RAG Assistant

An assistant that answers questions about the **Bano Qabil** website (banoqabil.pk), built with RAG:

```
banoqabil.pk (scraped) -> banoqabil_kb.json
        |  split into 1000-char chunks
        v
Gemini embeddings (gemini-embedding-001, 768 dims) -> Pinecone index (cosine)
        |  top-4 chunks for each question
        v
Groq LLM (openai/gpt-oss-20b) -> answer + source URLs
```

## Files

| File | Purpose |
|---|---|
| `banoqabil_kb.json` | Scraped website data (knowledge base) |
| `banoqabil_rag.py` | The assistant: embeds the data, stores it in Pinecone, answers questions in the terminal |
| `clean_kb.py` | Removes 404 / loading / footer-only / duplicate pages from the KB |
| `clean_index.py` | Empties the Pinecone index |
| `hallucination_questions.json` | 39 test questions with known correct behaviour |
| `hallucination_test.py` | Runs the questions through the assistant and flags hallucinations |
| `HALLUCINATION_REPORT.md` | Analysis of where and why the assistant hallucinates |

## Setup

Python 3.11, then `python -m pip install -r requirements.txt`. Copy `.env.example` to `.env` and fill in:

```
OPENAI_API_KEY=<your Groq key>
GOOGLE_API_KEY=<your Gemini key>
PINECONE_API_KEY=<your Pinecone key>
```

`.env` is in `.gitignore`. Never commit it.

## Run

```bash
python banoqabil_rag.py                          # chat with the assistant (first run embeds + uploads the data)
python hallucination_test.py --validate          # offline check of the test questions against the KB
python hallucination_test.py --prompt baseline   # hallucination test, original prompt
python hallucination_test.py --prompt strict     # hallucination test, stricter prompt
python clean_kb.py                               # optional: make banoqabil_kb_clean.json
python hallucination_test.py --kb banoqabil_kb_clean.json --ingest --prompt strict
```

Results are written to `results/`.
