import os
import json
from pathlib import Path

from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from google import genai
from google.genai import types

load_dotenv()
os.environ["GOOGLE_GENAI_HTTP_CLIENT"] = "httpx"

BASE = Path(__file__).parent
STORE = BASE / "data" / "vector_store"
STORE.mkdir(parents=True, exist_ok=True)
INDEX_FILE = STORE / "syllabus.index"
META_FILE = STORE / "metadata.json"
MODEL_NAME = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
_gemini_client = None
_embedder = None


def embedder():
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer(MODEL_NAME)
    return _embedder


def gemini_client():
    """Create the Gemini client only when an answer is requested."""
    global _gemini_client
    if _gemini_client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY was not found. Add it to the project's .env file.")
        _gemini_client = genai.Client(api_key=api_key)
    return _gemini_client


def chunk_pages(pages, chunk_size=850, overlap=120):
    chunks = []
    for item in pages:
        text = item["text"]
        start = 0
        while start < len(text):
            piece = text[start:start + chunk_size]
            if piece.strip():
                chunks.append({**item, "text": piece})
            start += max(1, chunk_size - overlap)
    return chunks


def build_index(pages):
    chunks = chunk_pages(pages)
    if not chunks:
        raise ValueError("No readable text found in the PDFs.")
    vectors = embedder().encode([c["text"] for c in chunks], normalize_embeddings=True)
    vectors = np.asarray(vectors, dtype="float32")
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    faiss.write_index(index, str(INDEX_FILE))
    META_FILE.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")


def clear_index():
    for p in (INDEX_FILE, META_FILE):
        if p.exists():
            p.unlink()


def retrieve(question, k=5):
    if not INDEX_FILE.exists() or not META_FILE.exists():
        return []
    index = faiss.read_index(str(INDEX_FILE))
    metadata = json.loads(META_FILE.read_text(encoding="utf-8"))
    qvec = np.asarray(embedder().encode([question], normalize_embeddings=True), dtype="float32")
    scores, ids = index.search(qvec, min(k, len(metadata)))
    results = []
    for score, idx in zip(scores[0], ids[0]):
        if idx >= 0:
            item = dict(metadata[idx])
            item["score"] = float(score)
            results.append(item)
    return results


def call_gemini(system_instruction, history, question):
    """Send the document-grounded prompt and recent chat history to Gemini."""
    conversation = []
    for item in (history or [])[-6:]:
        role = item.get("role")
        if role in ("user", "assistant"):
            label = "Student" if role == "user" else "SyllabusMate AI"
            conversation.append(f"{label}: {item.get('content', '')}")
    conversation.append(f"Student: {question}")

    client = gemini_client()
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents="\n\n".join(conversation),
        config=types.GenerateContentConfig(system_instruction=system_instruction),
    )
    if not response.text:
        raise RuntimeError("Gemini returned an empty response. Please try again.")
    return response.text


def answer_question(question, history=None, mode="Normal Chat"):
    hits = retrieve(question)
    if not hits or hits[0]["score"] < 0.25:
        return (
            "I don't know based on the uploaded documents. I couldn't find sufficiently relevant information in your indexed PDFs.",
            [],
        )

    context = "\n\n".join(
        f"[Source: {h['source']}, page {h['page']}]\n{h['text']}" for h in hits
    )
    instructions = {
        "Normal Chat": "Answer clearly and naturally.",
        "Teacher Mode": "Teach from the basics, step by step, using simple language and an example.",
        "Exam Mode": "Write a structured university exam answer with headings, key points and a conclusion.",
        "Quiz Mode": "Create a short quiz from the retrieved material, then provide an answer key separately.",
        "Revision Mode": "Create concise revision notes and highlight key terms.",
        "Compare Mode": "Compare the requested concepts in a table if the context supports both.",
        "Translation Mode": "Answer in Kannada if possible; preserve important technical terms in English.",
    }.get(mode, "Answer clearly.")

    system_instruction = (
        "You are SyllabusMate AI, a careful academic assistant. Use ONLY the supplied document context "
        "for factual claims about the student's course. If the answer is not supported by the context, "
        "say exactly that you don't know based on the uploaded documents. Never invent page numbers or sources. "
        "Cite supported claims inline like [filename.pdf, p. 4]. "
        + instructions
        + "\n\nDOCUMENT CONTEXT:\n"
        + context
    )

    try:
        answer = call_gemini(system_instruction, history, question)
    except Exception as exc:
        answer = (
            "I found relevant passages in your documents, but I couldn't get a response from Gemini. "
            "Check your GEMINI_API_KEY, internet connection and Gemini model availability. Details: "
            + str(exc)
        )

    sources = list(dict.fromkeys(f"{h['source']} — page {h['page']}" for h in hits))
    return answer, sources

