#!/usr/bin/env python3
"""Fetch public NBA scoreboard (ESPN public JSON) -> data/live.json.
Runs in GitHub Actions on schedule; no keys, no login. On failure keeps
previous file and records error + timestamp; never fabricates scores."""
import json, os, urllib.request, datetime
URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
out = os.path.join(os.path.dirname(__file__), "..", "data", "live.json")
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="seconds")
try:
    req = urllib.request.Request(URL, headers={"User-Agent": "nba-predictions-pwa/1.0"})
    d = json.load(urllib.request.urlopen(req, timeout=20))
    games = []
    for e in d.get("events", []):
        c = e["competitions"][0]; st = e["status"]["type"]
        teams = {t["homeAway"]: t for t in c["competitors"]}
        games.append({
            "id": e["id"], "date": e.get("date"),
            "state": st.get("state"), "detail": st.get("detail"),
            "away": teams["away"]["team"].get("displayName"), "awayScore": teams["away"].get("score"),
            "home": teams["home"]["team"].get("displayName"), "homeScore": teams["home"].get("score"),
        })
    payload = {"updatedAt": now, "source": "ESPN public scoreboard", "games": games, "error": None}
except Exception as ex:
    prev = {}
    try: prev = json.load(open(out, encoding="utf-8"))
    except Exception: prev = {}
    payload = {"updatedAt": prev.get("updatedAt", now), "source": "ESPN public scoreboard",
               "games": prev.get("games", []), "error": str(ex)[:200], "errorAt": now}
with open(out, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)
print(payload["updatedAt"], len(payload["games"]), payload["error"])
