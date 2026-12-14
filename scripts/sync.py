"""Snapshot the public columns of the Google Sheet into data/ as a fallback for the live fetch."""
import csv, io, urllib.request

BASE = "https://docs.google.com/spreadsheets/d/15tpVhsFph5AHnAuUsHFBY82zPciBDJzpfQzWKZ_cNP0/gviz/tq?tqx=out:csv&gid="
TABS = {
    "incidents": ("1500637786", ["Incident ID", "Event title", "Occurred on", "Occurrence label", "Disclosed on", "Company",
                                  "Model", "Category", "Incident summary", "Outcome", "Evidence",
                                  "Official source URL", "Location", "Country",
                                  "Response type", "Response status", "Follow-up date", "Follow-up source", "Other trackers", "Review status"]),
    "sources": ("1116836595", ["Incident ID", "Publisher", "Source title", "URL", "Published on", "Claim supported",
                               "Source role", "Evidence origin"]),
}

snapshots = {}
for name, (gid, keep) in TABS.items():
    raw = urllib.request.urlopen(BASE + gid, timeout=30).read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(raw))
    required = {"Incident ID", "Review status"} if name == "incidents" else {"Incident ID", "URL"}
    if not required.issubset(reader.fieldnames or []):
        raise SystemExit(f"{name}: missing required columns, keeping previous snapshot")
    rows = list(reader)
    if not rows:
        raise SystemExit(f"{name}: sheet returned no rows, keeping previous snapshot")
    if name == "incidents":
        rows = [r for r in rows if r["Incident ID"] and (r["Review status"] or "").strip() == "Approved"]
        approved_ids = {r["Incident ID"] for r in rows}
    else:
        rows = [r for r in rows if r["Incident ID"] in approved_ids]
    snapshots[name] = rows

for name, rows in snapshots.items():
    keep = TABS[name][1]
    with open(f"data/{name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keep, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))
