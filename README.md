# TechMart Assistant

A RAG chatbot over three fictional TechMart documents. It cites the file and section behind each answer, and says "I don't know" when the documents don't cover the question.

**Live app:** <https://mehreen-techmart-assistant.streamlit.app>

![Live app answering three questions](screenshots/live-app.jpg)

## Structure

| Path | Class | Job |
|---|---|---|
| `streamlit_app.py` | `ChatPage` | Streamlit chat page, used for the live app |
| `app.py` | `ChatApp` | Gradio version of the same chat |
| `assistant.py` | `TechMartAssistant` | Prompt, model call, request log |
| `rag_helpers.py` | `DocumentLoader`, `Embedder`, `KnowledgeBase` | Split, embed and search the documents |
| `config.py` | `Settings` | Reads secrets from the environment |
| `docs/` | | TechMart documents |
| `notebooks/test_assistant.ipynb` | `GoldenTest` | Questions with expected answers |
| `tests/` | | Tests that need no API key |

## Run locally

```bash
pip install -r requirements.txt
cp .env.example .env
streamlit run streamlit_app.py
```

Add your key to `.env` first. Never upload that file.

For the Gradio version, run `pip install gradio==6.34.0`, then `python app.py`.

## Deploy on Streamlit Community Cloud

1. Sign in at <https://share.streamlit.io> with GitHub and choose **Create app**.
2. Pick this repo, the `main` branch and `streamlit_app.py`.
3. In **Advanced settings**, choose Python 3.12 and add the secret `GEMINI_API_KEY = "your-key"`.
4. Deploy, then ask a question the documents answer and one they don't.

## Tests

```bash
pip install pytest gradio==6.34.0
python -m pytest
```
