# Academic Document Study System (Gemini Edition)

A Streamlit study workspace that helps students ask questions about lecture PDFs, compare lectures, practise with quizzes, experiment with prompts, and review topics that need more practice.

## Features

- Upload multiple lecture PDFs and extract selectable text page by page.
- Split extracted text into overlapping passages while preserving filename and page metadata.
- Retrieve relevant passages with a transparent keyword-overlap search method.
- Ask source-grounded questions through the Google Gemini API.
- Compare ideas across two or more lecture documents.
- Generate multiple-choice quizzes, submit answers, and review explanations.
- Track quiz accuracy by topic during the current Streamlit session.
- Generate a targeted revision plan from recorded quiz performance and lecture evidence.
- Compare a basic prompt with an engineered prompt using the same retrieved passages.
- Display clearer guidance for common API, model, quota, SSL, and network errors.

## Requirements

- Python 3.10 or newer
- Google Gemini API key from Google AI Studio
- Internet access for Gemini requests

Model availability, quotas, and free-tier limits depend on the Google AI Studio project and account. The default model ID is editable in the sidebar. Use a model currently enabled for your project.

## Run on Windows 11

Open Command Prompt in the project folder and run:

```bat
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Enter your Gemini API key in the password field in the sidebar. The key is used at runtime and is not written to project files. You can also set `GEMINI_API_KEY` as an environment variable or in Streamlit secrets.

## Optional local configuration

Copy `.env.example` only as a reference. Do not commit a real `.env` file or a secrets file. The repository `.gitignore` excludes `.env` and `.streamlit/secrets.toml`.

For Streamlit secrets, create `.streamlit/secrets.toml` locally:

```toml
GEMINI_API_KEY = "your-key-here"
```

Never upload this file to GitHub.

## Architecture

1. Streamlit accepts PDF uploads.
2. PyMuPDF extracts selectable text page by page.
3. Text is divided into overlapping passages with filename and page metadata.
4. A keyword-overlap retriever selects candidate passages for the user's task.
5. The selected passages and task prompt are sent to Google Gemini.
6. Streamlit displays answers, comparisons, quizzes, prompt experiments, and session-level performance summaries.

## Security and privacy notes

- API keys are entered through a password field or supplied through a local environment variable/Streamlit secrets.
- Do not commit API keys, `.env`, or `.streamlit/secrets.toml` to GitHub.
- Uploaded PDFs are processed locally by the application. When an AI feature is used, selected text passages are sent to Google's Gemini API.
- Avoid uploading confidential, personal, or restricted documents unless you are authorized to share their contents with the API provider.

## Limitations

- Retrieval uses keyword overlap, not embeddings or semantic/vector search. It may miss relevant passages when the wording differs.
- Scanned PDFs without selectable text require OCR, which is not included.
- The model may misunderstand source text or produce incorrect claims/citations. Verify important answers against the original PDFs.
- Quiz performance is stored only in the active Streamlit session; no permanent account or database is included.
- Prompt comparison is qualitative and is not a statistically controlled benchmark.
- Gemini availability, rate limits, and quotas are controlled by Google and may change.

## Project structure

```text
academic-document-assistant/
├── app.py
├── requirements.txt
├── README.md
├── experiment_prompts.md
├── .env.example
├── .gitignore
├── .streamlit/
│   └── config.toml
├── docs/
│   └── project-report.pdf
└── tests/
    └── test_core.py
```
