import json
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from app.db import connect
from app.search import index

SKIP = {"will", "the", "a", "an", "be", "is", "are", "in", "on", "by", "of", "to",
        "next", "this", "win", "does", "do", "before", "after", "year"}

def fetch(question):
    words = [w for w in question.replace("?", "").split() if w.lower() not in SKIP]
    query = urlencode({"action": "query", "format": "json", "generator": "search",
                       "gsrsearch": " ".join(words), "gsrlimit": 5, "prop": "extracts",
                       "exintro": 1, "explaintext": 1, "exlimit": "max"})
    req = Request("https://en.wikipedia.org/w/api.php?" + query,
                  headers={"User-Agent": "student-project"})
    pages = json.load(urlopen(req, timeout=15)).get("query", {}).get("pages", {})
    with connect() as c:
        for p in pages.values():
            if p.get("extract"):
                c.execute("INSERT INTO documents (title, body, published_at, source) "
                          "VALUES (%s,%s,%s,'real') ON CONFLICT DO NOTHING",
                          (p["title"], p["extract"][:1500], datetime.now(timezone.utc)))
    index()
