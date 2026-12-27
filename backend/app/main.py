import os, secrets
from datetime import datetime, timezone
from typing import Literal
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from app.db import ROOT, connect
from app.auth import hash_password, make_token, valid
from app.stats import interval

app = FastAPI()

class User(BaseModel):
    username: str = Field(pattern=r"^[A-Za-z0-9_]{3,20}$")
    password: str = Field(min_length=8, max_length=100)

class Ask(BaseModel):
    question: str = Field(min_length=10, max_length=300)
    workflow: Literal["direct", "debate"] = "debate"

def logged_in(authorization: str = Header("")):
    if not valid(authorization):
        raise HTTPException(401, "Please log in")

@app.post("/api/signup")
def signup(u: User):
    salt = secrets.token_bytes(16)
    with connect() as c:
        n = c.execute("INSERT INTO users VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",
                      (u.username, salt, hash_password(u.password, salt))).rowcount
    if not n:
        raise HTTPException(409, "Username taken")
    return {"token": make_token(u.username)}

@app.post("/api/login")
def login(u: User):
    with connect() as c:
        row = c.execute("SELECT salt, hash FROM users WHERE username=%s", (u.username,)).fetchone()
    if not row or not secrets.compare_digest(hash_password(u.password, row[0]), row[1]):
        raise HTTPException(401, "Wrong username or password")
    return {"token": make_token(u.username)}

@app.get("/api/stats", dependencies=[Depends(logged_in)])
def stats(source: Literal["synthetic", "manifold"] = "synthetic"):
    base = "FROM predictions p JOIN questions q ON q.id=p.question_id WHERE q.source=%s"
    err = "avg(power(p.probability - q.outcome::int, 2))"
    with connect() as c:
        def rows(sql):
            return c.execute(sql, (source,)).fetchall()
        agents = rows(f"SELECT p.agent, count(*), {err}, avg(((p.probability>=0.5)=q.outcome)::int)::float8 {base} GROUP BY 1")
        buckets = rows(f"SELECT least(floor(p.probability*5),4)::int, count(*), avg(q.outcome::int)::float8 {base} GROUP BY 1 ORDER BY 1")
        topics = rows(f"SELECT q.category, {err} {base} GROUP BY 1 ORDER BY 2")
        diffs = [r[0] for r in rows(
            "SELECT power(a.probability-q.outcome::int,2)-power(b.probability-q.outcome::int,2) "
            "FROM questions q JOIN predictions a ON a.question_id=q.id AND a.agent='direct' "
            "JOIN predictions b ON b.question_id=q.id AND b.agent='debate' WHERE q.source=%s")]
        questions = rows("SELECT count(*) FROM questions WHERE source=%s")[0][0]
        documents = c.execute("SELECT count(*) FROM documents").fetchone()[0]
    return {"questions": questions, "documents": documents,
            "agents": [dict(zip(("agent", "count", "brier", "accuracy"), r)) for r in agents],
            "buckets": [dict(zip(("bucket", "count", "actual"), r)) for r in buckets],
            "topics": [dict(zip(("topic", "brier"), r)) for r in topics],
            "interval": interval(diffs) if len(diffs) > 1 else None}

@app.post("/api/ask", dependencies=[Depends(logged_in)])
def ask_agent(body: Ask):
    with connect() as c:
        if c.execute("SELECT count(*) FROM asks WHERE created_at > now() - interval '1 day'").fetchone()[0] >= 100:
            raise HTTPException(429, "Daily limit reached")
        c.execute("INSERT INTO asks DEFAULT VALUES")
    from app.agents import build
    return build(body.workflow).invoke({
        "question": body.question, "cutoff": datetime.now(timezone.utc).isoformat(),
        "model": os.environ.get("LLM_MODEL") or "llama3.2:3b"})

dist = ROOT / "frontend" / "dist"
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True))