from fastembed import TextEmbedding
from app.db import connect

_model = None

def embed(text):
    global _model
    _model = _model or TextEmbedding("BAAI/bge-small-en-v1.5")
    return str(next(iter(_model.embed([text]))).tolist())

def index():
    with connect() as c:
        for i, t, b in c.execute("SELECT id, title, body FROM documents "
                                 "WHERE embedding IS NULL AND source='real'").fetchall():
            c.execute("UPDATE documents SET embedding=%s::vector WHERE id=%s", (embed(f"{t}. {b}"), i))

def search(question, cutoff, k=4):
    with connect() as c:
        found = c.execute(
            "SELECT title, body FROM documents WHERE published_at <= %s AND embedding IS NOT NULL "
            "ORDER BY embedding <=> %s::vector LIMIT %s", (cutoff, embed(question), k)).fetchall()
    return "\n".join(f"- {t}: {b}" for t, b in found)