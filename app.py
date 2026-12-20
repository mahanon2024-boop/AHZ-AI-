
# ============================================================
# AHZ AI — VERSION 1.3 ADVANCED ASSISTANT EDITION
# Developer: Azizul Hakim
# Powered by Groq AI
# ============================================================

import streamlit as st
from groq import Groq
from pypdf import PdfReader
from io import BytesIO
from datetime import datetime
import uuid

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AHZ AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# DESIGN / CSS
# ============================================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #08111f, #101b30);
    color: #f1f5f9;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    max-width: 1150px;
}

h1, h2, h3, p, label, span {
    color: #f1f5f9;
}

.main-title {
    font-size: 42px;
    font-weight: 800;
    color: #60a5fa;
    letter-spacing: -1px;
}

.subtitle {
    color: #cbd5e1;
    font-size: 16px;
}

.feature-card {
    background: #17243a;
    border: 1px solid #2b3c58;
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 12px;
}

div[data-testid="stChatMessage"] {
    background: #17243a;
    border: 1px solid #293b58;
    border-radius: 14px;
    padding: 12px;
    margin-bottom: 12px;
}

.stButton > button {
    background: #2563eb;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 9px 16px;
    font-weight: 600;
}

.stButton > button:hover {
    background: #1d4ed8;
    color: white;
}

.stDownloadButton > button {
    background: #0f766e;
    color: white;
    border: none;
    border-radius: 9px;
}

section[data-testid="stSidebar"] {
    background: #0b1424;
    border-right: 1px solid #263650;
}

.stCaption {
    color: #aebed3;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# SESSION STATE
# ============================================================

if "chats" not in st.session_state:
    first_id = str(uuid.uuid4())
    st.session_state.chats = [{
        "id": first_id,
        "title": "New Chat",
        "messages": [],
        "created": datetime.now().strftime("%d %b %Y, %H:%M")
    }]
    st.session_state.active_chat_id = first_id

if "pdf_text" not in st.session_state:
    st.session_state.pdf_text = ""

if "pdf_name" not in st.session_state:
    st.session_state.pdf_name = ""


def get_active_chat():
    for chat in st.session_state.chats:
        if chat["id"] == st.session_state.active_chat_id:
            return chat

    new_id = str(uuid.uuid4())
    new_chat = {
        "id": new_id,
        "title": "New Chat",
        "messages": [],
        "created": datetime.now().strftime("%d %b %Y, %H:%M")
    }

    st.session_state.chats.append(new_chat)
    st.session_state.active_chat_id = new_id
    return new_chat


def create_new_chat():
    new_id = str(uuid.uuid4())

    st.session_state.chats.append({
        "id": new_id,
        "title": "New Chat",
        "messages": [],
        "created": datetime.now().strftime("%d %b %Y, %H:%M")
    })

    st.session_state.active_chat_id = new_id


# ============================================================
# AI MODES
# ============================================================

MODES = {
    "AI Chat": (
        "You are AHZ AI, a helpful, clear and friendly AI assistant. "
        "Answer accurately and explain difficult topics simply."
    ),
    "Coding Helper": (
        "You are an expert programming tutor. "
        "Explain code step by step, identify errors, and provide "
        "complete working examples when appropriate."
    ),
    "Study Assistant": (
        "You are a patient academic tutor. "
        "Explain topics in simple language, give examples, "
        "and help students understand concepts."
    ),
    "Translator": (
        "You are a professional multilingual translator. "
        "Translate naturally and preserve the original meaning. "
        "If needed, explain important vocabulary."
    ),
    "Daily Tasks": (
        "You are a practical productivity assistant. "
        "Help with planning, writing, organizing and everyday tasks."
    ),
    "PDF Assistant": (
        "You are a document analysis assistant. "
        "Answer questions using the uploaded PDF content. "
        "If the answer is not in the document, say so clearly."
    )
}


# ============================================================
# GROQ CLIENT
# ============================================================

def get_groq_client():
    api_key = st.secrets.get("GROQ_API_KEY", "")

    if not api_key:
        return None

    return Groq(api_key=api_key)


# ============================================================
# PDF EXTRACTION
# ============================================================

def extract_pdf_text(uploaded_file):
    reader = PdfReader(BytesIO(uploaded_file.getvalue()))

    if reader.is_encrypted:
        raise ValueError("This PDF is password-protected.")

    if len(reader.pages) > 20:
        raise ValueError(
            "For this version, please upload a PDF with "
            "20 pages or fewer."
        )

    extracted_text = []

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""

        if page_text.strip():
            extracted_text.append(
                f"PAGE {page_number}\n{page_text}"
            )

    full_text = "\n\n".join(extracted_text)

    if not full_text.strip():
        raise ValueError(
            "No selectable text was found. "
            "Scanned PDFs are not supported in this version."
        )

    return full_text[:16000]


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("## 🤖 AHZ AI")
    st.caption("Version 1.3 | Advanced Assistant")
    st.divider()

    selected_mode = st.radio(
        "SELECT AI MODE",
        list(MODES.keys()),
        index=0
    )

    st.divider()

    st.markdown("### 💬 Chat Management")

    if st.button("➕ New Chat", use_container_width=True):
        create_new_chat()
        st.rerun()

    st.markdown("#### Chat History")

    chat_options = {
        chat["id"]: chat["title"]
        for chat in reversed(st.session_state.chats)
    }

    selected_chat = st.selectbox(
        "Previous conversations",
        options=list(chat_options.keys()),
        format_func=lambda chat_id: chat_options[chat_id],
        index=list(chat_options.keys()).index(
            st.session_state.active_chat_id
        ) if st.session_state.active_chat_id in chat_options else 0
    )

    if selected_chat != st.session_state.active_chat_id:
        st.session_state.active_chat_id = selected_chat
        st.rerun()

    st.divider()

    st.markdown("### 📄 PDF Assistant")

    uploaded_pdf = st.file_uploader(
        "Upload a PDF document",
        type=["pdf"],
        help="Maximum 20 pages and 15 MB."
    )

    if uploaded_pdf is not None:

        if uploaded_pdf.size > 15 * 1024 * 1024:
            st.error("PDF size must be 15 MB or less.")

        elif uploaded_pdf.name != st.session_state.pdf_name:

            try:
                with st.spinner("Reading PDF..."):
                    st.session_state.pdf_text = extract_pdf_text(
                        uploaded_pdf
                    )
                    st.session_state.pdf_name = uploaded_pdf.name

                st.success("PDF successfully loaded!")

            except Exception as error:
                st.error(f"PDF Error: {error}")
                st.session_state.pdf_text = ""
                st.session_state.pdf_name = ""

    if st.session_state.pdf_text:
        st.caption(f"Loaded: {st.session_state.pdf_name}")

        if st.button("🗑 Remove PDF", use_container_width=True):
            st.session_state.pdf_text = ""
            st.session_state.pdf_name = ""
            st.rerun()

    st.divider()

    if st.button("🧹 Clear Current Chat", use_container_width=True):
        get_active_chat()["messages"] = []
        get_active_chat()["title"] = "New Chat"
        st.rerun()

    st.divider()

    st.markdown("### 👨‍💻 Developer")
    st.markdown("**Azizul Hakim**")
    st.caption("Biomedical Engineering Student")
    st.caption("LETI — FIBS")
    st.caption("Group 6501")
    st.caption("Program 12.03.04")

    st.divider()
    st.caption("Educational and general-purpose AI assistant.")


# ============================================================
# MAIN HEADER
# ============================================================

st.markdown(
    '<div class="main-title">🤖 AHZ AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your intelligent assistant for learning, coding, '
    'translation and everyday tasks.'
    '</div>',
    unsafe_allow_html=True
)

st.write("")

active_chat = get_active_chat()


# ============================================================
# FEATURE CARDS
# ============================================================

if not active_chat["messages"]:

    st.markdown("## Welcome to AHZ AI")

    st.markdown(
        "Ask questions, learn new things, write code, "
        "translate languages or analyze your PDF documents."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="feature-card">
        <h3>💬 AI Chat</h3>
        <p>Ask questions and explore ideas.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-card">
        <h3>💻 Coding</h3>
        <p>Learn programming and solve errors.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="feature-card">
        <h3>📚 Study</h3>
        <p>Understand academic subjects.</p>
        </div>
        """, unsafe_allow_html=True)


# ============================================================
# DISPLAY CHAT MESSAGES
# ============================================================

for message_index, message in enumerate(active_chat["messages"]):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        # st.code provides a built-in copy control.
        # It is kept inside an expander to preserve readable formatting.
        if message["role"] == "assistant":
            with st.expander("📋 Copy response"):
                st.code(message["content"], language=None)


# ============================================================
# EXPORT CHAT
# ============================================================

if active_chat["messages"]:

    export_text = f"AHZ AI CHAT\n"
    export_text += f"Exported: {datetime.now()}\n"
    export_text += "=" * 50 + "\n\n"

    for message in active_chat["messages"]:
        speaker = (
            "YOU" if message["role"] == "user"
            else "AHZ AI"
        )

        export_text += f"{speaker}:\n"
        export_text += message["content"] + "\n\n"
        export_text += "-" * 40 + "\n\n"

    st.download_button(
        label="⬇️ Export Chat as TXT",
        data=export_text,
        file_name="AHZ_AI_Chat.txt",
        mime="text/plain"
    )


# ============================================================
# CHAT INPUT AND AI RESPONSE
# ============================================================

user_prompt = st.chat_input(
    "Message AHZ AI..."
)

if user_prompt:

    if selected_mode == "PDF Assistant" and not st.session_state.pdf_text:
        st.warning("Please upload a PDF document first.")

    else:

        active_chat = get_active_chat()

        active_chat["messages"].append({
            "role": "user",
            "content": user_prompt
        })

        if active_chat["title"] == "New Chat":
            active_chat["title"] = user_prompt[:35]

        with st.chat_message("user"):
            st.markdown(user_prompt)

        client = get_groq_client()

        if client is None:

            st.error(
                "Groq API key not found. "
                "Check your .streamlit/secrets.toml file."
            )

        else:

            system_prompt = MODES[selected_mode]

            if (
                selected_mode == "PDF Assistant"
                and st.session_state.pdf_text
            ):
                system_prompt += (
                    "\n\nUPLOADED DOCUMENT: "
                    + st.session_state.pdf_name
                    + "\n\nDOCUMENT CONTENT:\n"
                    + st.session_state.pdf_text
                )

            api_messages = [
                {
                    "role": "system",
                    "content": system_prompt
                }
            ]

            # Keep recent conversation context.
            recent_messages = active_chat["messages"][-12:]

            api_messages.extend(recent_messages)

            try:

                with st.chat_message("assistant"):

                    with st.spinner("AHZ AI is thinking..."):

                        response = client.chat.completions.create(
                            model="openai/gpt-oss-120b",
                            messages=api_messages,
                            temperature=0.7,
                            max_tokens=2048
                        )

                        ai_response = (
                            response.choices[0].message.content
                            or "I could not generate a response."
                        )

                    st.markdown(ai_response)

                    with st.expander("📋 Copy response"):
                        st.code(ai_response, language=None)

                active_chat["messages"].append({
                    "role": "assistant",
                    "content": ai_response
                })

            except Exception as error:

                error_message = str(error)

                st.error(
                    "AI request failed. Please check your internet "
                    "connection, Groq API key, model availability "
                    "and account limits."
                )

                st.caption(error_message)

                active_chat["messages"].pop()

        st.rerun()


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.markdown(
    "<center style='color:#94a3b8;'>"
    "AHZ AI Version 1.3 | Developed by Azizul Hakim"
    "<br>Powered by Groq AI"
    "</center>",
    unsafe_allow_html=True
)
