from rag_pipeline import retrieve, call_gemini

def run_study_tool(tool, topic, marks="10 marks", language="English"):
    hits = retrieve(topic, k=7)
    if not hits or hits[0]["score"] < 0.25:
        return "I don't know based on the uploaded documents. No sufficiently relevant material was found for this topic.", []
    context = "\n\n".join(
        f"[{h['source']}, page {h['page']}]\n{h['text']}" for h in hits
    )
    prompts = {
        "Exam answer generator": f"Write a {marks} university exam answer on '{topic}'. Include a suitable introduction, headings, points, examples only if supported, and conclusion.",
        "MCQ quiz generator": f"Create 10 multiple-choice questions on '{topic}', four options each. Give the answer key at the end.",
        "Short revision notes": f"Create clear, concise revision notes for '{topic}' with definitions and key points.",
        "Flashcards": f"Create 10 study flashcards for '{topic}' in Question | Answer format.",
        "Important-topic review": f"Identify the key concepts and likely areas to revise for '{topic}'. Do not claim certainty about future exam questions.",
        "Compare two topics": f"Compare the two topics named by the student: '{topic}'. Use a table where possible. If both are not covered, say so."
    }
    system = (
        "You are an academic study assistant. Use ONLY the source context below. "
        "Do not invent facts. If the material does not contain enough information, clearly say so. "
        f"Write in {language}. Cite claims with [filename, p. page].\n\nSOURCE CONTEXT:\n{context}"
    )
    try:
        result = call_gemini(system, [], prompts[tool])
    except Exception as exc:
        result = f"Could not contact Gemini: {exc}"
    sources = list(dict.fromkeys(f"{h['source']} — page {h['page']}" for h in hits))
    return result, sources
