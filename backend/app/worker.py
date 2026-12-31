import json, os
from app.db import connect
from app.agents import build

CLAIM = """UPDATE jobs SET status='running', attempts=attempts+1,
 lease_until=now()+interval '10 minutes' WHERE id=(SELECT id FROM jobs
 WHERE (status='pending' OR (status='running' AND lease_until<now())) AND attempts<3
 ORDER BY id FOR UPDATE SKIP LOCKED LIMIT 1) RETURNING id, question_id, agent, attempts"""

while True:
    with connect() as c:
        job = c.execute(CLAIM).fetchone()
    if not job:
        break
    jid, qid, agent, attempts = job
    try:
        with connect() as c:
            title, cutoff = c.execute("SELECT title, cutoff_at FROM questions WHERE id=%s", (qid,)).fetchone()
        out = build(agent).invoke({"question": title, "cutoff": str(cutoff),
                                   "model": os.environ.get("LLM_MODEL") or "llama3.2:3b"})
        with connect() as c:
            c.execute("INSERT INTO predictions (question_id, agent, probability, trace) "
                      "VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                      (qid, agent, out["probability"], json.dumps(out)))
            c.execute("UPDATE jobs SET status='done' WHERE id=%s", (jid,))
        print("done", jid)
    except Exception as e:
        print("error", jid, e)
        import time; time.sleep(30)
        with connect() as c:
            c.execute("UPDATE jobs SET status=%s WHERE id=%s",
                      ("failed" if attempts >= 3 else "pending", jid))