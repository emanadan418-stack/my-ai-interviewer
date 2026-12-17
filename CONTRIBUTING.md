# Contributing

## Getting started

1. Fork the repository and clone your fork.
2. Create a virtual environment and install dependencies (see README.md — Installation).
3. Copy `.env.example` to `.env` and add your own API keys.
4. Run the tests to confirm your setup works:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

All 4 tests should pass before you start.

## Making changes

- Keep changes focused. One logical change per pull request.
- Do not introduce new dependencies without a clear reason. The project avoids large ML frameworks on purpose (see `rag_pipeline.py` — the TF-IDF RAG has no external embedding library by design).
- Do not commit `.env`, any `*.db` file, screenshots, test presentation files, or any generated output. These are all in `.gitignore`.
- For the LLM provider, the project uses Groq. Do not switch models or providers without discussion.

## Running tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

New features should include a test where practical. Tests live in `tests/`.

## Code style

- Python 3.12 compatible.
- No external formatter is enforced, but match the surrounding code style.
- Functions that call the Groq API belong in `ai_helpers.py`.
- Functions that read from or write to `interviews.db` belong in `interview_store.py`.

## Submitting a pull request

1. Branch off `main`.
2. Write a clear title: what changed and why.
3. Describe any manual testing you did (which screen, what you uploaded, what the output was).
4. If your change affects the LiveKit worker or the Beyond Presence avatar, note that it requires a paid Beyond Presence account to test.

## Reporting issues

Open a GitHub issue with:

- What you were doing
- What you expected to happen
- What actually happened (error message or screenshot if possible)
- Your OS and Python version
