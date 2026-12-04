"""Check my inventory against FAOSTAT Emissions Totals and the two national inventories."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES, A = ROOT / "results", ROOT / "data" / "activity"
inv = pd.read_csv(RES / "inventory_by_source.csv")

# ---- 1. FAOSTAT Emissions Totals (FAO Tier 1), source by source and gas by gas
fao = pd.read_csv(A / "faostat_emissions_totals_check.csv")
MAP = {"Enteric Fermentation": "Enteric fermentation", "Manure Management": "Manure management",
       "Rice Cultivation": "Rice cultivation", "Synthetic Fertilizers": "Synthetic fertilisers",
       "Manure applied to Soils": "Manure applied to soils", "Manure left on Pasture": "Manure left on pasture",
       "Crop Residues": "Crop residues", "Burning - Crop residues": "Burning of crop residues"}
f = fao[fao.Item.isin(MAP)].assign(source=lambda d: d.Item.map(MAP), gas=lambda d: d.Element.str.extract(r"\((.*)\)")[0])
f = f.rename(columns={"Area": "country", "Year": "year", "Value": "faostat_kt"})[["country", "year", "source", "gas", "faostat_kt"]]
m = inv.melt(id_vars=["country", "year", "source"], value_vars=["ch4_kt", "n2o_kt"], var_name="gas", value_name="mine_kt")
m["gas"] = m.gas.map({"ch4_kt": "CH4", "n2o_kt": "N2O"})
c = m.merge(f, on=["country", "year", "source", "gas"])
c["ratio_mine_to_faostat"] = c.mine_kt / c.faostat_kt
c.to_csv(RES / "check_faostat_by_source.csv", index=False)
s = c.groupby(["country", "source", "gas"]).ratio_mine_to_faostat.agg(["mean", "min", "max"]).round(3).reset_index()
s.to_csv(RES / "check_faostat_summary.csv", index=False)

# ---- 2. National inventories, 2020, in kt of gas
# India: Fourth Biennial Update Report, national inventory tables for 2020 (Gg = kt).
# Spain: NID 2026, Tables 5.1.1, 5.3.1 and 5.6.1, in kt CO2e with AR5 values, converted back to kt of gas.
GW_CH4, GW_N2O = 28, 265
nat = [
    ("India", "Enteric fermentation", "CH4", 10601.54), ("India", "Manure management", "CH4", 184.29),
    ("India", "Manure management", "N2O", 29.68), ("India", "Rice cultivation", "CH4", 3225.01),
    ("India", "Agricultural soils", "N2O", 304.64), ("India", "Burning of crop residues", "CH4", 279.55),
    ("India", "Burning of crop residues", "N2O", 7.25),
    ("Spain", "Enteric fermentation", "CH4", 16890 / GW_CH4), ("Spain", "Manure management", "CH4", 8722.2 / GW_CH4),
    ("Spain", "Manure management", "N2O", (10279 - 8722.2) / GW_N2O), ("Spain", "Rice cultivation", "CH4", 1051 / GW_CH4),
    ("Spain", "Agricultural soils", "N2O", 6548 / GW_N2O),
]
nat = pd.DataFrame(nat, columns=["country", "source", "gas", "national_kt"])
SOILS = ["Synthetic fertilisers", "Manure applied to soils", "Manure left on pasture", "Crop residues"]
m20 = m[m.year == 2020].copy()
m20["source"] = m20.source.where(~m20.source.isin(SOILS), "Agricultural soils")
m20 = m20.groupby(["country", "source", "gas"], as_index=False).mine_kt.sum()
f20 = f[f.year == 2020].copy(); f20["source"] = f20.source.where(~f20.source.isin(SOILS), "Agricultural soils")
f20 = f20.groupby(["country", "source", "gas"], as_index=False).faostat_kt.sum()
n = nat.merge(m20, on=["country", "source", "gas"], how="left").merge(f20, on=["country", "source", "gas"], how="left")
n["mine_minus_national_pct"] = (n.mine_kt / n.national_kt - 1) * 100
n["co2e_mine_kt"] = n.mine_kt * n.gas.map({"CH4": GW_CH4, "N2O": GW_N2O})
n["co2e_national_ar5_kt"] = n.national_kt * n.gas.map({"CH4": GW_CH4, "N2O": GW_N2O})
n.to_csv(RES / "check_national_2020.csv", index=False)
t = n.groupby("country")[["co2e_mine_kt", "co2e_national_ar5_kt"]].sum()
t["mine_minus_national_pct"] = (t.co2e_mine_kt / t.co2e_national_ar5_kt - 1) * 100
t.to_csv(RES / "check_national_2020_totals.csv")

# ---- 3. India against Spain
tot = pd.read_csv(RES / "inventory_total.csv")
land = pd.read_csv(A / "agricultural_land.csv"); land = land[land.Item == "Agricultural land"].rename(columns={"Area": "country", "Year": "year", "Value": "agri_land_1000ha"})
st = pd.read_csv(A / "livestock_stocks.csv").rename(columns={"Area": "country", "Year": "year"})
bov = st[st.Item.isin(["Cattle", "Buffalo"])].groupby(["country", "year"]).Value.sum().rename("cattle_buffalo_head").reset_index()
ent = inv[inv.source == "Enteric fermentation"][["country", "year", "ch4_kt"]].rename(columns={"ch4_kt": "enteric_ch4_kt"})
liv = inv[inv.source.isin(["Enteric fermentation", "Manure management", "Manure applied to soils", "Manure left on pasture"])].groupby(["country", "year"]).co2e_kt.sum().rename("livestock_co2e_kt").reset_index()
k = tot.merge(land[["country", "year", "agri_land_1000ha"]], on=["country", "year"]).merge(bov, on=["country", "year"]).merge(ent, on=["country", "year"]).merge(liv, on=["country", "year"])
k["tco2e_per_ha_agri_land"] = k.co2e_kt / k.agri_land_1000ha
k["livestock_share"] = k.livestock_co2e_kt / k.co2e_kt
k["ch4_share_of_co2e"] = k.ch4_kt * GW_CH4 / k.co2e_kt
share = inv.pivot_table(index=["country", "year"], columns="source", values="co2e_kt")
share = share.div(share.sum(axis=1), axis=0).reset_index()
k.to_csv(RES / "india_vs_spain_indicators.csv", index=False); share.to_csv(RES / "source_mix_shares.csv", index=False)
pd.set_option("display.width", 220)
print(s.to_string(index=False)); print(n.round(1).to_string(index=False)); print(t.round(1))
print(k[k.year.isin([2001, 2020, 2023])].round(3).to_string(index=False)); print(share[share.year == 2020].round(3).T)
