# SyllabusMate AI

An AI-powered academic study assistant with a conversational RAG chatbot. Upload PDF notes, syllabus documents and question papers, then ask questions with source-page citations.

## Features

- Multiple PDF upload and indexing
- Conversational AI chatbot
- Retrieval-Augmented Generation (RAG)
- Source filename and page citations
- Gemini-powered responses
- Teacher, exam, quiz, revision, compare and translation modes
- Exam answer, MCQ, revision-note and flashcard generation
- SQLite chat logging and progress tracker

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Gemini API

Create a `.env` file in the project folder:

```env
GEMINI_API_KEY=your_api_key_here
```

Never upload your actual API key to GitHub.

### 3. Run the application

```bash
streamlit run app.py
```

## How to use

1. Open My Documents.
2. Upload your PDF notes.
3. Open AI Chatbot.
4. Ask questions based on your documents.
5. Check the source pages.
6. Explore Exam & Study Tools.

## Project structure

```text
SyllabusMate-AI/
├── app.py
├── assistant_tools_gemini.py
├── pdf_processor.py
├── rag_pipeline.py
├── database.py
├── requirements.txt
├── .env.example
├── README.md
└── data/
```

## Future Improvements

- Public cloud deployment
- Student accounts
- Improved document management
- More study tools
- Answer export functionality