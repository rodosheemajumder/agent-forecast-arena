import json
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from app.db import connect

URL = ("https://api.manifold.markets/v0/search-markets?term=&filter=resolved"
       "&contractType=BINARY&limit=1000&offset=")
AFTER = datetime(2024, 6, 1, tzinfo=timezone.utc).timestamp() * 1000
added = 0

with connect() as c:
    for offset in (0, 1000, 2000):
        req = Request(URL + str(offset), headers={"User-Agent": "student-project"})
        for m in json.load(urlopen(req)):
            end = m.get("resolutionTime")
            if m.get("resolution") not in ("YES", "NO") or not end or m["createdTime"] < AFTER:
                continue
            end = min(end, m.get("closeTime") or end)
            added += c.execute(
                "INSERT INTO questions (title, category, cutoff_at, resolved_at, outcome, source) "
                "VALUES (%s,'Manifold',to_timestamp(%s),to_timestamp(%s),%s,'manifold') "
                "ON CONFLICT DO NOTHING",
                (m["question"], (m["createdTime"] + end) / 2000, m["resolutionTime"] / 1000,
                 m["resolution"] == "YES")).rowcount
print("Imported", added)