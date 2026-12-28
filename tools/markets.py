#!/usr/bin/env python3
"""Update data/markets.json, the exchange readings behind the home page globe.
Usage: python3 tools/markets.py '{"asOf":"2026-12-28T16:50:00Z","items":{"tokyo":{"l":59947.27,"p":-0.49,"d":"2026-12-28","s":"close"}}}'
An exchange that is not in the input keeps its last reading, up to 5 days back. Bad entries are skipped and listed."""
import datetime as dt, json, pathlib, sys

KEYS = set("tokyo seoul taipei shanghai hongkong singapore sydney mumbai telaviv riyadh dubai frankfurt london paris milan johannesburg newyork toronto saopaulo".split())
F = pathlib.Path(__file__).resolve().parent.parent / "data" / "markets.json"
new = json.loads(sys.argv[1])
as_of = dt.datetime.fromisoformat(new["asOf"].replace("Z", "+00:00"))
old = json.loads(F.read_text(encoding="utf-8"))["items"] if F.exists() else {}
items, bad = {}, []
for k, v in {**old, **new["items"]}.items():
    try:
        ok = (k in KEYS and v["s"] in ("close", "live", "holiday") and abs(float(v["p"])) < 25
              and (v.get("l") is None or float(v["l"]) > 0) and -1 <= (as_of.date() - dt.date.fromisoformat(v["d"])).days <= 5)
    except (KeyError, TypeError, ValueError):
        ok = False
    if ok:
        items[k] = {x: v[x] for x in ("l", "p", "d", "s", "t") if x in v}
    elif k in new["items"]:
        bad.append(k)
F.write_text(json.dumps({"asOf": new["asOf"], "items": items}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
print(f"markets.json: {len(items)} exchanges" + (f", skipped: {', '.join(bad)}" if bad else ""))
