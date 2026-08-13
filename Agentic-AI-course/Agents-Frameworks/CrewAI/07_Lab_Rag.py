import os
import uuid
from typing import Any, Dict, List, Tuple

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ---- Qdrant ----
from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels

# ---- OpenAI ----
from openai import OpenAI, RateLimitError

# =========================
# Config
# =========================
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
COLLECTION = os.getenv("QDRANT_COLLECTION", "docs")
EMBED_MODEL = os.getenv("EMBED_MODEL", "text-embedding-3-small")
CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-4o-mini")

# Internal retrieval count (NOT shown to user)
_INTERNAL_RETRIEVAL_COUNT = 4  # keep small for speed + fewer tokens

oai = OpenAI()  # uses OPENAI_API_KEY
qdrant = QdrantClient(url=QDRANT_URL)


# =========================
# Retry helper for rate limits
# =========================
import time

def with_retry(fn, max_retries: int = 6):
    delay = 0.25
    for _ in range(max_retries):
        try:
            return fn()
        except RateLimitError:
            time.sleep(delay)
            delay = min(delay * 2, 4.0)
    return fn()


# =========================
# Helpers
# =========================
def chunk_text(text: str, size: int = 600, overlap: int = 80) -> List[str]:
    text = (text or "").strip()
    if not text:
        return []
    chunks = []
    i = 0
    n = len(text)
    while i < n:
        j = min(n, i + size)
        chunks.append(text[i:j])
        if j == n:
            break
        i = max(j - overlap, i + 1)
    return chunks


def embed_texts(texts: List[str]) -> List[List[float]]:
    def _call():
        resp = oai.embeddings.create(model=EMBED_MODEL, input=texts)
        return [d.embedding for d in resp.data]
    return with_retry(_call)


def ensure_collection(vector_size: int) -> None:
    names = [c.name for c in qdrant.get_collections().collections]
    if COLLECTION in names:
        return
    qdrant.create_collection(
        collection_name=COLLECTION,
        vectors_config=qmodels.VectorParams(size=vector_size, distance=qmodels.Distance.COSINE),
    )


def ingest_document(doc_id: str, title: str, text: str) -> Dict[str, Any]:
    doc_id = (doc_id or "").strip() or f"doc-{uuid.uuid4().hex[:8]}"
    title = (title or "").strip() or doc_id
    text = (text or "").strip()
    if not text:
        return {"ok": False, "error": "Empty text."}

    chunks = chunk_text(text)
    if not chunks:
        return {"ok": False, "error": "No chunks created."}

    vectors = embed_texts(chunks)
    ensure_collection(vector_size=len(vectors[0]))

    points = []
    for idx, (ch, vec) in enumerate(zip(chunks, vectors)):
        points.append(
            qmodels.PointStruct(
                id=str(uuid.uuid4()),
                vector=vec,
                payload={"doc_id": doc_id, "title": title, "chunk_index": idx, "text": ch},
            )
        )

    qdrant.upsert(collection_name=COLLECTION, points=points)
    return {"ok": True, "doc_id": doc_id, "title": title, "chunks": len(chunks), "collection": COLLECTION}


def retrieve_evidence(question: str) -> List[Dict[str, Any]]:
    question = (question or "").strip()
    if not question:
        return []

    q_vec = embed_texts([question])[0]
    res = qdrant.query_points(
        collection_name=COLLECTION,
        query=q_vec,
        limit=_INTERNAL_RETRIEVAL_COUNT,
        with_payload=True,
    )

    hits = []
    for r in res:
        p = r.payload or {}
        hits.append(
            {
                "score": float(r.score),
                "ref": f"{p.get('doc_id')}:{p.get('chunk_index')}",
                "title": p.get("title"),
                "text": p.get("text") or "",
            }
        )
    return hits


def answer_with_context(question: str, hits: List[Dict[str, Any]]) -> str:
    if not hits:
        return "I couldn’t find relevant context in your ingested documents. Ingest text first, then ask again."

    context = "\n\n".join([f"[{h['ref']}] {h['text']}" for h in hits if h.get("text")])
    context = context[:6000]  # keep bounded

    prompt = (
        "You are a grounded assistant. Answer the question using ONLY the CONTEXT.\n"
        "If the answer is not in the context, say you don't have enough information in the retrieved documents.\n"
        "Cite sources using [doc_id:chunk_index] after claims.\n\n"
        f"QUESTION:\n{question}\n\n"
        f"CONTEXT:\n{context}\n"
    )

    def _call():
        resp = oai.chat.completions.create(
            model=CHAT_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=400,
        )
        return resp.choices[0].message.content

    return with_retry(_call)


def run_rag(question: str) -> Tuple[str, str]:
    question = (question or "").strip()
    if not question:
        return "Please enter a question.", ""

    hits = retrieve_evidence(question)
    answer = answer_with_context(question, hits)

    evidence = "\n\n".join(
        [f"{h['ref']} (score={h['score']:.3f})\n{h['text']}" for h in hits]
    )
    return answer, evidence


# =========================
# Streamlit UI (no K)
# =========================
st.set_page_config(page_title="RAG (Qdrant)", layout="wide")
st.title("RAG (Qdrant) — Simple")

st.caption(f"Qdrant: {QDRANT_URL} | Collection: {COLLECTION}")

tab_ingest, tab_ask = st.tabs(["Ingest", "Ask"])

with tab_ingest:
    st.subheader("Ingest text into Qdrant")
    c1, c2 = st.columns(2)
    with c1:
        doc_id = st.text_input("Doc ID (optional)", value="")
        title = st.text_input("Title (optional)", value="")
    with c2:
        st.write("Paste any notes/policy/docs below and ingest.")

    text = st.text_area("Text", height=220)

    if st.button("Ingest", type="primary"):
        try:
            resp = ingest_document(doc_id, title, text)
            if resp.get("ok"):
                st.success(f"✅ Ingested {resp['chunks']} chunks (doc_id={resp['doc_id']}) into '{resp['collection']}'.")
            else:
                st.error(f"❌ Ingest failed: {resp.get('error')}")
        except Exception as e:
            st.error(f"❌ Error ingesting: {e}")

with tab_ask:
    st.subheader("Ask a question")
    question = st.text_input("Question", value="")

    if st.button("Ask", type="primary"):
        try:
            with st.spinner("Retrieving and answering..."):
                answer, evidence = run_rag(question)
            st.markdown("### Answer")
            st.write(answer)

            st.markdown("### Retrieved evidence")
            st.code(evidence or "(no evidence)")
        except Exception as e:
            st.error(f"❌ Error: {e}")