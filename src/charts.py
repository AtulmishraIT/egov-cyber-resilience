"""Builds every figure used in both reports. Run from the project root."""
import pathlib, textwrap
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import risk_model, ir_metrics

C = pathlib.Path(__file__).resolve().parent.parent / "charts"
NAVY, BLUE, GREY, RED, ORG, YEL, GRN = "#14365C", "#2E6DA4", "#9AA5B1", "#B03A2E", "#D9822B", "#E8C547", "#4E8A5B"
BC = {"Critical": RED, "High": ORG, "Medium": YEL, "Low": GRN}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

def save(fig, name):
    fig.savefig(C / f"{name}.png", dpi=200, bbox_inches="tight"); plt.close(fig)

def box(ax, x, y, w, h, text, fc="#E8EFF6", ec=NAVY, fs=9, tc="black", bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fs, color=tc, weight="bold" if bold else "normal")

def arrow(ax, a, b, color=NAVY):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", color=color, lw=1.4))

def canvas(w, h, xl, yl):
    fig, ax = plt.subplots(figsize=(w, h)); ax.set_xlim(0, xl); ax.set_ylim(0, yl); ax.axis("off"); return fig, ax

def cert_trend():
    yrs = ["2020", "2021", "2022", "2023", "2024", "2025"]
    v = [11.58, 14.03, 13.91, 15.93, 20.41, 29.44]
    fig, ax = plt.subplots(figsize=(7, 3.4))
    b = ax.bar(yrs, v, color=[BLUE]*5 + [NAVY])
    ax.bar_label(b, labels=[f"{x:.2f}" for x in v], padding=2)
    ax.set_ylabel("Incidents (lakh; 1 lakh = 100,000)"); ax.set_ylim(0, 33)
    save(fig, "cert_trend")

def enisa():
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.4, 3.2), gridspec_kw={"wspace": 1.0})
    a.barh(["Public admin.", "Business services", "Transport", "Manufacturing", "Finance"], [31.8, 8, 8, 7, 6],
           color=[NAVY] + [GREY]*4); a.invert_yaxis(); a.set_title("Share of EU incidents by sector (%)", fontsize=10)
    a.bar_label(a.containers[0], padding=2, fontsize=8); a.set_xlim(0, 39)
    b.barh(["Ideology-driven", "Financial gain", "Cyber-espionage", "Other / unknown"], [57.3, 29.3, 5.9, 7.5],
           color=[RED, ORG, BLUE, GREY]); b.invert_yaxis(); b.set_title("Assessed objective, all sectors (%)", fontsize=10)
    b.bar_label(b.containers[0], padding=2, fontsize=8); b.set_xlim(0, 70)
    save(fig, "enisa")

def dbir():
    fig, ax = plt.subplots(figsize=(7, 2.8))
    lab = ["Ransomware present in breach", "Third party involved", "Initial vector: vulnerability exploit",
           "Initial vector: phishing", "Initial vector: credential abuse"]
    v = [48, 48, 31, 16, 13]
    b = ax.barh(lab, v, color=[RED, RED, NAVY, NAVY, NAVY]); ax.invert_yaxis(); ax.bar_label(b, labels=[f"{x}%" for x in v], padding=3)
    ax.set_xlim(0, 58); ax.set_xlabel("% of breaches (categories overlap)")
    save(fig, "dbir")

def ecosystem():
    fig, ax = canvas(7.2, 4.6, 10, 6.6)
    rows = [("Users", ["Citizens", "Businesses", "Government staff", "Assisted service\ncentres"]),
            ("Channels", ["Web portals", "Mobile apps", "SMS / IVR", "Partner APIs"]),
            ("Services", ["Identity and\nsign-on", "Certificates and\nlicences", "Payments and\nbenefits", "Grievance and\nrecords"]),
            ("Data", ["Identity data", "Land and civil\nrecords", "Financial data", "Logs and\nbackups"]),
            ("Hosting", ["State data centre", "Government cloud", "Network links", "Vendors and\nintegrators"])]
    for i, (name, items) in enumerate(rows):
        y = 5.4 - i*1.28
        box(ax, 0.05, y, 1.45, 0.9, name, fc=NAVY, tc="white", bold=True)
        for j, t in enumerate(items):
            box(ax, 1.75 + j*2.06, y, 1.9, 0.9, t, fs=8.5)
        if i < 4: arrow(ax, (5.9, y - 0.04), (5.9, y - 0.34))
    save(fig, "ecosystem")

def risk_rank(res):
    fig, ax = plt.subplots(figsize=(7, 4))
    b = ax.barh([f'{o["id"]}  {o["short"]}' for o in res], [o["score"] for o in res], color=[BC[o["band"]] for o in res])
    ax.invert_yaxis(); ax.bar_label(b, labels=[f'{o["score"]:.1f}  {o["band"]}' for o in res], padding=3, fontsize=8.5)
    ax.set_xlim(0, 25); ax.set_xlabel("Risk score (Likelihood x Impact, maximum 25)")
    for x in (6, 12, 16): ax.axvline(x, color=GREY, lw=0.8, ls="--", zorder=0)
    save(fig, "risk_rank")

def heatmap(res, lk, ik, name, title):
    fig, ax = plt.subplots(figsize=(6.4, 5.2))
    n = 80
    for a in range(n):
        for b_ in range(n):
            L, I = 1 + 4*(a+0.5)/n, 1 + 4*(b_+0.5)/n
            ax.add_patch(Rectangle((1+4*a/n, 1+4*b_/n), 4/n, 4/n, color=BC[risk_model.band(L*I)], alpha=0.38, lw=0))
    placed = []
    for o in sorted(res, key=lambda o: (o[lk], o[ik])):
        x, y = o[lk], o[ik]
        while any(abs(x-px) < 0.2 and abs(y-py) < 0.17 for px, py in placed): y += 0.17
        placed.append((x, y))
        ax.scatter(x, y, s=330, color=NAVY, zorder=3, edgecolor="white")
        ax.text(x, y, o["id"], color="white", ha="center", va="center", fontsize=7.5, weight="bold", zorder=4)
    ax.set_xlim(1, 5.25); ax.set_ylim(1, 5); ax.set_xlabel("Likelihood"); ax.set_ylabel("Impact"); ax.set_title(title, fontsize=10)
    ax.legend(handles=[Rectangle((0,0),1,1,color=c,alpha=0.5) for c in BC.values()], labels=list(BC), loc="lower left", fontsize=8)
    save(fig, name)

def residual(res):
    fig, ax = plt.subplots(figsize=(7, 3.4))
    x = range(len(res))
    ax.bar([i-0.2 for i in x], [o["score"] for o in res], 0.4, label="Current (inherent)", color=NAVY)
    ax.bar([i+0.2 for i in x], [o["residual"] for o in res], 0.4, label="Target after controls", color="#8DB6D9")
    ax.set_xticks(list(x), [o["id"] for o in res]); ax.set_ylabel("Risk score"); ax.legend(frameon=False)
    ax.axhline(12, color=ORG, ls="--", lw=0.8); ax.text(9.4, 12.3, "High threshold", ha="right", fontsize=8, color=ORG)
    save(fig, "residual")

def roadmap():
    items = [("Patch KEV / internet-facing flaws", 0, 3, RED), ("MFA for all privileged accounts", 0, 3, RED),
             ("Offline, immutable backups + restore test", 0, 4, RED), ("IR plan, CERT-In playbook, drills", 1, 5, ORG),
             ("WAF, DDoS protection, API gateway", 2, 8, ORG), ("Central logging, SIEM and 24x7 SOC", 3, 12, BLUE),
             ("Network segmentation", 3, 12, BLUE), ("DPDP readiness (before May 2027)", 0, 4.4, ORG),
             ("Vendor security clauses and SBOM", 4, 12, BLUE), ("Zero-trust architecture", 9, 24, GRN)]
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    for i, (n, s, e, c) in enumerate(items):
        ax.barh(i, e-s, left=s, color=c)
    ax.set_yticks(range(len(items)), [i[0] for i in items], fontsize=8.5); ax.invert_yaxis()
    ax.set_xticks(range(0, 25, 3)); ax.set_xlabel("Months from approval (January 2027 = month 0)"); ax.grid(axis="x", alpha=0.3)
    save(fig, "roadmap")

def defence():
    fig, ax = canvas(7, 3.6, 10, 5)
    layers = [("Governance: ownership, policy, budget, audit", "#14365C"), ("Perimeter: DDoS protection, WAF, API gateway", "#1F4E79"),
              ("Identity: MFA, least privilege, privileged access", "#2E6DA4"), ("Workload: patching, hardening, EDR, segmentation", "#4A86B8"),
              ("Data: classification, encryption, immutable backup", "#6A9FCB")]
    for i, (t, c) in enumerate(layers):
        box(ax, 0.2 + i*0.35, 4.15 - i*0.82, 9.6 - i*0.7, 0.7, t, fc=c, ec="white", tc="white", fs=9.5)
    ax.text(5, 0.25, "Detection, response and recovery operate across every layer", ha="center", style="italic", fontsize=9)
    save(fig, "defence")

def lifecycle():
    fig, ax = canvas(7.2, 3.0, 10, 4)
    box(ax, 0.1, 2.7, 9.8, 0.8, "Preparation (CSF 2.0: Govern, Identify, Protect)", fc="#D5E3F0", bold=True)
    names = ["Detection and\nanalysis", "Containment", "Eradication", "Recovery"]
    for i, n in enumerate(names):
        box(ax, 0.1 + i*2.52, 1.35, 2.15, 0.9, n, fc=NAVY, tc="white", bold=True)
        if i < 3: arrow(ax, (2.28 + i*2.52, 1.8), (2.59 + i*2.52, 1.8))
    box(ax, 0.1, 0.1, 9.8, 0.7, "Post-incident review and improvement (CSF 2.0: Identify)", fc="#D5E3F0", bold=True)
    arrow(ax, (1.2, 2.68), (1.2, 2.3)); arrow(ax, (8.8, 1.3), (8.8, 0.85))
    save(fig, "lifecycle")

def network():
    fig, ax = canvas(7.2, 4.0, 10, 5.6)
    box(ax, 0.1, 4.3, 1.9, 0.9, "Internet /\ncitizens"); box(ax, 2.7, 4.3, 1.9, 0.9, "Firewall\n(no WAF)"); box(ax, 5.4, 4.3, 2.3, 0.9, "SEV-WEB-01\nportal web server", fc="#F6DDD9", ec=RED)
    box(ax, 5.4, 2.4, 2.3, 0.9, "SEV-DB-01\ndatabase", fc="#F6DDD9", ec=RED); box(ax, 2.7, 2.4, 2.3, 0.9, "SEV-FILE-01\ndocument store", fc="#F6DDD9", ec=RED)
    box(ax, 0.1, 2.4, 1.9, 0.9, "Admin\nworkstations"); box(ax, 5.4, 0.5, 2.3, 0.9, "Online backup\n(same domain)", fc="#F6DDD9", ec=RED)
    box(ax, 8.1, 0.5, 1.8, 0.9, "Offline\nbackup", fc="#DDEEDF", ec=GRN); box(ax, 8.1, 2.4, 1.8, 0.9, "EDR / logs\nSOC", fc="#E8EFF6")
    arrow(ax, (2.05, 4.75), (2.65, 4.75)); arrow(ax, (4.65, 4.75), (5.35, 4.75))
    arrow(ax, (6.55, 4.25), (6.55, 3.35), RED); arrow(ax, (5.9, 4.25), (4.3, 3.35), RED); arrow(ax, (6.55, 2.35), (6.55, 1.45), RED)
    ax.text(5, 0.05, "Red = affected in the scenario. Web, database and file servers share one flat trust zone.", ha="center", fontsize=8.5)
    save(fig, "network")

def attack_chain():
    fig, ax = canvas(7.2, 2.6, 10, 3.4)
    steps = ["Upload\nexploit", "Web shell", "Credential\ndumping", "Lateral\nmovement", "Data\nexfiltration", "Backup\ndeletion", "Encryption"]
    when = ["D-3 22:14", "D-3", "D-2 01:30", "D-1 23:50", "D0 00:40", "D0 02:05", "D0 02:20"]
    for i, (s, w) in enumerate(zip(steps, when)):
        x = 0.05 + i*1.43
        box(ax, x, 1.4, 1.22, 1.1, s, fc="#F6DDD9", ec=RED, fs=8)
        ax.text(x+0.61, 1.1, w, ha="center", fontsize=8)
        if i < 6: arrow(ax, (x+1.24, 1.95), (x+1.41, 1.95), RED)
    ax.text(5, 0.35, "First alert: D0 02:27, after data had already left the network", ha="center", fontsize=9, color=RED, weight="bold")
    save(fig, "attack_chain")

def ir_timeline():
    t = {r["key"]: r["t"]/60 for r in ir_metrics.load()}
    bars = [("Undetected attacker activity", "access", "detect", RED), ("Detection and analysis", "detect", "declare", ORG),
            ("Containment", "declare", "contain", YEL), ("Evidence capture", "contain", "images", BLUE),
            ("Eradication", "images", "eradicate", NAVY), ("Recovery", "eradicate", "full", GRN), ("Heightened monitoring", "full", "close", GREY)]
    fig, ax = plt.subplots(figsize=(7.2, 3.1))
    for i, (n, a, b, c) in enumerate(bars):
        ax.barh(i, max(t[b]-t[a], 0.9), left=t[a], color=c)
    ax.set_yticks(range(len(bars)), [b[0] for b in bars]); ax.invert_yaxis()
    ax.set_xticks([d*24 for d in range(-3, 9)], [f"D{d:+d}" if d else "D0" for d in range(-3, 9)], fontsize=8.5); ax.grid(axis="x", alpha=0.3)
    save(fig, "ir_timeline")

def restoration():
    t = {r["key"]: r["t"]/60 for r in ir_metrics.load()}
    x = [-6, t["encrypt"], t["encrypt"], t["tier1"], t["tier1"], t["full"], t["full"], 120]
    y = [100, 100, 0, 0, 60, 60, 100, 100]
    fig, ax = plt.subplots(figsize=(7, 2.9))
    ax.plot(x, y, color=NAVY, lw=2.2, label="Scenario")
    tx = [-6, 2.3, 2.3, 26.3, 26.3, 74.3, 74.3, 120]
    ax.plot(tx, y, color=GRN, lw=1.4, ls="--", label="Target (24 h priority, 72 h full)")
    ax.set_xticks(range(0, 121, 24), ["D0", "D1", "D2", "D3", "D4", "D5"]); ax.set_ylabel("Services available (%)"); ax.set_ylim(-5, 112)
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(0.72, 0.28), fontsize=8)
    save(fig, "restoration")

def metrics():
    m = ir_metrics.analyse()
    fig, ax = plt.subplots(figsize=(7, 3.8))
    r = [o["minutes"]/o["target"]*100 for o in m]
    b = ax.barh([o["name"] for o in m], r, color=[GRN if o["met"] else RED for o in m]); ax.invert_yaxis()
    ax.bar_label(b, labels=[f"{v:.0f}%" for v in r], padding=3, fontsize=8.5); ax.axvline(100, color="black", ls="--", lw=1)
    ax.set_xlim(0, 315); ax.set_xlabel("Actual as % of target (above 100% = target missed)")
    save(fig, "metrics")

if __name__ == "__main__":
    C.mkdir(exist_ok=True)
    res = risk_model.analyse()
    cert_trend(); enisa(); dbir(); ecosystem(); risk_rank(res)
    heatmap(res, "L", "I", "heat_now", "Current risk"); heatmap(res, "rL", "rI", "heat_res", "Target residual risk")
    residual(res); roadmap(); defence(); lifecycle(); network(); attack_chain(); ir_timeline(); restoration(); metrics()
