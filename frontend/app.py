
import os
import requests
import streamlit as st


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Phoenix Mini-RAG",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# API CONFIGURATION
# ==========================================

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000/ask"
)

API_BASE_URL = API_URL.rsplit("/", 1)[0]

INGEST_URL = f"{API_BASE_URL}/ingest"
DOCUMENTS_URL = f"{API_BASE_URL}/documents"
HEALTH_URL = f"{API_BASE_URL}/health"


# ==========================================
# GLASSMORPHISM GREEN THEME
# ==========================================

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(circle at 10% 10%, #D9F8DF 0, transparent 30%),
        radial-gradient(circle at 90% 80%, #C8F2D1 0, transparent 35%),
        linear-gradient(135deg, #F5FFF7, #E8F8EC);
    color: #173D2B;
}

.main .block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(
        160deg,
        rgba(220, 250, 226, 0.94),
        rgba(239, 255, 242, 0.88)
    );
    border-right: 1px solid rgba(83, 166, 104, 0.22);
}

html, body, [class*="st-"],
p, label, li,
[data-testid="stMarkdownContainer"] {
    color: #173D2B;
}

h1, h2, h3, h4 {
    color: #124D2C !important;
    font-weight: 750 !important;
}

.brand-title {
    color: #137A39;
    font-size: 27px;
    font-weight: 850;
    line-height: 1.15;
}

.brand-caption {
    color: #52745D;
    font-size: 13px;
}

.main-title {
    color: #123F29;
    font-size: 36px;
    font-weight: 850;
    letter-spacing: -1px;
}

.main-subtitle {
    color: #567461;
    font-size: 15px;
}

.glass-card {
    background: rgba(255, 255, 255, 0.57);
    border: 1px solid rgba(255, 255, 255, 0.85);
    border-radius: 20px;
    padding: 22px;
    box-shadow:
        0 8px 28px rgba(41, 116, 63, 0.09),
        inset 0 1px 0 rgba(255, 255, 255, 0.8);
    backdrop-filter: blur(16px);
}

.welcome-card {
    background: linear-gradient(
        115deg,
        rgba(224, 255, 229, 0.85),
        rgba(255, 255, 255, 0.65)
    );
    border: 1px solid rgba(111, 193, 127, 0.3);
    border-radius: 20px;
    padding: 25px;
    margin: 20px 0;
    box-shadow: 0 8px 24px rgba(48, 125, 65, 0.08);
}

.welcome-title {
    font-size: 22px;
    font-weight: 800;
    color: #176B38;
}

.welcome-text {
    font-size: 14px;
    color: #45634D;
    line-height: 1.7;
}

.online-pill {
    display: inline-block;
    background: rgba(216, 250, 221, 0.9);
    color: #167438;
    border: 1px solid #B9E9C1;
    border-radius: 30px;
    padding: 9px 15px;
    font-size: 13px;
    font-weight: 700;
}

[data-testid="stChatMessage"] {
    background: rgba(255, 255, 255, 0.68);
    border: 1px solid rgba(255, 255, 255, 0.9);
    border-radius: 17px;
    padding: 16px;
    box-shadow: 0 5px 18px rgba(40, 100, 54, 0.06);
    backdrop-filter: blur(12px);
}

[data-testid="stChatMessage"] p {
    color: #183D2A !important;
}

/* Keep Streamlit's bottom chat area light instead of inheriting a dark theme. */
[data-testid="stBottom"],
[data-testid="stBottom"] > div,
[data-testid="stBottom"] [data-testid="stChatInput"],
[data-testid="stChatInput"] {
    background: rgba(255, 255, 255, 0.94) !important;
    color: #173D2B !important;
    border: 1px solid #B9DFC1 !important;
    border-radius: 16px !important;
    box-shadow: 0 5px 18px rgba(38, 110, 57, 0.08);
}

[data-testid="stChatInput"] textarea,
[data-testid="stChatInput"] textarea:focus,
[data-testid="stChatInput"] [data-baseweb="textarea"],
[data-testid="stChatInput"] [data-baseweb="textarea"] textarea {
    color: #173D2B !important;
    -webkit-text-fill-color: #173D2B !important;
    background: #FFFFFF !important;
    caret-color: #16843B !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #718A77 !important;
    -webkit-text-fill-color: #718A77 !important;
    opacity: 1 !important;
}

/* Make other Streamlit text fields readable in the light theme. */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-baseweb="input"] input {
    color: #173D2B !important;
    -webkit-text-fill-color: #173D2B !important;
    background: #FFFFFF !important;
}

[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
    color: #718A77 !important;
    opacity: 1 !important;
}

/* Avoid a dark strip behind the fixed chat composer. */
[data-testid="stBottom"] {
    background: transparent !important;
}

.stButton > button {
    background: linear-gradient(135deg, #239B47, #48B85D);
    color: white !important;
    border: 1px solid rgba(255,255,255,0.5);
    border-radius: 12px;
    font-weight: 700;
    padding: 9px 15px;
    box-shadow: 0 5px 13px rgba(33, 142, 64, 0.16);
    transition: 0.2s ease;
}

.stButton > button:hover {
    background: linear-gradient(135deg, #167D37, #35A84D);
    color: white !important;
    border: 1px solid #A6DDB0;
    transform: translateY(-1px);
}

[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.68);
    border: 1px solid rgba(255,255,255,0.9);
    border-radius: 15px;
    padding: 15px;
    box-shadow: 0 5px 18px rgba(40, 100, 54, 0.06);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #174D2D !important;
}

[data-testid="stExpander"] {
    background: rgba(255, 255, 255, 0.62);
    border: 1px solid rgba(137, 197, 148, 0.35);
    border-radius: 13px;
}

[data-testid="stFileUploader"] {
    background: rgba(255, 255, 255, 0.55);
    border: 1px dashed #83C995;
    border-radius: 14px;
    padding: 10px;
}

[data-testid="stFileUploader"] section,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] button {
    color: #173D2B !important;
}

[data-testid="stCaptionContainer"] {
    color: #5A7861 !important;
}

hr {
    border-color: rgba(95, 163, 108, 0.25);
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

if "documents" not in st.session_state:
    st.session_state.documents = []

if "upload_result" not in st.session_state:
    st.session_state.upload_result = None


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def fetch_documents():

    try:

        response = requests.get(
            DOCUMENTS_URL,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        st.session_state.documents = data.get(
            "documents", []
        )

    except requests.exceptions.RequestException:
        st.session_state.documents = []


def display_sources(sources):

    if not sources:
        st.caption("No source information available.")
        return

    with st.expander("📄 Retrieved Sources"):

        for index, source in enumerate(sources, start=1):

            filename = source.get("source", "Unknown")
            chunk_index = source.get("chunk_index")
            distance = source.get("distance")
            content = source.get("content", "")

            st.markdown(f"**Source {index}: {filename}**")

            if chunk_index is not None:
                st.caption(f"Chunk: {chunk_index}")

            if distance is not None:
                st.caption(f"Distance: {distance:.4f}")

            if content:
                st.write(content)

            if index < len(sources):
                st.divider()


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown(
        '<div class="brand-title">🌿 Phoenix<br>Mini-RAG</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-caption">'
        'AI-powered document assistant'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    if st.button("＋ New Chat", use_container_width=True):

        st.session_state.messages = []
        st.session_state.last_result = None

        st.rerun()

    st.divider()

    # --------------------------------------
    # CHAT HISTORY
    # --------------------------------------

    st.markdown("### ◷ Chat History")

    if not st.session_state.chat_history:

        st.caption("Your conversations will appear here.")

    else:

        for item in reversed(st.session_state.chat_history):

            st.markdown(f"💬 {item}")

    st.divider()

    # --------------------------------------
    # PDF UPLOAD
    # --------------------------------------

    st.markdown("### 📄 Document Upload")

    uploaded_file = st.file_uploader(
        "Choose a PDF document",
        type=["pdf"],
        help="Upload a PDF to extract text, generate embeddings and index it."
    )

    if uploaded_file:

        st.success(f"Selected: {uploaded_file.name}")

        st.caption(
            f"File size: {uploaded_file.size / 1024:.2f} KB"
        )

        if st.button(
            "Upload & Index PDF",
            use_container_width=True,
            key="upload_pdf"
        ):

            try:

                with st.spinner(
                    "Extracting text and generating embeddings..."
                ):

                    response = requests.post(
                        INGEST_URL,
                        files={
                            "file": (
                                uploaded_file.name,
                                uploaded_file.getvalue(),
                                "application/pdf"
                            )
                        },
                        timeout=600
                    )

                    response.raise_for_status()

                    result = response.json()

                    st.session_state.upload_result = result

                    fetch_documents()

                st.success("PDF indexed successfully!")

                st.write(
                    f"**Filename:** {result['filename']}"
                )

                st.write(
                    f"**Chunks stored:** {result['chunks_stored']}"
                )

                st.write(
                    f"**Total collection chunks:** "
                    f"{result['total_collection_chunks']}"
                )

            except requests.exceptions.HTTPError as error:

                try:
                    detail = error.response.json().get(
                        "detail", str(error)
                    )
                except Exception:
                    detail = str(error)

                st.error(f"Upload failed: {detail}")

            except requests.exceptions.RequestException as error:

                st.error(f"Backend connection failed: {error}")

            except Exception as error:

                st.error(f"Upload error: {error}")

    st.divider()

    # --------------------------------------
    # INDEXED DOCUMENTS
    # --------------------------------------

    st.markdown("### 📚 Indexed Documents")

    fetch_documents()

    if st.session_state.documents:

        for document in st.session_state.documents:

            st.markdown(f"📄 {document}")

    else:

        st.caption("No indexed documents found.")

    st.divider()

    # --------------------------------------
    # SYSTEM INFORMATION
    # --------------------------------------

    st.markdown("### ⚙ System Information")

    st.markdown("""
    <div class="glass-card">
        <p>🟢 LLM: Qwen3</p>
        <p>🟢 Embeddings: Nomic</p>
        <p>🟢 Vector DB: ChromaDB</p>
        <p>🟢 Backend: FastAPI</p>
        <p>🟢 Observability: Arize Phoenix</p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    st.markdown("""
    <div class="glass-card">
        <b>🌿 Phoenix Mini-RAG</b>
        <p style="color:#52745D; margin-bottom:0;">
            Your AI document assistant is ready.
        </p>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# MAIN HEADER
# ==========================================

header_col, status_col = st.columns([5, 1])

with header_col:

    st.markdown(
        '<div class="main-title">Phoenix Mini-RAG</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="main-subtitle">'
        'Ask questions about your documents using '
        'Retrieval-Augmented Generation.'
        '</div>',
        unsafe_allow_html=True
    )

with status_col:

    st.markdown(
        '<div class="online-pill">● RAG Workspace</div>',
        unsafe_allow_html=True
    )

st.divider()


# ==========================================
# WELCOME CARD
# ==========================================

st.markdown(
    '<div class="welcome-card">'
    '<div class="welcome-title">Welcome to Phoenix Mini-RAG!</div>'
    '<div class="welcome-text">'
    'Your intelligent document assistant.<br>'
    'Upload documents, ask questions, retrieve relevant information, '
    'and receive context-aware AI answers.'
    '</div>'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================
# SUGGESTED QUESTIONS
# ==========================================

st.markdown("### ✨ Try asking")

suggestions = [
    "What is Artificial Intelligence?",
    "Explain Machine Learning.",
    "What are the applications of AI?"
]

suggestion_cols = st.columns(3)

for index, suggestion in enumerate(suggestions):

    with suggestion_cols[index]:

        if st.button(
            suggestion,
            use_container_width=True,
            key=f"suggestion_{index}"
        ):

            st.session_state.pending_question = suggestion

            st.rerun()


# ==========================================
# CONVERSATION
# ==========================================

st.markdown("### Conversation")

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sources"):

            display_sources(message["sources"])

        if message.get("metrics"):

            with st.expander("📊 Response Metrics"):
                st.json(message["metrics"])


# ==========================================
# QUESTION INPUT
# ==========================================

question = st.chat_input(
    "Ask a question about your documents..."
)

if st.session_state.pending_question:

    question = st.session_state.pending_question

    st.session_state.pending_question = None


# ==========================================
# FASTAPI REQUEST
# ==========================================

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):

        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner(
            "Searching documents and generating your answer..."
        ):

            try:

                response = requests.post(
                    API_URL,
                    json={"question": question},
                    timeout=180
                )

                response.raise_for_status()

                result = response.json()

                answer = result["answer"]

                st.markdown(answer)

                sources = result.get("sources", [])

                metrics = {
                    key: result[key]
                    for key in [
                        "retrieved_chunks",
                        "input_tokens",
                        "output_tokens",
                        "total_tokens",
                        "retrieval_time_seconds",
                        "generation_time_seconds",
                        "total_time_seconds"
                    ]
                    if key in result
                }

                if sources:
                    display_sources(sources)

                if metrics:

                    with st.expander("📊 Response Metrics"):
                        st.json(metrics)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                    "metrics": metrics
                })

                st.session_state.last_result = result

                if len(st.session_state.messages) == 2:

                    st.session_state.chat_history.append(
                        question[:40]
                    )

            except requests.exceptions.HTTPError as error:

                st.error(f"API error: {error}")

            except requests.exceptions.RequestException as error:

                st.error(f"API connection failed: {error}")

            except (KeyError, ValueError) as error:

                st.error(f"Invalid API response: {error}")


# ==========================================
# RESPONSE METRICS
# ==========================================

if st.session_state.last_result:

    result = st.session_state.last_result

    st.divider()

    st.markdown("### 📊 Response Metrics")

    metric_columns = st.columns(4)

    metric_values = [
        (
            "Retrieved Chunks",
            result.get("retrieved_chunks", "N/A")
        ),
        (
            "Retrieval Time",
            result.get("retrieval_time_seconds", "N/A")
        ),
        (
            "Generation Time",
            result.get("generation_time_seconds", "N/A")
        ),
        (
            "Total Time",
            result.get("total_time_seconds", "N/A")
        )
    ]

    for column, (label, value) in zip(
        metric_columns,
        metric_values
    ):

        with column:

            st.metric(label, value)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Phoenix Mini-RAG | FastAPI • Ollama • ChromaDB • Arize Phoenix"
)
