from app.db import ROOT, connect

BULK = """
INSERT INTO questions (title, category, cutoff_at, resolved_at, outcome, source)
SELECT 'Synthetic question ' || g,
 (ARRAY['Economy','Sports','Tech','Politics','Science'])[1 + g % 5],
 now() - interval '400 days', now() - interval '60 days', random() < 0.5, 'synthetic'
FROM generate_series(1, 20000) g ON CONFLICT DO NOTHING;

INSERT INTO documents (title, body, published_at, source)
SELECT 'Synthetic article ' || g, 'Generated placeholder text.',
 now() - (g % 500) * interval '1 day', 'synthetic'
FROM generate_series(1, 60000) g ON CONFLICT DO NOTHING;

INSERT INTO predictions (question_id, agent, probability)
SELECT q.id, a, least(1, greatest(0,
 CASE WHEN q.outcome THEN 0.65 ELSE 0.35 END + (random() - 0.5) * 0.8))
FROM questions q CROSS JOIN unnest(ARRAY['direct','debate']) a
WHERE q.source = 'synthetic' ON CONFLICT DO NOTHING;
"""

with connect() as c:
    c.execute((ROOT / "db" / "schema.sql").read_text())
    c.execute(BULK)
print("Database ready")