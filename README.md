# SyllabusMate AI

An academic study assistant with a conversational RAG chatbot. Upload PDF notes, syllabus documents and question papers, then ask questions with source-page citations.

## Features in this starter version
- Multi-PDF upload and indexing
- Conversational chatbot with short-term follow-up context
- Retrieval-Augmented Generation (RAG)
- Source filename and page citations
- "I don't know based on the uploaded documents" behaviour when relevant context is not found
- Teacher, exam, quiz, revision, compare and translation modes
- Exam answer, MCQ, revision-note and flashcard generation
- Local SQLite chat logging and progress tracker
- Local LLM through Ollama; no paid API key required

## Recommended setup
Use **Python 3.11 or 3.12**. Some AI/ML dependencies may not yet support every Python 3.14 environment.

### 1. Install Ollama
Install Ollama from https://ollama.com/download, then open a terminal and run:

```bash
ollama pull llama3.2
```

Keep Ollama running in the background.

### 2. Create a virtual environment

Windows PowerShell:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this for the current terminal only:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Configure
Copy `.env.example` to `.env`. The default values work with Ollama and `llama3.2`.

### 4. Run
```powershell
streamlit run app.py
```
Open the local address shown in the terminal (usually http://localhost:8501).

## How to use
1. Open **My Documents**.
2. Upload one or more text-based PDFs.
3. Click **Process / refresh documents**.
4. Open **AI Chatbot** and ask a question.
5. Check **Source pages** below the answer.
6. Use **Exam & Study Tools** for answers, quizzes, revision notes and flashcards.

## Important notes
- Scanned/image-only PDFs may return no text. OCR support is not included in this starter version.
- Page numbers refer to the original PDF page numbers.
- The similarity threshold is a simple safeguard, not a guarantee. Always verify important academic answers against the cited pages.
- The quiz and exam tools only use retrieved passages. If a topic is not covered in the uploaded material, the assistant should say so.
- Uploaded files and local database content are stored in the `data/` folder. Do not upload private documents to a public GitHub repository.
- This is a portfolio starter project, not a production multi-user service. Authentication, access controls, stronger evaluation and deployment hardening would be needed before public deployment.

## Project structure
```text
SyllabusMate-AI/
├── app.py
├── pdf_processor.py
├── rag_pipeline.py
├── assistant_tools.py
├── database.py
├── requirements.txt
├── .env.example
├── README.md
└── data/
    ├── uploads/
    └── vector_store/
```

## Suggested next improvements
- OCR for scanned PDFs
- User accounts and per-user document collections
- Better citation highlighting and clickable page previews
- Persistent chat sessions with conversation titles
- Automated tests for retrieval accuracy and unsupported-answer detection
- Export answers and revision notes to PDF
