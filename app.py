import streamlit as st
from pathlib import Path
from pdf_processor import extract_pdf_pages
from rag_pipeline import build_index, answer_question, clear_index
from assistant_tools_gemini import run_study_tool
from database import init_db, save_chat, load_chats, save_progress, load_progress

BASE = Path(__file__).parent
UPLOAD_DIR = BASE / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(
    page_title="SyllabusMate AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)
init_db()

# Visual-only refresh: the existing Gemini, RAG, PDF, study-tool and database
# functions below are intentionally kept connected to their original modules.
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

:root {
    --ink: #211a3b;
    --muted: #77718d;
    --purple: #7655d9;
    --purple-dark: #5c3bc1;
    --lavender: #f1edff;
    --line: #e9e4f5;
    --surface: #ffffff;
}
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp {
    background:
      radial-gradient(circle at 85% 0%, rgba(190,170,255,.19), transparent 28rem),
      #faf9fe;
    color: var(--ink);
}
.block-container { max-width: 1280px; padding-top: 2rem; padding-bottom: 3rem; }
h1, h2, h3 { font-family: 'Manrope', sans-serif !important; color: var(--ink); letter-spacing: -.035em; }
h1 { font-weight: 800 !important; }
h2 { font-weight: 800 !important; }
p, label, .stMarkdown { color: #514b66; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #f3efff 0%, #fbfaff 100%);
    border-right: 1px solid var(--line);
}
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color: var(--ink); }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--muted); }
[data-testid="stRadio"] label, [data-testid="stSelectbox"] label { font-weight: 700; color: #4c426c; }
.stButton > button, .stDownloadButton > button {
    border-radius: 12px; border: 1px solid #ded5fa; background: #fff;
    color: var(--purple-dark); font-weight: 700; min-height: 2.7rem;
    transition: all .18s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: var(--purple); color: #fff; background: var(--purple);
    box-shadow: 0 7px 18px rgba(118,85,217,.18);
}
.stButton > button[kind="primary"] {
    background: linear-gradient(110deg, #8061e6, #6544cb);
    color: white; border: 0; box-shadow: 0 7px 18px rgba(118,85,217,.2);
}
.stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"],
.stNumberInput input {
    border-radius: 12px !important; border-color: #e4def2 !important;
}
[data-testid="stFileUploader"] {
    background: #fff; border: 1.5px dashed #c9baf5; border-radius: 18px; padding: 1rem;
}
[data-testid="stMetric"] {
    background: white; border: 1px solid var(--line); padding: 1rem 1.2rem;
    border-radius: 16px; box-shadow: 0 5px 18px rgba(49,35,91,.035);
}
[data-testid="stChatMessage"] {
    background: white; border: 1px solid var(--line);
    border-radius: 18px; padding: .9rem 1rem; margin-bottom: .8rem;
}
[data-testid="stChatInput"] textarea { border-radius: 16px !important; }
div[data-testid="stAlert"] { border-radius: 14px; }
hr { border-color: var(--line); }
.hero {
    padding: 1.8rem 2rem; border-radius: 24px; color: white;
    background: linear-gradient(115deg, #6d4bd0 0%, #8768e8 58%, #a18af0 100%);
    box-shadow: 0 14px 34px rgba(101,68,203,.18); margin: .3rem 0 1.4rem 0;
}
.hero h1 { color: white !important; font-size: clamp(2rem, 4vw, 3rem); margin: 0 0 .35rem 0; }
.hero p { color: rgba(255,255,255,.88) !important; margin: 0; font-size: 1.02rem; }
.eyebrow { color: #ded4ff; font-size: .75rem; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; }
.section-note { color: var(--muted); margin-top: -.6rem; }
.feature-card {
    background: white; border: 1px solid var(--line); border-radius: 17px;
    padding: 1.1rem 1.2rem; min-height: 118px;
    box-shadow: 0 5px 18px rgba(49,35,91,.035);
}
.feature-card strong { color: var(--ink); font-size: 1rem; }
.feature-card p { color: var(--muted); font-size: .88rem; margin: .35rem 0 0 0; }
.pill {
    display: inline-block; padding: .28rem .7rem; border-radius: 99px;
    background: rgba(255,255,255,.17); color: white; font-size: .78rem; font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "indexed" not in st.session_state:
    st.session_state.indexed = False
if "doc_names" not in st.session_state:
    st.session_state.doc_names = []

with st.sidebar:
    st.markdown("## 📚 SyllabusMate")
    st.caption("Your personal AI learning space")
    st.divider()
    page = st.radio(
        "WORKSPACE",
        ["💬 AI Chatbot", "📂 My Documents", "📝 Exam & Study Tools", "📈 Progress", "⚙️ Settings"],
        label_visibility="visible",
    )
    st.divider()
    st.markdown("#### ✨ Response style")
    mode = st.selectbox("Choose a study mode", [
        "Normal Chat", "Teacher Mode", "Exam Mode", "Quiz Mode",
        "Revision Mode", "Compare Mode", "Translation Mode"
    ])
    st.caption("Answers use your uploaded documents when relevant.")
    st.divider()
    pdf_count = len(list(UPLOAD_DIR.glob("*.pdf")))
    st.caption(f"📄 {pdf_count} PDF document(s) in this workspace")

st.markdown(
    '<div class="hero"><div class="eyebrow">YOUR AI-POWERED STUDY SPACE</div>'
    '<h1>Learn smarter. Prepare better.</h1>'
    '<p>Turn your notes and textbooks into clear explanations, exam answers and revision practice.</p>'
    '<br><span class="pill">✦ Ask · Understand · Practise · Revise</span></div>',
    unsafe_allow_html=True,
)

if page == "📂 My Documents":
    st.header("📂 My Documents")
    st.markdown('<p class="section-note">Bring your study material into one organised learning space.</p>', unsafe_allow_html=True)
    st.markdown('<div class="feature-card"><strong>📤 Add your study PDFs</strong><p>Upload syllabi, class notes, textbooks or question papers. You can select multiple PDF files.</p></div>', unsafe_allow_html=True)
    st.write("")
    uploads = st.file_uploader(
        "Upload PDF files",
        type=["pdf"],
        accept_multiple_files=True,
        help="Only upload documents you have permission to use.",
    )
    if uploads:
        for up in uploads:
            target = UPLOAD_DIR / up.name
            target.write_bytes(up.getvalue())
        st.success(f"Saved {len(uploads)} PDF file(s).")
    existing = sorted(UPLOAD_DIR.glob("*.pdf"))
    if existing:
        st.subheader("Your document library")
        for p in existing:
            c1, c2 = st.columns([5, 1])
            with c1:
                st.markdown(f"📄 **{p.name}**")
                st.caption(f"{p.stat().st_size // 1024} KB")
            with c2:
                st.markdown("**PDF**")
        if st.button("⚡ Process / refresh documents", type="primary", use_container_width=True):
            with st.spinner("Reading PDFs and building the search index..."):
                pages = []
                for p in existing:
                    pages.extend(extract_pdf_pages(p))
                build_index(pages)
                st.session_state.indexed = True
                st.session_state.doc_names = [p.name for p in existing]
            st.success(f"Indexed {len(existing)} PDF(s). Your documents are ready for questions.")
    else:
        st.info("Your library is empty. Upload your first PDF to get started.")
    st.warning("Scanned PDFs may need OCR before their text can be searched.")

elif page == "💬 AI Chatbot":
    st.header("💬 Your AI Study Assistant")
    st.markdown(f'<p class="section-note">Currently using <b>{mode}</b>. Ask questions and explore your uploaded study material.</p>', unsafe_allow_html=True)
    if not list(UPLOAD_DIR.glob("*.pdf")):
        st.info("Start by opening **My Documents** and uploading your syllabus or notes.")
    elif not st.session_state.indexed:
        st.warning("Your PDFs are uploaded but not indexed. Open My Documents and select Process / refresh documents.")
    left, right = st.columns([4, 1])
    with left:
        st.markdown("#### Conversation")
    with right:
        if st.button("＋ New chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    if not st.session_state.messages:
        st.markdown(
            '<div class="feature-card"><strong>👋 What would you like to learn today?</strong>'
            '<p>Ask for a simple explanation, a step-by-step breakdown, examples, or an exam-ready answer based on your PDFs.</p></div>',
            unsafe_allow_html=True,
        )
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("sources"):
                with st.expander("📚 View source pages"):
                    for source in msg["sources"]:
                        st.write(f"• {source}")
    prompt = st.chat_input("Ask something about your uploaded notes...")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        history = st.session_state.messages[:-1][-8:]
        with st.chat_message("assistant"):
            with st.spinner("Searching your documents and preparing an answer..."):
                answer, sources = answer_question(prompt, history, mode)
                st.markdown(answer)
                if sources:
                    with st.expander("📚 Source pages"):
                        for source in sources:
                            st.write(f"• {source}")
        st.session_state.messages.append({"role": "assistant", "content": answer, "sources": sources})
        save_chat(prompt, answer, mode)

elif page == "📝 Exam & Study Tools":
    st.header("📝 Exam & Study Tools")
    st.markdown('<p class="section-note">Create focused learning material from your indexed PDFs.</p>', unsafe_allow_html=True)
    tool = st.selectbox("Choose a study tool", [
        "Exam answer generator", "MCQ quiz generator", "Short revision notes",
        "Flashcards", "Important-topic review", "Compare two topics"
    ])
    topic = st.text_input("Topic or chapter", placeholder="e.g. Supervised Learning")
    col1, col2 = st.columns(2)
    with col1:
        marks = st.selectbox("Answer length", ["2 marks", "5 marks", "10 marks", "15 marks", "20 marks"])
    with col2:
        language = st.selectbox("Language", ["English", "Kannada", "Simple English"])
    if st.button("✨ Generate study material", type="primary", use_container_width=True):
        if not topic.strip():
            st.error("Enter a topic first.")
        else:
            with st.spinner("Preparing your study material..."):
                result, sources = run_study_tool(tool, topic, marks, language)
            st.markdown("---")
            st.markdown(result)
            if sources:
                with st.expander("📚 Sources"):
                    for source in sources:
                        st.write(f"• {source}")

elif page == "📈 Progress":
    st.header("📈 Learning Progress")
    st.markdown('<p class="section-note">Keep track of the topics you are working through.</p>', unsafe_allow_html=True)
    topic = st.text_input("Topic / chapter", placeholder="e.g. Neural Networks")
    col1, col2 = st.columns(2)
    with col1:
        status = st.selectbox("Learning status", ["Not started", "In progress", "Completed"])
    with col2:
        score = st.number_input("Quiz score (%)", min_value=0, max_value=100, value=0)
    if st.button("Save progress", type="primary"):
        if topic.strip():
            save_progress(topic.strip(), status, int(score))
            st.success("Progress saved.")
        else:
            st.error("Enter a topic first.")
    rows = load_progress()
    if rows:
        completed = sum(1 for row in rows if row[1] == "Completed")
        in_progress = sum(1 for row in rows if row[1] == "In progress")
        m1, m2, m3 = st.columns(3)
        m1.metric("Topics tracked", len(rows))
        m2.metric("Completed", completed)
        m3.metric("In progress", in_progress)
        st.subheader("Your learning activity")
        st.dataframe(
            [{"Topic": row[0], "Status": row[1], "Quiz score": row[2]} for row in rows],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("Your progress will appear here after you save your first topic.")

elif page == "⚙️ Settings":
    st.header("⚙️ Settings")
    st.markdown('<p class="section-note">Manage your local study workspace.</p>', unsafe_allow_html=True)
    st.subheader("AI assistant")
    st.info("SyllabusMate AI uses the Gemini-connected answer pipeline configured in this project.")
    st.caption("Keep your Gemini API key in your local .env file or deployment secrets. Never commit it to GitHub.")
    st.subheader("Your data")
    st.write("Uploaded PDFs, the local document search index and chat/progress records are stored in this project workspace.")
    st.caption("This local starter version does not yet provide separate accounts or private cloud storage for different students.")
    if st.button("Clear document search index"):
        clear_index()
        st.session_state.indexed = False
        st.success("Search index cleared. Re-process your PDFs to use the chatbot again.")
