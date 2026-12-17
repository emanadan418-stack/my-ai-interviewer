"""RAG pipeline: chunk documents, embed with TF-IDF vectors, retrieve relevant passages."""
import re
import math
import sqlite3
import json
from collections import Counter
from pathlib import Path
from typing import List, Tuple

DB_PATH = str(Path(__file__).with_name("rag_store.db"))

# ---------------------------------------------------------------------------
# DB setup
# ---------------------------------------------------------------------------

def _get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            chunk_index INTEGER NOT NULL,
            text TEXT NOT NULL,
            tfidf_json TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn


# ---------------------------------------------------------------------------
# Text chunking
# ---------------------------------------------------------------------------

def _chunk_text(text: str, max_chars: int = 600, overlap: int = 100) -> List[str]:
    """Split text into overlapping chunks by paragraph boundaries."""
    paragraphs = [p.strip() for p in re.split(r"\n{2,}", text) if p.strip()]
    chunks: List[str] = []
    current = ""
    for para in paragraphs:
        if len(current) + len(para) + 2 <= max_chars:
            current = (current + "\n\n" + para).strip()
        else:
            if current:
                chunks.append(current)
            # If single paragraph exceeds max_chars, split by sentences
            if len(para) > max_chars:
                sentences = re.split(r"(?<=[.!?])\s+", para)
                buf = ""
                for sent in sentences:
                    if len(buf) + len(sent) + 1 <= max_chars:
                        buf = (buf + " " + sent).strip()
                    else:
                        if buf:
                            chunks.append(buf)
                        buf = sent[-overlap:] + " " + sent if overlap and buf else sent
                if buf:
                    current = buf
                else:
                    current = ""
            else:
                # carry overlap from previous chunk
                if chunks and overlap:
                    tail = chunks[-1][-overlap:]
                    current = (tail + " " + para).strip()
                else:
                    current = para
    if current:
        chunks.append(current)
    return [c for c in chunks if len(c) > 30]


# ---------------------------------------------------------------------------
# TF-IDF vectorisation (no external dependencies)
# ---------------------------------------------------------------------------

def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z]+", text.lower())


def _tf(tokens: List[str]) -> dict:
    counts = Counter(tokens)
    total = max(len(tokens), 1)
    return {w: c / total for w, c in counts.items()}


def _idf(chunks: List[List[str]]) -> dict:
    n = len(chunks)
    df: Counter = Counter()
    for tokens in chunks:
        for w in set(tokens):
            df[w] += 1
    return {w: math.log((n + 1) / (c + 1)) + 1 for w, c in df.items()}


def _tfidf_vec(tokens: List[str], idf: dict) -> dict:
    tf = _tf(tokens)
    return {w: tf[w] * idf.get(w, 1.0) for w in tf}


def _cosine(a: dict, b: dict) -> float:
    keys = set(a) & set(b)
    if not keys:
        return 0.0
    dot = sum(a[k] * b[k] for k in keys)
    mag_a = math.sqrt(sum(v * v for v in a.values()))
    mag_b = math.sqrt(sum(v * v for v in b.values()))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def index_document(doc_text: str, session_id: str) -> int:
    """Chunk and index a document for a session. Returns number of chunks stored."""
    conn = _get_conn()
    # Clear any previous chunks for this session
    conn.execute("DELETE FROM chunks WHERE session_id = ?", (session_id,))
    conn.commit()

    raw_chunks = _chunk_text(doc_text)
    if not raw_chunks:
        conn.close()
        return 0

    tokenized = [_tokenize(c) for c in raw_chunks]
    idf = _idf(tokenized)

    rows = []
    for i, (chunk, tokens) in enumerate(zip(raw_chunks, tokenized)):
        vec = _tfidf_vec(tokens, idf)
        rows.append((session_id, i, chunk, json.dumps(vec)))

    conn.executemany(
        "INSERT INTO chunks (session_id, chunk_index, text, tfidf_json) VALUES (?,?,?,?)",
        rows,
    )
    conn.commit()
    conn.close()
    return len(raw_chunks)


def retrieve_chunks(query: str, session_id: str, top_k: int = 5) -> List[Tuple[str, float]]:
    """Return top-k (chunk_text, score) tuples most relevant to query."""
    conn = _get_conn()
    rows = conn.execute(
        "SELECT text, tfidf_json FROM chunks WHERE session_id = ?", (session_id,)
    ).fetchall()
    conn.close()

    if not rows:
        return []

    q_tokens = _tokenize(query)
    # Build a minimal IDF from stored chunk tokens for query scoring
    all_tokens = [_tokenize(r[0]) for r in rows]
    idf = _idf(all_tokens)
    q_vec = _tfidf_vec(q_tokens, idf)

    scored: List[Tuple[str, float]] = []
    for text, vec_json in rows:
        chunk_vec = json.loads(vec_json)
        score = _cosine(q_vec, chunk_vec)
        scored.append((text, score))

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_k]


def get_all_chunks(session_id: str) -> List[str]:
    """Return all stored chunk texts for a session (ordered)."""
    conn = _get_conn()
    rows = conn.execute(
        "SELECT text FROM chunks WHERE session_id = ? ORDER BY chunk_index",
        (session_id,),
    ).fetchall()
    conn.close()
    return [r[0] for r in rows]


def clear_session(session_id: str) -> None:
    conn = _get_conn()
    conn.execute("DELETE FROM chunks WHERE session_id = ?", (session_id,))
    conn.commit()
    conn.close()
