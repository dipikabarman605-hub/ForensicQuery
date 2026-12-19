"""ForensicQuery — Interactive Evidence-Grounded Investigative Assistant."""

from __future__ import annotations

import html
import os
import streamlit as st

from forensic_engine import (
    EVIDENCE_DIR,
    MODEL_NAME,
    SAMPLE_TEST_QUESTIONS,
    SUPPORTED_EXTENSIONS,
    TEMPERATURE,
    EvidenceDocument,
    QueryResult,
    build_highlighted_html,
    get_sample_case_documents,
    load_evidence_from_dir,
    parse_pasted_evidence,
    parse_uploaded_file,
    query_forensic_evidence,
)

st.set_page_config(
    page_title="ForensicQuery — Evidence-Grounded Assistant",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Styling: Simple, bold midnight-cobalt background + high-contrast interactive cards
# ---------------------------------------------------------------------------
BOLD_THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --fq-bg-1: #061024;
    --fq-bg-2: #0D2246;
    --fq-bg-3: #111A36;
    --fq-card: rgba(13, 27, 54, 0.88);
    --fq-card-strong: rgba(10, 22, 46, 0.96);
    --fq-border: rgba(56, 189, 248, 0.24);
    --fq-cyan: #22D3EE;
    --fq-blue: #38BDF8;
    --fq-emerald: #10B981;
    --fq-amber: #F59E0B;
    --fq-text: #F8FAFC;
    --fq-muted: #CBD5E1;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Simple bold background */
.stApp {
    background:
        radial-gradient(circle at 12% 14%, rgba(34, 211, 238, 0.16), transparent 36%),
        radial-gradient(circle at 88% 82%, rgba(59, 130, 246, 0.18), transparent 40%),
        linear-gradient(135deg, var(--fq-bg-1) 0%, var(--fq-bg-2) 52%, var(--fq-bg-3) 100%);
    background-attachment: fixed;
    color: var(--fq-text);
}

/* Clean sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(6, 15, 34, 0.97) 0%, rgba(11, 25, 52, 0.97) 100%);
    border-right: 1px solid rgba(56, 189, 248, 0.22);
}

[data-testid="stHeader"] {
    background: rgba(6, 16, 36, 0.55);
    backdrop-filter: blur(8px);
}

/* Hero header */
.fq-hero {
    background: linear-gradient(125deg, rgba(14, 34, 68, 0.94) 0%, rgba(10, 24, 52, 0.92) 65%, rgba(8, 52, 74, 0.85) 100%);
    border: 1px solid rgba(34, 211, 238, 0.35);
    border-top: 3px solid #22D3EE;
    border-radius: 18px;
    padding: 1.55rem 1.75rem;
    margin-bottom: 1.15rem;
    box-shadow: 0 18px 42px rgba(2, 8, 23, 0.48);
}

.fq-hero-kicker {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #22D3EE;
    background: rgba(34, 211, 238, 0.12);
    border: 1px solid rgba(34, 211, 238, 0.35);
    border-radius: 999px;
    padding: 0.22rem 0.65rem;
    margin-bottom: 0.65rem;
}

.fq-hero h1 {
    font-size: clamp(1.55rem, 2.7vw, 2.2rem);
    font-weight: 800;
    letter-spacing: -0.02em;
    line-height: 1.2;
    color: #F8FAFC;
    margin: 0 0 0.45rem 0;
}

.fq-hero-sub {
    color: #CBD5E1;
    font-size: 0.98rem;
    line-height: 1.5;
    margin: 0 0 1rem 0;
}

.fq-pill-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
}

.fq-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.76rem;
    font-weight: 500;
    color: #E2E8F0;
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.28);
    border-radius: 999px;
    padding: 0.28rem 0.72rem;
}

.fq-pill strong {
    color: #22D3EE;
}

/* Brand block in sidebar */
.fq-brand {
    padding: 0.35rem 0 0.85rem 0;
    border-bottom: 1px solid rgba(56, 189, 248, 0.2);
    margin-bottom: 0.9rem;
}
.fq-brand-title {
    font-size: 1.35rem;
    font-weight: 800;
    color: #F8FAFC;
    letter-spacing: -0.02em;
}
.fq-brand-title span {
    color: #22D3EE;
}
.fq-brand-sub {
    font-size: 0.78rem;
    color: #94A3B8;
    margin-top: 0.12rem;
}

/* Key / status pills */
.fq-status-ok, .fq-status-warn {
    font-size: 0.78rem;
    font-weight: 600;
    padding: 0.35rem 0.65rem;
    border-radius: 8px;
    margin: 0.35rem 0 0.65rem 0;
}
.fq-status-ok {
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(16, 185, 129, 0.42);
    color: #6EE7B7;
}
.fq-status-warn {
    background: rgba(245, 158, 11, 0.14);
    border: 1px solid rgba(245, 158, 11, 0.45);
    color: #FCD34D;
}

/* Tactile buttons */
.stButton > button {
    background: rgba(15, 34, 68, 0.92);
    color: #F1F5F9;
    border: 1px solid rgba(56, 189, 248, 0.32);
    border-radius: 12px;
    font-weight: 600;
    transition: all 0.18s ease;
    text-align: left;
    padding: 0.65rem 0.95rem;
}
.stButton > button:hover {
    background: rgba(22, 52, 102, 0.98);
    border-color: #22D3EE;
    color: #FFFFFF;
    transform: translateY(-1px);
    box-shadow: 0 8px 20px rgba(34, 211, 238, 0.18);
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #06B6D4 0%, #2563EB 100%);
    border: 1px solid rgba(165, 243, 252, 0.45);
    color: #FFFFFF;
    font-weight: 700;
    text-align: center;
    box-shadow: 0 8px 24px rgba(6, 182, 212, 0.30);
}
.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #22D3EE 0%, #3B82F6 100%);
    box-shadow: 0 10px 28px rgba(34, 211, 238, 0.40);
}

/* Text inputs & areas */
.stTextArea textarea, .stTextInput input {
    background-color: rgba(8, 19, 40, 0.92) !important;
    border: 1px solid rgba(56, 189, 248, 0.30) !important;
    border-radius: 12px !important;
    color: #F8FAFC !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: #22D3EE !important;
    box-shadow: 0 0 0 2px rgba(34, 211, 238, 0.22) !important;
}

/* Section headers */
.fq-section-label {
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: #7DD3FC;
    margin: 1rem 0 0.45rem 0;
}

/* Empty state card */
.fq-empty {
    background: rgba(13, 27, 54, 0.85);
    border: 1px dashed rgba(56, 189, 248, 0.45);
    border-radius: 16px;
    padding: 1.4rem 1.6rem;
    margin: 0.75rem 0 1rem 0;
}
.fq-empty h3 {
    margin: 0 0 0.35rem 0;
    color: #F8FAFC;
    font-size: 1.15rem;
}
.fq-empty p {
    margin: 0;
    color: #CBD5E1;
    font-size: 0.94rem;
    line-height: 1.5;
}

/* Result: Grounded Answer Card */
.fq-answer-card {
    background: linear-gradient(145deg, rgba(8, 38, 48, 0.94) 0%, rgba(12, 29, 58, 0.95) 100%);
    border: 1px solid rgba(16, 185, 129, 0.45);
    border-left: 5px solid #10B981;
    border-radius: 16px;
    padding: 1.35rem 1.55rem;
    margin: 0.85rem 0 1rem 0;
    box-shadow: 0 14px 34px rgba(2, 8, 23, 0.42);
}
.fq-card-tag {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.73rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
    margin-bottom: 0.7rem;
}
.fq-tag-grounded {
    color: #6EE7B7;
    background: rgba(16, 185, 129, 0.16);
    border: 1px solid rgba(16, 185, 129, 0.45);
}
.fq-tag-abstain {
    color: #FDE68A;
    background: rgba(245, 158, 11, 0.20);
    border: 1px solid rgba(245, 158, 11, 0.55);
}
.fq-answer-text {
    color: #F8FAFC;
    font-size: 1.04rem;
    line-height: 1.65;
    font-weight: 450;
}

/* Result: Amber Abstention Banner */
.fq-abstain-card {
    background: linear-gradient(145deg, rgba(66, 38, 6, 0.90) 0%, rgba(36, 26, 22, 0.94) 100%);
    border: 1px solid rgba(245, 158, 11, 0.62);
    border-left: 6px solid #F59E0B;
    border-radius: 16px;
    padding: 1.35rem 1.55rem;
    margin: 0.85rem 0 1rem 0;
    box-shadow: 0 14px 34px rgba(2, 8, 23, 0.44);
}
.fq-abstain-title {
    font-size: 1.2rem;
    font-weight: 800;
    color: #FDE68A;
    margin: 0.1rem 0 0.55rem 0;
}
.fq-abstain-text {
    color: #FEF3C7;
    font-size: 1rem;
    line-height: 1.6;
}

/* Citation badges */
.fq-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin: 0.4rem 0 1rem 0;
}
.fq-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem;
    font-weight: 700;
    color: #041225;
    background: linear-gradient(135deg, #22D3EE 0%, #38BDF8 100%);
    padding: 0.3rem 0.78rem;
    border-radius: 999px;
    box-shadow: 0 4px 14px rgba(34, 211, 238, 0.28);
}

/* Highlighted verbatim excerpt boxes */
.fq-excerpt-box {
    background: rgba(9, 20, 42, 0.95);
    border: 1px solid rgba(250, 204, 21, 0.38);
    border-left: 4px solid #FACC15;
    border-radius: 12px;
    padding: 0.95rem 1.15rem;
    margin-bottom: 0.65rem;
}
.fq-excerpt-meta {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.45rem;
    margin-bottom: 0.45rem;
}
.fq-excerpt-doc {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    color: #7DD3FC;
    background: rgba(56, 189, 248, 0.14);
    border: 1px solid rgba(56, 189, 248, 0.34);
    border-radius: 6px;
    padding: 0.14rem 0.5rem;
}
.fq-verify-exact {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    color: #6EE7B7;
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(16, 185, 129, 0.35);
    border-radius: 6px;
    padding: 0.14rem 0.5rem;
}
.fq-verify-norm {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    color: #FCD34D;
    background: rgba(245, 158, 11, 0.14);
    border: 1px solid rgba(245, 158, 11, 0.35);
    border-radius: 6px;
    padding: 0.14rem 0.5rem;
}
.fq-excerpt-quote {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.87rem;
    line-height: 1.6;
    color: #FEF9C3;
    white-space: pre-wrap;
    word-break: break-word;
}

/* Highlighted raw document viewer */
.fq-doc-viewer {
    background: rgba(5, 13, 29, 0.96);
    border: 1px solid rgba(56, 189, 248, 0.24);
    border-radius: 10px;
    padding: 0.95rem 1.05rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.80rem;
    line-height: 1.6;
    color: #E2E8F0;
    white-space: pre-wrap;
    word-break: break-word;
    max-height: 360px;
    overflow-y: auto;
}
.fq-mark {
    background: rgba(250, 204, 21, 0.30);
    color: #FEF08A;
    border-radius: 4px;
    padding: 0.05rem 0.22rem;
    border-bottom: 2px solid #FACC15;
}

/* Query meta footer */
.fq-meta-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 0.9rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    color: #94A3B8;
    margin-top: 0.65rem;
    padding-top: 0.55rem;
    border-top: 1px solid rgba(148, 163, 184, 0.18);
}

/* Document roster cards */
.fq-roster-card {
    background: rgba(12, 26, 52, 0.90);
    border: 1px solid rgba(56, 189, 248, 0.26);
    border-radius: 12px;
    padding: 0.8rem 1rem;
    margin-bottom: 0.55rem;
}
.fq-roster-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.2rem;
}
.fq-roster-id {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem;
    font-weight: 700;
    color: #22D3EE;
}
.fq-roster-src {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    color: #CBD5E1;
    background: rgba(148, 163, 184, 0.16);
    border-radius: 999px;
    padding: 0.1rem 0.5rem;
    text-transform: uppercase;
}
.fq-roster-title {
    font-weight: 600;
    color: #F8FAFC;
    font-size: 0.92rem;
}
.fq-roster-stats {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: #94A3B8;
    margin-top: 0.18rem;
}

/* Tab styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.5rem;
    background: rgba(8, 19, 40, 0.65);
    padding: 0.38rem;
    border-radius: 14px;
    border: 1px solid rgba(56, 189, 248, 0.20);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    padding: 0.5rem 1rem;
    color: #CBD5E1;
    font-weight: 600;
}
.stTabs [aria-selected="true"] {
    background: rgba(34, 211, 238, 0.18) !important;
    color: #F8FAFC !important;
    border: 1px solid rgba(34, 211, 238, 0.45) !important;
}

/* Expander styling */
[data-testid="stExpander"] {
    background: rgba(10, 22, 46, 0.80);
    border: 1px solid rgba(56, 189, 248, 0.24);
    border-radius: 12px;
}
</style>
"""

st.markdown(BOLD_THEME_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------
def _init_state() -> None:
    if "documents" not in st.session_state:
        # Read existing files directly from ./evidence/ without creating any dummy files.
        st.session_state.documents = load_evidence_from_dir(EVIDENCE_DIR)
    if "history" not in st.session_state:
        st.session_state.history = []  # list[QueryResult]
    if "active_result" not in st.session_state:
        st.session_state.active_result = None  # QueryResult | None
    if "question_input" not in st.session_state:
        st.session_state.question_input = ""
    if "run_pending_query" not in st.session_state:
        st.session_state.run_pending_query = False
    if "api_key_input" not in st.session_state:
        st.session_state.api_key_input = ""
    if "uploaded_fingerprints" not in st.session_state:
        st.session_state.uploaded_fingerprints = set()
    if "last_error" not in st.session_state:
        st.session_state.last_error = None
    if "evidence_notice" not in st.session_state:
        st.session_state.evidence_notice = None


def _get_effective_api_key() -> str:
    manual = (st.session_state.get("api_key_input") or "").strip()
    if manual:
        return manual
    return (os.environ.get("GEMINI_API_KEY") or "").strip()


def _select_sample_question(question_text: str) -> None:
    st.session_state.question_input = question_text
    st.session_state.run_pending_query = True
    st.session_state.last_error = None


def _load_sample_case() -> None:
    st.session_state.documents = get_sample_case_documents()
    st.session_state.active_result = None
    st.session_state.last_error = None
    st.session_state.uploaded_fingerprints = set()


def _reload_from_disk() -> None:
    st.session_state.documents = load_evidence_from_dir(EVIDENCE_DIR)
    st.session_state.active_result = None
    st.session_state.last_error = None
    st.session_state.uploaded_fingerprints = set()


def _clear_documents() -> None:
    st.session_state.documents = []
    st.session_state.active_result = None
    st.session_state.last_error = None
    st.session_state.uploaded_fingerprints = set()


def _remove_document(doc_id: str) -> None:
    st.session_state.documents = [d for d in st.session_state.documents if d.doc_id != doc_id]
    if st.session_state.active_result is not None:
        st.session_state.active_result = None


def _execute_query(question_text: str) -> None:
    api_key = _get_effective_api_key()
    docs: list[EvidenceDocument] = st.session_state.documents
    st.session_state.last_error = None

    if not docs:
        st.session_state.last_error = (
            "No evidence documents are currently loaded. Add files in the "
            "'Upload & Add Evidence' tab, place them in ./evidence/, or click 'Load Sample Case'."
        )
        return
    if not api_key:
        st.session_state.last_error = (
            "Missing GEMINI_API_KEY. Enter your Gemini API key in the sidebar or set the "
            "GEMINI_API_KEY environment variable."
        )
        return
    if not question_text.strip():
        st.session_state.last_error = "Please enter an investigative question first."
        return

    with st.spinner("Analyzing all evidence documents in a single Gemini 2.5 Flash pass..."):
        try:
            result = query_forensic_evidence(
                question=question_text,
                documents=docs,
                api_key=api_key,
            )
            st.session_state.active_result = result
            st.session_state.history.insert(0, result)
        except Exception as exc:
            st.session_state.last_error = f"Query failed: {exc}"


_init_state()

# Process a queued sample-button click right before rendering main content
if st.session_state.run_pending_query:
    st.session_state.run_pending_query = False
    _execute_query(st.session_state.question_input)

documents: list[EvidenceDocument] = st.session_state.documents
active_result: QueryResult | None = st.session_state.active_result
active_citations = set(active_result.response.citations) if active_result else set()
active_excerpts = active_result.response.exact_excerpts if active_result else []

# ---------------------------------------------------------------------------
# Sidebar: API Key + Evidence Controls + Expandable Evidence File Viewer
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="fq-brand">
            <div class="fq-brand-title">🔎 Forensic<span>Query</span></div>
            <div class="fq-brand-sub">Single-pass • Zero-hallucination • Verbatim proof</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("**Gemini API Configuration**")
    st.text_input(
        "GEMINI_API_KEY",
        type="password",
        key="api_key_input",
        placeholder="Paste key or set env var",
        help="Falls back automatically to os.environ.get('GEMINI_API_KEY').",
    )

    manual_key = (st.session_state.api_key_input or "").strip()
    env_key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if manual_key:
        st.markdown('<div class="fq-status-ok">✓ Using sidebar GEMINI_API_KEY</div>', unsafe_allow_html=True)
    elif env_key:
        st.markdown('<div class="fq-status-ok">✓ Using GEMINI_API_KEY from environment</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="fq-status-warn">⚠ Add GEMINI_API_KEY to run queries</div>', unsafe_allow_html=True)

    st.divider()

    st.markdown("**Evidence Corpus**")
    total_chars = sum(d.char_count for d in documents)
    st.caption(f"{len(documents)} document(s) loaded • {total_chars:,} chars in context")

    c1, c2 = st.columns(2)
    with c1:
        st.button(
            "⚡ Sample Case",
            on_click=_load_sample_case,
            use_container_width=True,
            help="Loads Case FQ-2026-884 (DOC-01 to DOC-05) in memory for instant testing — no files created on disk.",
        )
    with c2:
        st.button(
            "↻ ./evidence/",
            on_click=_reload_from_disk,
            use_container_width=True,
            help="Reads all supported text files directly from ./evidence/.",
        )

    if documents:
        st.button("Clear Loaded Evidence", on_click=_clear_documents, use_container_width=True)

    st.divider()
    st.markdown("**Inspect Evidence Files**")
    if not documents:
        st.info("No evidence files loaded yet. Upload/paste files in the main panel or click **Sample Case** above.")
    else:
        for doc in documents:
            is_cited = doc.doc_id in active_citations
            label = f"{'📌 ' if is_cited else '📄 '}{doc.doc_id} — {doc.title}"
            with st.expander(label, expanded=is_cited and len(active_citations) <= 2):
                st.caption(f"Source: `{doc.source}` • {doc.line_count} lines • {doc.char_count:,} chars")
                doc_html = build_highlighted_html(doc.content, active_excerpts if is_cited else [])
                st.markdown(f'<div class="fq-doc-viewer">{doc_html}</div>', unsafe_allow_html=True)
                st.button(
                    f"Remove {doc.doc_id}",
                    key=f"sb_rm_{doc.doc_id}",
                    on_click=_remove_document,
                    args=(doc.doc_id,),
                    use_container_width=True,
                )


# ---------------------------------------------------------------------------
# Main Area: Hero Banner
# ---------------------------------------------------------------------------
total_chars_main = sum(d.char_count for d in documents)
st.markdown(
    f"""
    <div class="fq-hero">
        <div class="fq-hero-kicker">EVIDENCE-GROUNDED INVESTIGATIVE AI</div>
        <h1>ForensicQuery — Evidence-Grounded Investigative Assistant</h1>
        <p class="fq-hero-sub">
            Upload, paste, or load case files directly from <code>./evidence/</code>, then interrogate
            the entire record in a single verified pass with verbatim citations and strict abstention.
        </p>
        <div class="fq-pill-row">
            <span class="fq-pill">Model: <strong>{MODEL_NAME}</strong></span>
            <span class="fq-pill">Temperature: <strong>{TEMPERATURE}</strong></span>
            <span class="fq-pill">Loaded Docs: <strong>{len(documents)}</strong></span>
            <span class="fq-pill">Context Size: <strong>{total_chars_main:,} chars</strong></span>
            <span class="fq-pill">Mode: <strong>Single-Call / No RAG</strong></span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Main Workspace Tabs
# ---------------------------------------------------------------------------
tab_investigate, tab_evidence = st.tabs(["🔍 Investigate", "📂 Upload & Add Evidence"])

with tab_investigate:
    if not documents:
        st.markdown(
            """
            <div class="fq-empty">
                <h3>Ready for Evidence</h3>
                <p>
                    No files were found inside <code>./evidence/</code> yet. Switch to the
                    <strong>Upload &amp; Add Evidence</strong> tab to drop in your own documents or paste text,
                    or click <strong>Load Test Case (FQ-2026-884)</strong> below to load the 5-document sample
                    in memory and try all 4 test prompts right away.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        col_empty_a, col_empty_b = st.columns([1, 2])
        with col_empty_a:
            st.button(
                "⚡ Load Test Case (FQ-2026-884)",
                type="primary",
                on_click=_load_sample_case,
                use_container_width=True,
            )

    # Question Input Form
    st.markdown('<div class="fq-section-label">Ask an Investigative Question</div>', unsafe_allow_html=True)
    with st.form("query_form", clear_on_submit=False):
        question_val = st.text_area(
            "Question",
            key="question_input",
            label_visibility="collapsed",
            height=96,
            placeholder="e.g., Who entered Cold Storage Vault B while the cameras were offline?",
        )
        f_col1, f_col2 = st.columns([1, 3])
        with f_col1:
            submitted = st.form_submit_button("🔎 Analyze Evidence", type="primary", use_container_width=True)
        with f_col2:
            st.caption(
                "All loaded documents are sent together in **one** `generate_content` call "
                "using Pydantic structured output (`abstained`, `answer`, `citations`, `exact_excerpts`)."
            )

    if submitted:
        _execute_query(question_val)
        st.rerun()

    # 4 Clickable Sample Test Buttons
    st.markdown('<div class="fq-section-label">Sample Test Questions (Click to Run)</div>', unsafe_allow_html=True)
    b_row1 = st.columns(2)
    b_row2 = st.columns(2)
    btn_slots = [b_row1[0], b_row1[1], b_row2[0], b_row2[1]]
    for idx, ((q_text, q_tag), slot) in enumerate(zip(SAMPLE_TEST_QUESTIONS, btn_slots)):
        with slot:
            st.button(
                f"{q_text}\n[{q_tag}]",
                key=f"sample_btn_{idx}",
                on_click=_select_sample_question,
                args=(q_text,),
                use_container_width=True,
            )

    # Inline error feedback
    if st.session_state.last_error:
        st.error(st.session_state.last_error)

    # Results Display
    current_result: QueryResult | None = st.session_state.active_result
    if current_result is not None:
        resp = current_result.response
        st.markdown(
            f'<div class="fq-section-label">Analysis Result — “{html.escape(current_result.question)}”</div>',
            unsafe_allow_html=True,
        )

        if resp.abstained:
            # Amber warning banner
            st.markdown(
                f"""
                <div class="fq-abstain-card">
                    <span class="fq-card-tag fq-tag-abstain">⚠ ABSTAINED</span>
                    <div class="fq-abstain-title">Insufficient Evidence — Abstained</div>
                    <div class="fq-abstain-text">{html.escape(resp.answer)}</div>
                    <div class="fq-meta-strip">
                        <span>Model: {html.escape(current_result.model_name)}</span>
                        <span>Docs checked: {current_result.doc_count}</span>
                        <span>Citations: []</span>
                        <span>Excerpts: []</span>
                        <span>Latency: {current_result.latency_seconds:.2f}s</span>
                        <span>Time: {current_result.timestamp}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            # Grounded answer card
            st.markdown(
                f"""
                <div class="fq-answer-card">
                    <span class="fq-card-tag fq-tag-grounded">✓ GROUNDED IN EVIDENCE</span>
                    <div class="fq-answer-text">{html.escape(resp.answer)}</div>
                    <div class="fq-meta-strip">
                        <span>Model: {html.escape(current_result.model_name)}</span>
                        <span>Docs checked: {current_result.doc_count}</span>
                        <span>Context: {current_result.context_chars:,} chars</span>
                        <span>Latency: {current_result.latency_seconds:.2f}s</span>
                        <span>Time: {current_result.timestamp}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Citation Badges
            if resp.citations:
                st.markdown('<div class="fq-section-label">Citations</div>', unsafe_allow_html=True)
                badges_html = "".join(
                    f'<span class="fq-badge">📄 {html.escape(cid)}</span>' for cid in resp.citations
                )
                st.markdown(f'<div class="fq-badges">{badges_html}</div>', unsafe_allow_html=True)

            # Highlighted Verbatim Excerpt Boxes
            if current_result.excerpt_checks:
                st.markdown(
                    '<div class="fq-section-label">Verbatim Supporting Excerpts</div>',
                    unsafe_allow_html=True,
                )
                for check in current_result.excerpt_checks:
                    doc_pills = "".join(
                        f'<span class="fq-excerpt-doc">{html.escape(d)}</span>'
                        for d in check.matched_doc_ids
                    )
                    if check.status == "exact":
                        verify_pill = '<span class="fq-verify-exact">✓ Exact verbatim match</span>'
                    elif check.status == "normalized":
                        verify_pill = '<span class="fq-verify-norm">~ Whitespace-normalized match</span>'
                    else:
                        verify_pill = '<span class="fq-verify-norm">⚠ Verify manually in source</span>'

                    st.markdown(
                        f"""
                        <div class="fq-excerpt-box">
                            <div class="fq-excerpt-meta">
                                {doc_pills}
                                {verify_pill}
                            </div>
                            <div class="fq-excerpt-quote">“{html.escape(check.excerpt)}”</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            # Interactive inline-highlighted cited documents
            cited_docs = [d for d in documents if d.doc_id in set(resp.citations)]
            if cited_docs:
                st.markdown(
                    '<div class="fq-section-label">Inspect Cited Source Documents (Proof Highlighted)</div>',
                    unsafe_allow_html=True,
                )
                for cdoc in cited_docs:
                    with st.expander(f"📌 {cdoc.doc_id} — {cdoc.title}", expanded=False):
                        highlighted = build_highlighted_html(cdoc.content, resp.exact_excerpts)
                        st.markdown(
                            f'<div class="fq-doc-viewer">{highlighted}</div>',
                            unsafe_allow_html=True,
                        )

        with st.expander("View Raw Structured JSON Response", expanded=False):
            st.json(resp.model_dump())

    # Session Investigation History
    if len(st.session_state.history) > 1:
        st.markdown('<div class="fq-section-label">Session Investigation Log</div>', unsafe_allow_html=True)
        for h_idx, h_res in enumerate(st.session_state.history[:10]):
            badge = "⚠ ABSTAINED" if h_res.response.abstained else f"✓ {', '.join(h_res.response.citations) or 'GROUNDED'}"
            short_q = h_res.question if len(h_res.question) <= 88 else h_res.question[:85] + "..."
            if st.button(
                f"[{h_res.timestamp}] {badge} — {short_q}",
                key=f"hist_btn_{h_idx}",
                use_container_width=True,
            ):
                st.session_state.active_result = h_res
                st.session_state.question_input = h_res.question
                st.rerun()


with tab_evidence:
    st.markdown(
        '<div class="fq-section-label">Add Your Own Evidence Files</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "Upload plain-text evidence files (`.txt`, `.md`, `.csv`, `.json`, `.log`, `.tsv`) or paste raw "
        "reports below. Multi-document bundles using `[DOC-01 | TITLE]` headers are split automatically."
    )

    if st.session_state.evidence_notice:
        st.success(st.session_state.evidence_notice)
        st.session_state.evidence_notice = None

    ext_list = [e.lstrip(".") for e in sorted(SUPPORTED_EXTENSIONS)]
    uploaded_files = st.file_uploader(
        "Upload evidence files",
        type=ext_list,
        accept_multiple_files=True,
        help="Uploaded documents live only in your active browser session.",
    )
    if uploaded_files:
        added_count = 0
        existing_ids = {d.doc_id for d in st.session_state.documents}
        for up_file in uploaded_files:
            raw_bytes = up_file.getvalue()
            fp = f"{up_file.name}:{len(raw_bytes)}:{hash(raw_bytes)}"
            if fp in st.session_state.uploaded_fingerprints:
                continue
            parsed_doc = parse_uploaded_file(
                filename=up_file.name,
                raw_bytes=raw_bytes,
                fallback_index=len(st.session_state.documents) + 1,
                existing_ids=existing_ids,
            )
            if parsed_doc is not None:
                st.session_state.documents.append(parsed_doc)
                existing_ids.add(parsed_doc.doc_id)
                st.session_state.uploaded_fingerprints.add(fp)
                added_count += 1
        if added_count:
            st.session_state.evidence_notice = (
                f"Added {added_count} uploaded evidence document(s). "
                "Switch to **Investigate** to ask questions!"
            )
            st.rerun()

    st.divider()
    st.markdown('<div class="fq-section-label">Paste Evidence Text (Single Doc or Multi-Doc Bundle)</div>', unsafe_allow_html=True)
    with st.form("paste_evidence_form", clear_on_submit=True):
        p_col1, p_col2 = st.columns([1, 2])
        with p_col1:
            custom_id = st.text_input("Document ID (optional)", placeholder="e.g., DOC-06")
        with p_col2:
            custom_title = st.text_input("Title (optional)", placeholder="e.g., Gate Guard Log")
        pasted_text = st.text_area(
            "Paste evidence text",
            height=190,
            placeholder=(
                "[DOC-01 | INCIDENT REPORT]\nPaste one document, or paste multiple documents "
                "with [DOC-XX | TITLE] headers to split them automatically..."
            ),
        )
        add_pasted = st.form_submit_button("➕ Add Evidence to Active Case", type="primary")

    if add_pasted:
        if not pasted_text.strip():
            st.warning("Paste some evidence text before clicking Add.")
        else:
            existing_ids = {d.doc_id for d in st.session_state.documents}
            new_docs = parse_pasted_evidence(
                raw_text=pasted_text,
                custom_id=custom_id,
                custom_title=custom_title,
                existing_ids=existing_ids,
            )
            st.session_state.documents.extend(new_docs)
            st.session_state.evidence_notice = (
                f"Added {len(new_docs)} document(s): {', '.join(d.doc_id for d in new_docs)}"
            )
            st.rerun()

    st.divider()
    st.markdown(f'<div class="fq-section-label">Active Evidence Roster ({len(documents)} Documents)</div>', unsafe_allow_html=True)

    r_col1, r_col2, r_col3 = st.columns([1, 1, 1])
    with r_col1:
        st.button("⚡ Load Sample Case (FQ-2026-884)", on_click=_load_sample_case, use_container_width=True, key="tab_sample")
    with r_col2:
        st.button("↻ Reload from ./evidence/", on_click=_reload_from_disk, use_container_width=True, key="tab_reload")
    with r_col3:
        st.button("🗑 Clear All", on_click=_clear_documents, use_container_width=True, key="tab_clear", disabled=not documents)

    if not documents:
        st.info("No evidence documents loaded yet.")
    else:
        for doc in documents:
            col_info, col_act = st.columns([5, 1])
            with col_info:
                st.markdown(
                    f"""
                    <div class="fq-roster-card">
                        <div class="fq-roster-top">
                            <span class="fq-roster-id">{html.escape(doc.doc_id)}</span>
                            <span class="fq-roster-src">{html.escape(doc.source)}</span>
                        </div>
                        <div class="fq-roster-title">{html.escape(doc.title)}</div>
                        <div class="fq-roster-stats">{doc.line_count} lines • {doc.char_count:,} chars</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with col_act:
                st.button(
                    "Remove",
                    key=f"roster_rm_{doc.doc_id}",
                    on_click=_remove_document,
                    args=(doc.doc_id,),
                    use_container_width=True,
                )
