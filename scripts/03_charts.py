"""Charts for the README and the portfolio page."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES, FIG = ROOT / "results", ROOT / "results" / "figures"; FIG.mkdir(parents=True, exist_ok=True)
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK, MUTED, GRID, GREY = "#191919", "#666666", "#e6e6e6", "#8a8a8a"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                     "text.color": INK, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
                     "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "axes.axisbelow": True, "figure.dpi": 160, "savefig.bbox": "tight"})
ORDER = ["Enteric fermentation", "Synthetic fertilisers", "Rice cultivation", "Manure management", "Manure left on pasture",
         "Manure applied to soils", "Crop residues", "Burning of crop residues"]
inv = pd.read_csv(RES / "inventory_by_source.csv")

# 1 source mix 2020
p = inv[inv.year == 2020].pivot_table(index="country", columns="source", values="co2e_kt")[ORDER]
sh = p.div(p.sum(axis=1), axis=0) * 100
fig, ax = plt.subplots(figsize=(9, 3.2)); left = np.zeros(2)
for i, s in enumerate(ORDER):
    ax.barh(sh.index, sh[s], left=left, color=C[i], edgecolor="white", linewidth=1.5, label=s, height=0.55)
    for j, v in enumerate(sh[s]):
        if v >= 5: ax.text(left[j] + v / 2, j, f"{v:.0f}%", ha="center", va="center", color="white", fontsize=9, fontweight="bold")
    left += sh[s].values
ax.set_xlim(0, 100); ax.grid(False); ax.set_xticks([]); ax.invert_yaxis()
ax.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.05), fontsize=8)
ax.set_title("Where farm-gate emissions come from, 2020", loc="left", fontsize=12, fontweight="bold", pad=22)
ax.text(0, 1.04, f"Share of CO2e, my Tier 1 inventory. India {p.loc['India'].sum()/1000:.0f} MtCO2e, Spain {p.loc['Spain'].sum()/1000:.0f} MtCO2e.", transform=ax.transAxes, fontsize=9, color=MUTED)
fig.savefig(FIG / "01_source_mix_2020.png"); plt.close(fig)

# 2 trend indexed
t = pd.read_csv(RES / "inventory_total.csv")
fig, ax = plt.subplots(figsize=(8, 4))
for c, col in (("India", C[0]), ("Spain", C[1])):
    s = t[t.country == c].set_index("year").co2e_kt; idx = s / s.iloc[0] * 100
    ax.plot(idx.index, idx, color=col, lw=2, marker="o", ms=4, markeredgecolor="white", label=c)
    ax.annotate(f"{c}  {idx.iloc[-1]:.0f}", (idx.index[-1], idx.iloc[-1]), (8, -3), textcoords="offset points", fontsize=9)
ax.axhline(100, color=MUTED, lw=0.8); ax.set_xlim(2000.5, 2026); ax.set_ylabel("Index, 2001 = 100"); ax.legend(frameon=False, loc="upper left")
ax.set_title("Farm-gate emissions since 2001", loc="left", fontsize=12, fontweight="bold", pad=22)
ax.text(0, 1.03, "Total CO2e from the eight sources, indexed to 2001", transform=ax.transAxes, fontsize=9, color=MUTED)
fig.savefig(FIG / "02_trend_indexed.png"); plt.close(fig)

# 3 agreement with FAOSTAT
s = pd.read_csv(RES / "check_faostat_summary.csv"); s["label"] = s.source + ", " + s.gas
lab = [l for o in ORDER for l in s[s.source == o].label.unique()]
fig, ax = plt.subplots(figsize=(8, 4.6))
for c, col, off in (("India", C[0], -0.15), ("Spain", C[1], 0.15)):
    d = s[s.country == c].set_index("label").reindex(lab); y = np.arange(len(lab)) + off
    ax.hlines(y, d["min"], d["max"], color=col, lw=2); ax.plot(d["mean"], y, "o", color=col, ms=7, markeredgecolor="white", label=c)
ax.axvline(1, color=INK, lw=1); ax.set_yticks(range(len(lab))); ax.set_yticklabels(lab); ax.invert_yaxis()
ax.grid(axis="y", visible=False); ax.grid(axis="x", color=GRID); ax.set_xlabel("My estimate divided by FAOSTAT, mean of 2001 to 2023"); ax.set_xlim(0.3, 1.2)
ax.legend(frameon=False, loc="lower left")
ax.set_title("Agreement with FAOSTAT, source by source", loc="left", fontsize=12, fontweight="bold", pad=22)
ax.text(0, 1.03, "1.0 means the same result. Lines show the lowest and highest year.", transform=ax.transAxes, fontsize=9, color=MUTED)
fig.savefig(FIG / "03_agreement_with_faostat.png"); plt.close(fig)

# 4 against national inventories, 2020
n = pd.read_csv(RES / "check_national_2020.csv"); SHORT = {"Enteric fermentation": "Enteric", "Manure management": "Manure", "Rice cultivation": "Rice",
         "Agricultural soils": "Soils", "Burning of crop residues": "Burning"}
n["label"] = n.source.map(SHORT) + "\n" + n.gas
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw={"width_ratios": [7, 5]})
for ax, c in zip(axes, ("India", "Spain")):
    d = n[n.country == c]; x = np.arange(len(d)); w = 0.38
    ax.bar(x - w / 2, d.co2e_national_ar5_kt / 1000, w - 0.03, color=GREY, label="National inventory")
    ax.bar(x + w / 2, d.co2e_mine_kt / 1000, w - 0.03, color=C[0], label="My Tier 1 inventory")
    for xi, a, b in zip(x, d.co2e_national_ar5_kt / 1000, d.co2e_mine_kt / 1000):
        ax.text(xi - w / 2, a, f"{a:.0f}" if a >= 10 else f"{a:.1f}", ha="center", va="bottom", fontsize=8)
        ax.text(xi + w / 2, b, f"{b:.0f}" if b >= 10 else f"{b:.1f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x); ax.set_xticklabels(d.label, fontsize=9); ax.set_title(c, loc="left", fontsize=10); ax.set_ylabel("MtCO2e (AR5)")
axes[0].legend(frameon=False, loc="upper right", fontsize=8)
fig.suptitle("Tier 1 defaults against each country's own inventory, 2020", x=0.01, ha="left", fontsize=12, fontweight="bold", y=1.02)
fig.savefig(FIG / "04_against_national_inventories_2020.png"); plt.close(fig)
print("charts written")
