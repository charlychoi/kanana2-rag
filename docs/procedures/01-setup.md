# Offline Setup Procedure

1. Install Xcode command line tools and Homebrew if missing.
2. Install Python 3.11+ and Ollama.
3. Clone `CharlyChoiStory/local-enterprise-rag-chatbot`.
4. Create `.venv` and install project with `pip install -e .`.
5. Install/prepare Kanana-2 runtime.
6. Run `python scripts/check_system.py`.
7. Run `pytest -q`.
8. Start `streamlit run app.py`.

## Offline rule
After models are downloaded, the app must run with network disabled. All LLM and embedding calls must be local.
