---
title: TechMart Assistant
emoji: 🛒
colorFrom: blue
colorTo: green
sdk: gradio
sdk_version: 6.34.0
python_version: "3.12"
app_file: app.py
pinned: false
---

# TechMart Assistant

A RAG chatbot over three fictional TechMart documents. It cites the file and section behind each answer, and says "I don't know" when the documents don't cover the question.

## Structure

| Path | Class | Job |
|---|---|---|
| `app.py` | `ChatApp` | Gradio chat page, login, friendly errors |
| `assistant.py` | `TechMartAssistant` | Prompt, model call, request log |
| `rag_helpers.py` | `DocumentLoader`, `Embedder`, `KnowledgeBase` | Split, embed and search the documents |
| `config.py` | `Settings` | Reads secrets from the environment |
| `docs/` | | TechMart documents |
| `notebooks/test_assistant.ipynb` | `GoldenTest` | Questions with expected answers |
| `tests/` | | Tests that need no API key |

## Run locally

```bash
pip install -r requirements.txt gradio==6.34.0
cp .env.example .env
python app.py
```

Add your key to `.env` first. Never upload that file.

## Space secrets

| Name | Needed |
|---|---|
| `GEMINI_API_KEY` | Yes |
| `APP_PASSWORD` | Optional. Turns on a login with the user name `student` |

## Tests

```bash
pip install pytest
python -m pytest
```
