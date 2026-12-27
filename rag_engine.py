import os
import re
import tempfile
from typing import Any, Dict, List, Tuple

from google import genai
from google.genai import types
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
DEFAULT_LLM_MODEL = "gemini-3.5-flash-lite"

SYSTEM_PROMPT = (
    "أنت مساعد تقني صارم. أجب فقط من السياق المرفق وباللغة التي يسأل بها المستخدم "
    "(أو العربية الواضحة مع الإبقاء على المصطلحات البرمجية الإنجليزية كما هي). "
    "إذا لم تتوفر المعلومة في السياق، قل حرفياً: "
    "\"المعلومة غير متوفرة في الملفات المرفقة.\" "
    "عند الاستناد إلى معلومة، اذكر اسم الملف المرجع بين قوسين مربعين مثل [Chapter 11.pdf] "
    "ولا تستخدم ترقيماً مثل [المصدر 1]."
)

_EMBEDDINGS: HuggingFaceEmbeddings | None = None


def _get_embeddings() -> HuggingFaceEmbeddings:
    global _EMBEDDINGS
    if _EMBEDDINGS is None:
        _EMBEDDINGS = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
    return _EMBEDDINGS


def _contains_arabic(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06FF]", text))


def _translate_query_for_retrieval(
    question: str,
    api_key: str,
    model_name: str = DEFAULT_LLM_MODEL,
) -> str:
    if not _contains_arabic(question):
        return question

    try:
        client = genai.Client(api_key=api_key.strip())
        resp = client.models.generate_content(
            model=model_name,
            contents=(
                "Translate the following user question into concise English search "
                "keywords for retrieving technical/textbook passages. "
                "Return ONLY the keywords, no explanation.\n\n"
                f"Question: {question}"
            ),
            config=types.GenerateContentConfig(temperature=0.0),
        )
        translated = (resp.text or "").strip()
        return translated or question
    except Exception:
        return question


def build_vector_store(uploaded_files) -> Tuple[FAISS, int]:
    all_docs = []

    with tempfile.TemporaryDirectory() as tmp_dir:
        for uploaded_file in uploaded_files:
            file_name = uploaded_file.name
            ext = os.path.splitext(file_name)[1].lower()
            tmp_path = os.path.join(tmp_dir, file_name)

            with open(tmp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            if ext == ".pdf":
                loader = PyPDFLoader(tmp_path)
                docs = loader.load()
            else:
                loader = TextLoader(tmp_path, encoding="utf-8", autodetect_encoding=True)
                docs = loader.load()

            for doc in docs:
                doc.metadata = dict(doc.metadata or {})
                doc.metadata["source_name"] = file_name

            all_docs.extend(docs)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=900,
        chunk_overlap=150,
    )
    chunks = splitter.split_documents(all_docs)

    embeddings = _get_embeddings()
    vector_store = FAISS.from_documents(chunks, embeddings)
    return vector_store, len(chunks)


def answer_question(
    vector_store: FAISS | None,
    question: str,
    api_key: str,
    max_distance: float = 1.35,
    k: int = 5,
    model_name: str = DEFAULT_LLM_MODEL,
) -> Tuple[str, List[Dict[str, Any]]]:
    if not vector_store:
        return "ارفع الملفات واضغط معالجة الملفات أولاً.", []
    if not api_key or not api_key.strip():
        return "يرجى إدخال GEMINI_API_KEY أولاً.", []

    search_query = _translate_query_for_retrieval(
        question=question,
        api_key=api_key,
        model_name=model_name,
    )

    docs_and_scores = vector_store.similarity_search_with_score(search_query, k=k)
    filtered = [
        (doc, score) for doc, score in docs_and_scores if score <= max_distance
    ]

    if not filtered:
        return "المعلومة غير متوفرة في الملفات المرفقة.", []

    context_parts = []
    sources: List[Dict[str, Any]] = []

    for doc, score in filtered:
        meta = doc.metadata or {}
        source_name = meta.get("source_name") or meta.get("source") or "ملف غير معروف"
        raw_page = meta.get("page")
        page_num = raw_page + 1 if isinstance(raw_page, int) else None
        page_label = f"صفحة {page_num}" if page_num is not None else ""

        header = (
            f"[{source_name}"
            + (f" - {page_label}" if page_label else "")
            + f" | dist={score:.3f}]"
        )
        context_parts.append(f"{header}\n{doc.page_content}")

        sources.append(
            {
                "source_name": source_name,
                "page": page_num,
                "score": round(float(score), 3),
                "snippet": " ".join(doc.page_content.split())[:300],
            }
        )

    client = genai.Client(api_key=api_key.strip())
    resp = client.models.generate_content(
        model=model_name,
        contents=(
            "السياق:\n"
            + "\n---\n".join(context_parts)
            + f"\n\nالسؤال:\n{question}"
        ),
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.1,
        ),
    )

    reply = (resp.text or "").strip() or "المعلومة غير متوفرة في الملفات المرفقة."
    return reply, sources