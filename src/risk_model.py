"""Risk scoring model: Score = Likelihood x Impact (1-25). Run from the project root."""
import csv, json, random, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
LW = {"P": 0.5, "E": 0.3, "T": 0.2}            # prevalence, exploitability, trend
IW = {"S": 0.3, "D": 0.3, "F": 0.2, "R": 0.2}  # service, data, financial/legal, trust

def load():
    with open(ROOT / "data/risk_register.csv", newline="") as f:
        return list(csv.DictReader(f))

def score(row, prefix="", lw=LW, iw=IW, jitter=None):
    def val(k):
        v = int(row[prefix + k])
        return min(5, max(1, v + jitter.choice((-1, 0, 1)))) if jitter else v
    L = sum(w * val(k) for k, w in lw.items())
    I = sum(w * val(k) for k, w in iw.items())
    return L, I, L * I

def band(s):
    s = round(s, 2)
    return "Critical" if s >= 16 else "High" if s >= 12 else "Medium" if s >= 6 else "Low"

def analyse(runs=10000, seed=42):
    rows = load()
    out = []
    for r in rows:
        L, I, S = score(r)
        rl, ri, rs = score(r, "r")
        eq = score(r, lw={k: 1/3 for k in LW}, iw={k: 1/4 for k in IW})[2]
        out.append(dict(id=r["id"], risk=r["risk"], short=r["short"], L=round(L, 2), I=round(I, 2),
                        score=round(S, 2), band=band(S), rL=round(rl, 2), rI=round(ri, 2),
                        residual=round(rs, 2), rband=band(rs), equal=round(eq, 2),
                        factors={k: int(r[k]) for k in "PETSDFR"}))
    rng = random.Random(seed)
    top3 = {r["id"]: 0 for r in rows}
    for _ in range(runs):
        s = sorted(rows, key=lambda r: score(r, jitter=rng)[2], reverse=True)[:3]
        for r in s:
            top3[r["id"]] += 1
    eq_rank = [o["id"] for o in sorted(out, key=lambda o: -o["equal"])]
    for o in out:
        o["top3pct"] = round(100 * top3[o["id"]] / runs, 1)
        o["eqrank"] = eq_rank.index(o["id"]) + 1
    out.sort(key=lambda o: -o["score"])
    for n, o in enumerate(out, 1):
        o["rank"] = n
    return out

if __name__ == "__main__":
    res = analyse()
    (ROOT / "data/risk_results.json").write_text(json.dumps(res, indent=1))
    for o in res:
        print(f'{o["rank"]:>2} {o["id"]:<4}{o["short"]:<30}L={o["L"]:<5}I={o["I"]:<5}S={o["score"]:<6}{o["band"]:<9}'
              f'res={o["residual"]:<6}{o["rband"]:<9}top3={o["top3pct"]}% eqrank={o["eqrank"]}')
