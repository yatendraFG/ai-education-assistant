import uuid
from pathlib import Path
from datetime import datetime, timedelta

import streamlit as st

from rag.chains import build_rag_chain
from rag.document_loader import load_document
from rag.text_splitter import split_documents
from rag.vector_store import (
    add_chunks_to_session,
    delete_chunks_by_source,
    session_chunk_count,
)
import chat_storage as cs
import document_manager as dm

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="AI Education Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# CSS — DeepSeek Style (Clean, Safe Toggle)
# ============================================================
st.markdown("""
<style>
/* Streamlit Chrome hide karo, but toggle button ko mat chhedo */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* Header ko transparent rakho */
header[data-testid="stHeader"] {
    background-color: transparent !important;
    z-index: 999999 !important;
}

/* =========================================
   GLOBAL & TYPOGRAPHY
   ========================================= */
html, body, [class*="css"] {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: #1f2937;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 6rem;
    max-width: 840px;
}

/* =========================================
   SIDEBAR (Light, Clean)
   ========================================= */
[data-testid="stSidebar"] {
    background-color: #fcfcfc !important;
    border-right: 1px solid #e5e7eb !important;
}

/* New Chat Button (Pill shape) */
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background-color: #ffffff !important;
    color: #1f2937 !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 999px !important; 
    font-weight: 500 !important;
    font-size: 14px !important;
    padding: 10px 16px !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.05) !important;
    justify-content: center !important;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
    background-color: #f9fafb !important;
}

/* History Items */
[data-testid="stSidebar"] .stButton > button:not([kind="primary"]) {
    background-color: transparent !important;
    color: #374151 !important;
    border: none !important;
    border-radius: 6px !important;
    text-align: left !important;
    padding: 8px 10px !important;
    font-size: 14px !important;
    justify-content: flex-start !important;
    box-shadow: none !important;
}
[data-testid="stSidebar"] .stButton > button:not([kind="primary"]):hover {
    background-color: #f3f4f6 !important;
}

/* Search Input */
[data-testid="stSidebar"] .stTextInput input {
    background-color: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 8px !important;
}

/* Expander */
[data-testid="stSidebar"] [data-testid="stExpander"] {
    border: 1px solid #e5e7eb !important;
    border-radius: 8px !important;
    background-color: #ffffff !important;
}

/* Section Headings (TODAY, YESTERDAY) */
.sb-section {
    font-size: 11px !important;
    font-weight: 600 !important;
    color: #9ca3af !important;
    text-transform: uppercase !important;
    margin: 20px 8px 8px 8px !important;
}

/* =========================================
   MAIN AREA & CARDS
   ========================================= */
[data-testid="stChatInput"] {
    background-color: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 24px !important;
    padding: 8px 16px !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.05) !important;
    margin-bottom: 20px !important;
}
[data-testid="stChatInput"]:focus-within {
    border-color: #9ca3af !important;
}

[data-testid="stChatMessage"] {
    background: transparent !important;
    padding: 0 !important;
    margin-bottom: 24px !important;
}

/* Brand Header */
.brand { display: flex; align-items: center; gap: 8px; padding: 4px 8px 16px 8px; }
.brand-logo { font-size: 22px; }
.brand-name { font-size: 18px; font-weight: 700; color: #111827; }

/* Welcome Hero */
.hero { text-align: center; padding: 40px 20px 20px; }
.hero-title {
    font-size: clamp(28px, 4vw, 38px); 
    font-weight: 700; color: #111827;
    line-height: 1.2; margin-bottom: 16px;
}
.hero-subtitle {
    font-size: 16px; color: #6b7280;
    max-width: 500px; margin: 0 auto 32px; line-height: 1.6;
}

/* Dashboard Stat Cards */
.stat-card {
    background: #ffffff; border: 1px solid #e5e7eb; border-radius: 12px;
    padding: 20px; text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,0.02);
}
.stat-label {
    font-size: 12px; font-weight: 600; color: #6b7280;
    text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 8px;
}
.stat-value { font-size: 28px; font-weight: 700; color: #111827; }
</style>
""", unsafe_allow_html=True)

# ============================================================
# WORKSPACE & HELPERS
# ============================================================
if "ws" not in st.query_params or not st.query_params["ws"]:
    st.query_params["ws"] = str(uuid.uuid4())[:8]
WS_ID = st.query_params["ws"]
st.session_state.ws_id = WS_ID

@st.cache_resource(show_spinner=False)
def get_chain(ws_id: str):
    return build_rag_chain(ws_id=ws_id)

if "current_chat_id" not in st.session_state:
    existing = [c for c in cs.list_conversations() if c["id"].startswith(WS_ID)]
    st.session_state.current_chat_id = existing[0]["id"] if existing else None

def ingest_uploaded_file(ws_id: str, filename: str, content: bytes):
    saved_path = dm.save_file(ws_id, filename, content)
    try:
        docs = load_document(str(saved_path))
        if not docs: raise RuntimeError("No text extracted")
        delete_chunks_by_source(ws_id, str(saved_path))
        chunks = split_documents(docs)
        for c in chunks: c.metadata["source_name"] = Path(saved_path).name
        add_chunks_to_session(chunks, ws_id)
        return len(chunks)
    except Exception:
        dm.delete_file(ws_id, filename)
        delete_chunks_by_source(ws_id, str(saved_path))
        raise

def group_chats_by_date(chats):
    today = datetime.now().date()
    yesterday = today - timedelta(days=1)
    week_ago = today - timedelta(days=7)
    groups = {"Today": [], "Yesterday": [], "Previous 7 Days": [], "Older": []}
    for c in chats:
        try:
            dt = datetime.fromisoformat(c["updated_at"]).date()
            if dt == today: groups["Today"].append(c)
            elif dt == yesterday: groups["Yesterday"].append(c)
            elif dt > week_ago: groups["Previous 7 Days"].append(c)
            else: groups["Older"].append(c)
        except: groups["Older"].append(c)
    return groups

# ============================================================
# SIDEBAR
# ============================================================
with st.sidebar:
    st.markdown('<div class="brand"><div class="brand-logo">🎓</div><div class="brand-name">AI Education</div></div>', unsafe_allow_html=True)

    if st.button("⊕ New chat", use_container_width=True, type="primary"):
        st.session_state.current_chat_id = f"{WS_ID}_{cs.new_conversation_id()}"
        st.rerun()

    search = st.text_input("Search", placeholder="Search chats...", label_visibility="collapsed")

    # Documents Sidebar
    files = dm.list_files(WS_ID)
    chunk_total = session_chunk_count(WS_ID)
    with st.expander(f"📚 Manage docs ({chunk_total} chunks)"):
        uploaded_side = st.file_uploader("Upload", type=["pdf", "docx", "txt"], accept_multiple_files=True, label_visibility="collapsed", key="side_upload")
        if uploaded_side:
            for f in uploaded_side:
                if any(p.name == f.name for p in files): continue
                with st.spinner("Processing..."):
                    try:
                        n = ingest_uploaded_file(WS_ID, f.name, f.getvalue())
                        st.success(f"✅ {n} chunks added")
                        st.cache_resource.clear()
                    except Exception as e:
                        st.error(f"❌ {e}")
        files = dm.list_files(WS_ID)
        for f in files:
            c1, c2 = st.columns([0.8, 0.2])
            with c1: st.markdown(f"<div style='font-size:12px; padding-top:6px;'>📄 {f.name[:18]}..</div>", unsafe_allow_html=True)
            with c2:
                if st.button("✕", key=f"delf_{f.name}"):
                    dm.delete_file(WS_ID, f.name)
                    delete_chunks_by_source(WS_ID, str(f))
                    st.cache_resource.clear()
                    st.rerun()

    # History Sidebar
    my_convos = [c for c in cs.search_conversations(search) if c["id"].startswith(WS_ID)]
    grouped = group_chats_by_date(my_convos)
    for label, chats in grouped.items():
        if chats:
            st.markdown(f'<div class="sb-section">{label}</div>', unsafe_allow_html=True)
            for c in chats:
                title = c["title"] or "Untitled"
                display = title[:24] + ("…" if len(title) > 24 else "")
                if st.button(f"💬 {display}", key=f"open_{c['id']}", use_container_width=True):
                    st.session_state.current_chat_id = c["id"]
                    st.rerun()


# ============================================================
# MAIN AREA
# ============================================================
current_id = st.session_state.current_chat_id

if current_id is None:
    # WELCOME SCREEN
    st.markdown("""
    <div class="hero">
        <div style="font-size: 56px; margin-bottom: 10px;">🎓</div>
        <h1 class="hero-title">How can I help you today?</h1>
        <p class="hero-subtitle">
            Upload your study material and ask any question. 
            I'll give you answers grounded strictly in your documents.
        </p>
    </div>
    """, unsafe_allow_html=True)

    files_now = dm.list_files(WS_ID)
    chunk_now = session_chunk_count(WS_ID)
    chats_now = len([c for c in cs.list_conversations() if c["id"].startswith(WS_ID)])
    
    c1, c2, c3 = st.columns(3)
    with c1: st.markdown(f"""<div class="stat-card"><div class="stat-label">Documents</div><div class="stat-value">{len(files_now)}</div></div>""", unsafe_allow_html=True)
    with c2: st.markdown(f"""<div class="stat-card"><div class="stat-label">Indexed Chunks</div><div class="stat-value">{chunk_now}</div></div>""", unsafe_allow_html=True)
    with c3: st.markdown(f"""<div class="stat-card"><div class="stat-label">Conversations</div><div class="stat-value">{chats_now}</div></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    # 🚀 NEW: Direct File Uploader on Dashboard
    with st.container(border=True):
        st.markdown("#### 📄 Quick Document Upload")
        st.markdown("<p style='font-size:13px; color:#6b7280; margin-top:-10px;'>Upload PDF, DOCX, or TXT files to start asking questions.</p>", unsafe_allow_html=True)
        
        uploaded_main = st.file_uploader("Upload files", type=["pdf", "docx", "txt"], accept_multiple_files=True, label_visibility="collapsed", key="main_upload")
        
        if uploaded_main:
            for f in uploaded_main:
                if any(p.name == f.name for p in files_now): continue
                with st.spinner(f"Processing {f.name}..."):
                    try:
                        n = ingest_uploaded_file(WS_ID, f.name, f.getvalue())
                        st.success(f"✅ {f.name} → {n} chunks added successfully!")
                        st.cache_resource.clear()
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ {f.name}: {e}")

    conv = None 

else:
    # ACTIVE CHAT SCREEN
    conv = cs.load_conversation(current_id)
    if conv is None:
        conv = {"id": current_id, "title": "New chat", "messages": [], "updated_at": ""}

    st.markdown(f'<div style="font-size: 18px; font-weight: 600; padding: 12px 0; margin-bottom: 24px;">{conv["title"]}</div>', unsafe_allow_html=True)

    for msg in conv["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])


# ============================================================
# UNIVERSAL CHAT INPUT
# ============================================================
if question := st.chat_input("Message AI Education..."):
    if conv is None:
        new_id = f"{WS_ID}_{cs.new_conversation_id()}"
        conv = {"id": new_id, "title": question[:30], "messages": [], "updated_at": ""}
        st.session_state.current_chat_id = new_id
    
    conv["messages"].append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            chain = get_chain(WS_ID)
            placeholder = st.empty()
            full = ""
            for chunk in chain.stream(question):
                full += chunk
                placeholder.markdown(full + "▌")
            placeholder.markdown(full)

            conv["messages"].append({"role": "assistant", "content": full})
            if conv["title"] == "New chat":
                conv["title"] = question[:30] + ("…" if len(question) > 30 else "")
            cs.save_conversation(conv["id"], conv["title"], conv["messages"])
            st.rerun()
        except Exception as e:
            err = f"❌ Error: {e}"
            st.error(err)