import os
import streamlit as st
from dotenv import load_dotenv
from rag_engine import DEFAULT_LLM_MODEL, answer_question, build_vector_store

def get_gemini_api_key() -> str:
    try:
        key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        key = ""
    return (key or os.getenv("GEMINI_API_KEY", "")).strip()

api_key = get_gemini_api_key()
if not api_key:
    st.error("المفتاح غير مضبوط على السيرفر. أضف GEMINI_API_KEY في Streamlit Secrets.")
    st.stop()

load_dotenv()
st.set_page_config(
    page_title="اعطيني ملفاتك عشان اساعدك",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap');

    :root {
        --bg-0: #070b14;
        --bg-1: #0d1424;
        --glass: rgba(18, 28, 48, 0.72);
        --glass-strong: rgba(23, 36, 62, 0.9);
        --border: rgba(148, 180, 255, 0.16);
        --accent: #6ea8fe;
        --accent-2: #8b5cf6;
        --text: #eef3ff;
        --muted: #98a8c7;
    }

    html, body, .stApp {
        font-family: 'IBM Plex Sans Arabic', 'Inter', sans-serif;
        background:
            radial-gradient(circle at 12% 8%, rgba(110, 168, 254, 0.14), transparent 36%),
            radial-gradient(circle at 88% 18%, rgba(139, 92, 246, 0.13), transparent 40%),
            linear-gradient(180deg, var(--bg-0) 0%, var(--bg-1) 100%);
        color: var(--text);
    }

    /* إخفاء شريط Streamlit العلوي الزائد مع الإبقاء على زر السايدبار */
    header[data-testid="stHeader"] {
        background: transparent;
    }
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 6.5rem;
        max-width: 1120px;
    }

    /* الشريط الجانبي */
    section[data-testid="stSidebar"] {
        background: rgba(10, 16, 30, 0.88);
        border-left: 1px solid var(--border);
        backdrop-filter: blur(16px);
    }
    section[data-testid="stSidebar"] * {
        direction: rtl;
        text-align: right;
    }
    section[data-testid="stSidebar"] input[type="password"],
    section[data-testid="stSidebar"] input[type="text"] {
        direction: ltr;
        text-align: left;
        background: rgba(255, 255, 255, 0.04) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
    }

    /* الهيدر العلوي */
    .hero-card {
        background: var(--glass);
        border: 1px solid var(--border);
        border-radius: 20px;
        padding: 1.25rem 1.5rem;
        backdrop-filter: blur(14px);
        box-shadow: 0 18px 45px rgba(0, 0, 0, 0.32);
        margin-bottom: 1.1rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        flex-wrap: wrap;
    }
    .hero-title {
        font-size: 1.45rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.01em;
        direction: rtl;
        unicode-bidi: plaintext;
    }
    .hero-sub {
        color: var(--muted);
        font-size: 0.9rem;
        margin: 0.25rem 0 0 0;
        direction: rtl;
        unicode-bidi: plaintext;
    }
    .stats-row {
        display: flex;
        gap: 0.6rem;
        flex-wrap: wrap;
    }
    .stat-pill {
        background: rgba(110, 168, 254, 0.1);
        border: 1px solid rgba(110, 168, 254, 0.25);
        color: #dce9ff;
        padding: 0.4rem 0.8rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 500;
    }

    /* رسائل الشات */
    [data-testid="stChatMessage"] {
        background: var(--glass);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 0.95rem 1.15rem;
        margin-bottom: 0.75rem;
        backdrop-filter: blur(10px);
    }
    .stMarkdown, .stMarkdown p, .stMarkdown li,
    [data-testid="stChatMessageContent"] {
        direction: rtl;
        unicode-bidi: plaintext;
        text-align: right;
        line-height: 1.75;
    }
    [data-testid="stChatMessageContent"] code,
    [data-testid="stChatMessageContent"] pre {
        direction: ltr;
        unicode-bidi: isolate;
        text-align: left;
        border-radius: 10px;
    }

    /* شارات المصادر */
    .source-chips {
        display: flex;
        flex-wrap: wrap;
        gap: 0.45rem;
        margin-top: 0.55rem;
        direction: rtl;
    }
    .source-chip {
        background: rgba(139, 92, 246, 0.14);
        border: 1px solid rgba(139, 92, 246, 0.35);
        color: #e9dfff;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        direction: ltr;
    }

    /* صندوق الإدخال السفلي */
    [data-testid="stChatInput"] {
        background: transparent;
    }
    [data-testid="stChatInput"] textarea {
        direction: rtl;
        unicode-bidi: plaintext;
        text-align: right;
        background: var(--glass-strong) !important;
        border: 1px solid rgba(110, 168, 254, 0.32) !important;
        border-radius: 16px !important;
        color: var(--text) !important;
    }

    /* الأزرار */
    .stButton > button {
        border-radius: 12px !important;
        border: 1px solid var(--border) !important;
        font-weight: 600 !important;
        transition: transform 0.15s ease, border-color 0.15s ease;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        border-color: var(--accent) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

for key, default in [
    ("vector_store", None),
    ("chunk_count", 0),
    ("indexed_files", []),
    ("messages", []),
]:
    if key not in st.session_state:
        st.session_state[key] = default


def _group_sources(sources):
    grouped = {}
    for src in sources or []:
        name = src["source_name"]
        grouped.setdefault(name, {"pages": [], "scores": [], "snippets": []})
        if src.get("page") is not None:
            grouped[name]["pages"].append(src["page"])
        grouped[name]["scores"].append(src["score"])
        grouped[name]["snippets"].append(src["snippet"])
    return grouped


def _render_sources(sources):
    grouped = _group_sources(sources)
    if not grouped:
        return

    chips_html = "".join(
        f"<span class='source-chip'>{name}"
        + (f" · p.{','.join(map(str, sorted(set(info['pages']))))}" if info["pages"] else "")
        + "</span>"
        for name, info in grouped.items()
    )
    st.markdown(f"<div class='source-chips'>{chips_html}</div>", unsafe_allow_html=True)

    with st.expander("تفاصيل المصادر والمسافات"):
        for name, info in grouped.items():
            pages = sorted(set(info["pages"]))
            pages_txt = f" — صفحات: {', '.join(map(str, pages))}" if pages else ""
            best_dist = min(info["scores"])
            st.markdown(f"**`{name}`**{pages_txt} *(أقرب distance: {best_dist})*")
            st.caption(info["snippets"][0])


# الهيدر العلوي
status_txt = "جاهز للبحث" if st.session_state.vector_store else "بانتظار الملفات"
st.markdown(
    f"""
    <div class="hero-card">
        <div>
            <h1 class="hero-title">اعطيني ملفاتك عشان اساعدك</h1>
            <p class="hero-sub">إجابات موثقة من ملفاتك فقط مع دعم ثنائي اللغة</p>
        </div>
        <div class="stats-row">
            <span class="stat-pill">الحالة: {status_txt}</span>
            <span class="stat-pill">الملفات: {len(st.session_state.indexed_files)}</span>
            <span class="stat-pill">المقاطع: {st.session_state.chunk_count}</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# الشريط الجانبي
with st.sidebar:
    st.markdown("### الإعدادات")
    try:
        secret_key = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    except Exception:
        secret_key = ""
    api_key = secret_key or os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        st.error("GEMINI_API_KEY غير مضبوط في Streamlit Secrets.")
        st.stop()
    model_name = st.text_input("نموذج Gemini", value=DEFAULT_LLM_MODEL)

    st.divider()
    st.markdown("### التحكم بالاسترجاع")
    max_distance = st.slider("حد المسافة (L2)", 0.4, 2.2, 1.75, 0.05)
    top_k = st.slider("عدد المقاطع (k)", 2, 10, 5, 1)

    st.divider()
    st.markdown("### ملفات الجلسة")
    uploaded_files = st.file_uploader(
        "ارفع ملفات PDF / TXT / MD",
        type=["pdf", "txt", "md"],
        accept_multiple_files=True,
    )

    col_a, col_b = st.columns(2)
    with col_a:
        process_clicked = st.button("فهرسة", type="primary", use_container_width=True)
    with col_b:
        clear_clicked = st.button("مسح", use_container_width=True)

    if process_clicked:
        if uploaded_files:
            with st.spinner("جاري فهرسة الملفات..."):
                store, count = build_vector_store(uploaded_files)
                st.session_state.vector_store = store
                st.session_state.chunk_count = count
                st.session_state.indexed_files = [f.name for f in uploaded_files]
                st.session_state.messages = []
            st.success(f"تمت فهرسة {count} مقطع.")
        else:
            st.warning("اختر ملفاً واحداً على الأقل.")

    if clear_clicked:
        st.session_state.vector_store = None
        st.session_state.chunk_count = 0
        st.session_state.indexed_files = []
        st.session_state.messages = []
        st.rerun()

    if st.session_state.indexed_files:
        st.caption("الملفات النشطة:")
        for name in st.session_state.indexed_files:
            st.markdown(f"- `{name}`")

# شاشة الترحيب إذا الشات فاضي
if not st.session_state.messages:
    st.info(
        "ارفع ملفاتك من الشريط الجانبي واضغط **فهرسة**، ثم اسأل بالعربي أو الإنجليزي. "
        "والا ما راح اجاوبك فهمتتت."
    )

# عرض الرسائل
for msg in st.session_state.messages:
    avatar = "🧑🏻‍💻" if msg["role"] == "user" else "🤖"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])
        if msg["role"] == "assistant":
            _render_sources(msg.get("sources", []))

# الإدخال
prompt = st.chat_input("اسأل سؤالاً عن الملفات المرفوعة...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🧑🏻‍💻"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("جاري البحث في الملفات..."):
            reply, sources = answer_question(
                st.session_state.vector_store,
                prompt,
                api_key,
                max_distance=max_distance,
                k=top_k,
                model_name=model_name,
            )
        st.markdown(reply)
        _render_sources(sources)

    st.session_state.messages.append(
        {"role": "assistant", "content": reply, "sources": sources}
    )
