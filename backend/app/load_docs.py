import csv
from app.db import ROOT, connect
from app.search import index

with open(ROOT / "data" / "documents.csv", newline="") as f, connect() as c:
    for r in csv.DictReader(f):
        c.execute("INSERT INTO documents (title, body, published_at, source) VALUES "
                  "(%(title)s,%(body)s,%(published_at)s,'real') ON CONFLICT DO NOTHING", r)
index()
print("Documents indexed")