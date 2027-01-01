"""Response metrics computed from the exercise timeline. Run from the project root."""
import csv, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent

def load():
    with open(ROOT / "data/incident_timeline.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        h, m = map(int, r["time"].split(":"))
        r["t"] = int(r["day"]) * 1440 + h * 60 + m
    return rows

# name, start event, end event, target in minutes
METRICS = [("Attacker dwell time before detection", "access", "detect", 1440),
           ("Detection after encryption began", "encrypt", "detect", 15),
           ("Alert acknowledgement", "detect", "ack", 15),
           ("Incident declaration", "detect", "declare", 30),
           ("Containment", "detect", "contain", 60),
           ("CERT-In initial report", "detect", "certin", 360),
           ("Priority services restored (RTO)", "encrypt", "tier1", 1440),
           ("All services restored", "encrypt", "full", 4320)]

def fmt(m):
    h, mm = divmod(m, 60)
    return f"{mm} min" if h == 0 else f"{h} h {mm:02d} min"

def analyse():
    t = {r["key"]: r["t"] for r in load()}
    out = [dict(name=n, minutes=t[b] - t[a], target=g) for n, a, b, g in METRICS]
    # recovery point: last offline backup was Day -1 18:00
    out.append(dict(name="Data-loss window (RPO)", minutes=t["encrypt"] - (-1440 + 18 * 60), target=240))
    for o in out:
        o["actual_s"], o["target_s"] = fmt(o["minutes"]), fmt(o["target"])
        o["met"] = o["minutes"] <= o["target"]
    return out

if __name__ == "__main__":
    res = analyse()
    (ROOT / "data/ir_results.json").write_text(json.dumps(res, indent=1))
    for o in res:
        print(f'{o["name"]:<40}{o["actual_s"]:<16}target {o["target_s"]:<14}{"MET" if o["met"] else "MISSED"}')
