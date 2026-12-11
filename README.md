# Academic Document Study System

A course-document study application developed as a prompt-engineering project.

## Features
- Upload multiple lecture PDFs and extract page-labelled text locally.
- Ask questions with retrieved evidence passages and filename/page citations.
- Compare ideas across different lecture PDFs.
- Generate multiple-choice practice quizzes from selected course topics.
- Check answers and track weak topics during the current session.
- Compare a basic prompt with a structured, role-based prompt using the same evidence.

## Requirements
- Python 3.10+
- OpenAI API key with API access and billing enabled
- Internet connection for model requests

A ChatGPT subscription and API billing are separate. Do not commit your API key to GitHub.

## Run on Windows
```bat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit, enter your API key in the sidebar, upload PDFs, and process them.

## Architecture
1. PyMuPDF extracts text page by page.
2. Text is divided into overlapping passages with source filename and page metadata.
3. A simple keyword-overlap retrieval function selects passages for the user's query.
4. Selected excerpts are supplied to the OpenAI Responses API with source-grounding and citation instructions.
5. Streamlit renders the response, quiz workflow, prompt comparison, and session-level weak-topic tracking.

## Limitations
- Keyword retrieval is transparent but less capable than semantic vector retrieval.
- Scanned PDFs without selectable text may need OCR.
- Weak-topic history is stored only in the current Streamlit session.
- Model output and citations require verification against the original lecture.
- Prompt comparison is qualitative, not a controlled statistical evaluation.

## Academic integrity
The broad concept of a document-based study assistant is not claimed as novel. The project contribution is the implementation and integration of a page-aware workflow, course-specific retrieval, cross-document comparison, quiz feedback, and a prompt comparison laboratory. Describe this scope accurately in the report.
