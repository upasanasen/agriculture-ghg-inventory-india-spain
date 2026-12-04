"""Tier 1 agricultural GHG inventory for India and Spain, 2001 to 2023.

Emissions are computed from FAOSTAT activity data and IPCC default factors.
Nothing here reads a finished emission figure. Factors and their IPCC table
numbers are in data/factors_*.csv.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
D, A, RES = ROOT / "data", ROOT / "data" / "activity", ROOT / "results"
RES.mkdir(exist_ok=True)
N2O = 44.0 / 28.0


def load():
    o = pd.read_csv(D / "factors_other.csv").set_index("factor").value
    return dict(o=o, liv=pd.read_csv(D / "factors_livestock.csv"), shares=pd.read_csv(D / "factors_mms_shares.csv"),
                sysf=pd.read_csv(D / "factors_mms_systems.csv"), rice=pd.read_csv(D / "factors_rice_water.csv"),
                crops=pd.read_csv(D / "factors_crops.csv"), stocks=pd.read_csv(A / "livestock_stocks.csv"),
                fert=pd.read_csv(A / "nitrogen_fertiliser_use.csv"), prod=pd.read_csv(A / "crops_area_production.csv"))


def system_class(group):
    return {"buffalo": "other_cattle"}.get(group, group)


def livestock(F, overrides=None):
    """Enteric CH4, manure CH4, and the manure nitrogen chain, per species and year."""
    o, liv = F["o"], F["liv"].copy()
    if overrides is not None:
        liv = liv.merge(overrides, on=["country", "species"], how="left")
        liv["manure_ch4_ef"] = liv.manure_ch4_ef_alt.fillna(liv.manure_ch4_ef)
    st = F["stocks"].rename(columns={"Area": "country", "Item": "faostat_item", "Year": "year", "Value": "head"})
    x = st.merge(liv, on=["country", "faostat_item"])
    x["enteric_ch4_t"] = x["head"] * x.enteric_ef / 1000
    x["manure_ch4_t"] = x["head"] * x.manure_ch4_ef / 1000
    x["nex_kg_head"] = x.nex_rate * x.mass_kg / 1000 * 365            # IPCC 2006 Eq. 10.30
    x["n_excreted_t"] = x["head"] * x.nex_kg_head / 1000
    sh = F["shares"].copy(); sh["animal_class"] = sh.group.map(system_class)
    sh = sh.merge(F["sysf"], on=["system", "animal_class"], how="left")
    rows = []
    for _, r in x.iterrows():
        s = sh[(sh.country == r.country) & (sh.group == r.group)]
        n = r.n_excreted_t
        prp = n * s[s.system == "pasture"].share.sum()
        m = s[~s.system.isin(["pasture", "burned_for_fuel"])]
        n_ms = n * m.share
        rows.append(dict(country=r.country, year=r.year, species=r.species,
                         n_pasture_t=prp, n_managed_t=n_ms.sum(), n_burned_fuel_t=n * s[s.system == "burned_for_fuel"].share.sum(),
                         mm_direct_n2o_t=(n_ms * m.ef3_n2o_n_per_n).sum() * N2O,
                         mm_indirect_n2o_t=(n_ms * m.frac_gas).sum() * o.EF4 * N2O,
                         n_applied_t=(n_ms * (1 - m.frac_loss)).sum(),
                         pasture_direct_n2o_t=prp * r.ef3_prp * N2O))
    x = x.merge(pd.DataFrame(rows), on=["country", "year", "species"])
    ind = o.FracGASM * o.EF4 + o.FracLEACH * o.EF5
    x["pasture_indirect_n2o_t"] = x.n_pasture_t * ind * N2O
    x["applied_direct_n2o_t"] = x.n_applied_t * o.EF1 * N2O
    x["applied_indirect_n2o_t"] = x.n_applied_t * ind * N2O
    return x


def fertiliser(F):
    o = F["o"]
    f = F["fert"].rename(columns={"Area": "country", "Year": "year", "Value": "n_t"})[["country", "year", "n_t"]]
    f["fert_direct_n2o_t"] = f.n_t * o.EF1 * N2O
    f["fert_indirect_n2o_t"] = f.n_t * (o.FracGASF * o.EF4 + o.FracLEACH * o.EF5) * N2O
    return f


def rice(F):
    o = F["o"]
    a = F["prod"]; a = a[(a.Item == "Rice") & (a.Element == "Area harvested")].rename(columns={"Area": "country", "Year": "year", "Value": "area_ha"})
    w = F["rice"].assign(x=lambda d: d.share * d.sfw).groupby("country").x.sum()
    a = a[["country", "year", "area_ha"]].copy()
    a["sfw_weighted"] = a.country.map(w)
    a["ef_kg_ha_day"] = a.country.map(lambda c: o[f"rice_EFc_{c}"]) * a.sfw_weighted * o.rice_SFp * o.rice_SFo   # Eq. 5.2
    a["days"] = a.country.map(lambda c: o[f"rice_days_{c}"])
    a["rice_ch4_t"] = a.area_ha * a.ef_kg_ha_day * a.days / 1000                                              # Eq. 5.1
    return a


def crops(F):
    """Crop residue N2O (Eq. 11.6, 11.7) and residue burning CH4 and N2O (Eq. 2.27)."""
    o, c = F["o"], F["crops"]
    p = F["prod"].pivot_table(index=["Area", "Item", "Year"], columns="Element", values="Value").reset_index()
    p = p.rename(columns={"Area": "country", "Item": "faostat_item", "Year": "year", "Area harvested": "area_ha", "Production": "prod_t"})
    x = p.merge(c, on="faostat_item").dropna(subset=["area_ha", "prod_t"])
    x = x[x.area_ha > 0].copy()
    x["crop_dm_kg_ha"] = x.prod_t / x.area_ha * 1000 * x.dry
    x["agdm_t_ha"] = x.crop_dm_kg_ha / 1000 * x.slope + x.intercept
    r_ag = x.agdm_t_ha * 1000 / x.crop_dm_kg_ha
    r_bg = x.r_bg_bio * (x.agdm_t_ha * 1000 + x.crop_dm_kg_ha) / x.crop_dm_kg_ha
    burnt = x.area_ha * o.burn_fraction_area * x.burn_cf.fillna(0) * x.burn_mb_cf_t_ha.notna()
    x["residue_n_t"] = x.crop_dm_kg_ha * (x.area_ha - burnt) * (r_ag * x.n_ag + r_bg * x.n_bg) / 1000
    x["residue_direct_n2o_t"] = x.residue_n_t * o.EF1 * N2O
    x["residue_indirect_n2o_t"] = x.residue_n_t * o.FracLEACH * o.EF5 * N2O
    x["biomass_burned_t"] = (x.area_ha * o.burn_fraction_area * x.burn_mb_cf_t_ha).fillna(0)
    x["burn_ch4_t"] = x.biomass_burned_t * o.burn_Gef_CH4 / 1000
    x["burn_n2o_t"] = x.biomass_burned_t * o.burn_Gef_N2O / 1000
    return x


def inventory(F, overrides=None):
    o = F["o"]
    lv, fe, ri, cr = livestock(F, overrides), fertiliser(F), rice(F), crops(F)
    g = lv.groupby(["country", "year"]).sum(numeric_only=True)
    c = cr.groupby(["country", "year"]).sum(numeric_only=True)
    fe, ri = fe.set_index(["country", "year"]), ri.set_index(["country", "year"])
    rows = []
    for key in g.index:
        def add(source, ch4=0.0, n2o=0.0):
            rows.append(dict(country=key[0], year=key[1], source=source, ch4_t=ch4, n2o_t=n2o))
        add("Enteric fermentation", ch4=g.loc[key, "enteric_ch4_t"])
        add("Manure management", ch4=g.loc[key, "manure_ch4_t"], n2o=g.loc[key, "mm_direct_n2o_t"] + g.loc[key, "mm_indirect_n2o_t"])
        add("Rice cultivation", ch4=ri.loc[key, "rice_ch4_t"])
        add("Synthetic fertilisers", n2o=fe.loc[key, "fert_direct_n2o_t"] + fe.loc[key, "fert_indirect_n2o_t"])
        add("Manure applied to soils", n2o=g.loc[key, "applied_direct_n2o_t"] + g.loc[key, "applied_indirect_n2o_t"])
        add("Manure left on pasture", n2o=g.loc[key, "pasture_direct_n2o_t"] + g.loc[key, "pasture_indirect_n2o_t"])
        add("Crop residues", n2o=c.loc[key, "residue_direct_n2o_t"] + c.loc[key, "residue_indirect_n2o_t"])
        add("Burning of crop residues", ch4=c.loc[key, "burn_ch4_t"], n2o=c.loc[key, "burn_n2o_t"])
    inv = pd.DataFrame(rows)
    inv["ch4_kt"], inv["n2o_kt"] = inv.ch4_t / 1000, inv.n2o_t / 1000
    inv["co2e_kt"] = inv.ch4_kt * o.GWP_CH4 + inv.n2o_kt * o.GWP_N2O
    return inv.drop(columns=["ch4_t", "n2o_t"]), lv, fe.reset_index(), ri.reset_index(), cr


if __name__ == "__main__":
    F = load()
    inv, lv, fe, ri, cr = inventory(F)
    inv.to_csv(RES / "inventory_by_source.csv", index=False)
    lv.drop(columns=[c for c in lv.columns if c.endswith("_ref")]).to_csv(RES / "detail_livestock.csv", index=False)
    ri.to_csv(RES / "detail_rice.csv", index=False); fe.to_csv(RES / "detail_fertiliser.csv", index=False)
    cr.drop(columns=["ref"]).to_csv(RES / "detail_crops.csv", index=False)
    tot = inv.groupby(["country", "year"])[["ch4_kt", "n2o_kt", "co2e_kt"]].sum().reset_index()
    tot.to_csv(RES / "inventory_total.csv", index=False)
    pd.set_option("display.width", 200)
    print(inv[inv.year == 2020].round(1).to_string(index=False)); print(tot[tot.year.isin([2001, 2020, 2023])].round(0).to_string(index=False))
