from app.db import connect

with connect() as c:
    c.execute("""INSERT INTO jobs (question_id, agent)
      SELECT q.id, a FROM (SELECT id FROM questions WHERE source='manifold' ORDER BY id LIMIT 50) q
      CROSS JOIN unnest(ARRAY['direct','debate']) a ON CONFLICT DO NOTHING""")
print("Jobs queued")