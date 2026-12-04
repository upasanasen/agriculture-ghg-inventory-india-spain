"""Excel workbook for the 2020 inventory, one sheet per source, with live formulas.

The full 2001 to 2023 series is in results/. This workbook lets a reader audit one
year by hand: activity data and factors are typed in blue, everything else is a formula.
"""
from pathlib import Path
import importlib.util
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("inv", ROOT / "scripts" / "01_inventory.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
F = m.load(); inv, lv, fe, ri, cr = m.inventory(F); o = F["o"]; Y = 2020
A, HEAD, BLUE = "Arial", PatternFill("solid", fgColor="14211D"), Font(name="Arial", color="0000FF")
wb = Workbook()


def sheet(name, headers, widths):
    ws = wb.create_sheet(name)
    for i, h in enumerate(headers, 1):
        c = ws.cell(1, i, h); c.font = Font(name=A, bold=True, color="FFFFFF"); c.fill = HEAD; c.alignment = Alignment(wrap_text=True, vertical="center")
    for i, w in enumerate(widths, 1): ws.column_dimensions[chr(64 + i)].width = w
    ws.row_dimensions[1].height = 45; ws.freeze_panes = "A2"
    return ws


def put(ws, r, c, v, inp=False, fmt=None):
    cell = ws.cell(r, c, v); cell.font = BLUE if inp else Font(name=A)
    if fmt: cell.number_format = fmt
    return cell


ws = wb.active; ws.title = "About"
for i, t in enumerate(["Agriculture GHG inventory, India and Spain. Audit workbook for 2020",
                       "Tier 1: emissions = activity data x IPCC default factor. Activity data from FAOSTAT.",
                       "Blue cells are inputs (activity data and factors). Black cells are formulas.",
                       "Factors sheet lists shared factors and global warming potentials (IPCC AR5: CH4 28, N2O 265).",
                       "One sheet per source. The Summary sheet adds them up by gas and in CO2e.",
                       "Manure nitrogen (kg N in each pathway) is computed in scripts/01_inventory.py and entered here as input.",
                       "Author: Upasana Sen."], 1):
    ws.cell(i, 1, t).font = Font(name=A, bold=(i == 1), size=14 if i == 1 else 11)
ws.column_dimensions["A"].width = 120

wf = sheet("Factors", ["Factor", "Value", "Unit", "Source"], [22, 12, 30, 70])
frow = {}
for r, (k, row) in enumerate(pd.read_csv(ROOT / "data" / "factors_other.csv").set_index("factor").iterrows(), 2):
    put(wf, r, 1, k); put(wf, r, 2, float(row.value), True); put(wf, r, 3, row.unit); put(wf, r, 4, row.ref); frow[k] = f"Factors!$B${r}"
N2O = "44/28"

L = lv[lv.year == Y].sort_values(["country", "species"]).reset_index(drop=True)
we = sheet("Enteric", ["Country", "Species", "Head", "EF (kg CH4/head/yr)", "IPCC table", "CH4 (kt)"], [10, 18, 16, 14, 34, 14])
wm = sheet("Manure CH4", ["Country", "Species", "Head", "EF (kg CH4/head/yr)", "IPCC table", "CH4 (kt)"], [10, 18, 16, 14, 40, 14])
wn = sheet("Manure N", ["Country", "Species", "Head", "N rate (kg N/1000 kg/day)", "Mass (kg)", "N excreted (t)", "N managed (t)", "N on pasture (t)",
                        "N applied to soils (t)", "Manure mgmt N2O, direct (kt)", "Manure mgmt N2O, indirect (kt)", "Pasture EF3", "Pasture N2O (kt)",
                        "Applied N2O (kt)"], [10, 18, 14, 12, 10, 14, 14, 14, 14, 14, 14, 10, 14, 14])
ind = f"({frow['FracGASM']}*{frow['EF4']}+{frow['FracLEACH']}*{frow['EF5']})"
for r, x in enumerate(L.itertuples(), 2):
    for ws_, ef, ref in ((we, x.enteric_ef, x.enteric_ref), (wm, x.manure_ch4_ef, x.manure_ch4_ref)):
        put(ws_, r, 1, x.country); put(ws_, r, 2, x.species); put(ws_, r, 3, float(x.head), True, "#,##0"); put(ws_, r, 4, float(ef), True)
        put(ws_, r, 5, ref); put(ws_, r, 6, f"=C{r}*D{r}/1000000", fmt="#,##0.0")
    put(wn, r, 1, x.country); put(wn, r, 2, x.species); put(wn, r, 3, float(x.head), True, "#,##0"); put(wn, r, 4, float(x.nex_rate), True); put(wn, r, 5, float(x.mass_kg), True)
    put(wn, r, 6, f"=C{r}*D{r}*E{r}/1000*365/1000", fmt="#,##0")
    put(wn, r, 7, float(x.n_managed_t), True, "#,##0"); put(wn, r, 8, float(x.n_pasture_t), True, "#,##0"); put(wn, r, 9, float(x.n_applied_t), True, "#,##0")
    put(wn, r, 10, float(x.mm_direct_n2o_t) / 1000, True, "0.000"); put(wn, r, 11, float(x.mm_indirect_n2o_t) / 1000, True, "0.000")
    put(wn, r, 12, float(x.ef3_prp), True); put(wn, r, 13, f"=H{r}*(L{r}+{ind})*{N2O}/1000", fmt="0.000")
    put(wn, r, 14, f"=I{r}*({frow['EF1']}+{ind})*{N2O}/1000", fmt="0.000")
nL = len(L) + 1

wr = sheet("Rice", ["Country", "Area harvested (ha)", "Baseline EF (kg CH4/ha/day)", "Weighted SFw", "SFp", "SFo", "Days", "CH4 (kt)"], [10, 18, 14, 12, 8, 8, 8, 14])
for r, c in enumerate(("India", "Spain"), 2):
    x = ri[(ri.country == c) & (ri.year == Y)].iloc[0]
    put(wr, r, 1, c); put(wr, r, 2, float(x.area_ha), True, "#,##0"); put(wr, r, 3, f"={frow['rice_EFc_' + c]}"); put(wr, r, 4, float(x.sfw_weighted), True, "0.0000")
    put(wr, r, 5, f"={frow['rice_SFp']}"); put(wr, r, 6, f"={frow['rice_SFo']}"); put(wr, r, 7, f"={frow['rice_days_' + c]}")
    put(wr, r, 8, f"=B{r}*C{r}*D{r}*E{r}*F{r}*G{r}/1000000", fmt="#,##0.0")
put(wr, 5, 1, "Weighted SFw = sum of share x SFw over water regimes. See data/factors_rice_water.csv.")

wfz = sheet("Fertiliser", ["Country", "Nitrogen applied (t N)", "Direct N2O (kt)", "Indirect N2O (kt)", "N2O (kt)"], [10, 20, 14, 14, 14])
for r, c in enumerate(("India", "Spain"), 2):
    x = fe[(fe.country == c) & (fe.year == Y)].iloc[0]
    put(wfz, r, 1, c); put(wfz, r, 2, float(x.n_t), True, "#,##0"); put(wfz, r, 3, f"=B{r}*{frow['EF1']}*{N2O}/1000", fmt="0.0")
    put(wfz, r, 4, f"=B{r}*({frow['FracGASF']}*{frow['EF4']}+{frow['FracLEACH']}*{frow['EF5']})*{N2O}/1000", fmt="0.0"); put(wfz, r, 5, f"=C{r}+D{r}", fmt="0.0")

Cx = cr[cr.year == Y].sort_values(["country", "crop"]).reset_index(drop=True)
wc = sheet("Crop residues", ["Country", "Crop", "Area (ha)", "Production (t)", "Residue N returned (t)", "N2O (kt)", "Biomass burned (t dry matter)",
                             "Burning CH4 (kt)", "Burning N2O (kt)"], [10, 14, 14, 16, 16, 12, 18, 14, 14])
for r, x in enumerate(Cx.itertuples(), 2):
    put(wc, r, 1, x.country); put(wc, r, 2, x.crop); put(wc, r, 3, float(x.area_ha), True, "#,##0"); put(wc, r, 4, float(x.prod_t), True, "#,##0")
    put(wc, r, 5, float(x.residue_n_t), True, "#,##0"); put(wc, r, 6, f"=E{r}*({frow['EF1']}+{frow['FracLEACH']}*{frow['EF5']})*{N2O}/1000", fmt="0.000")
    put(wc, r, 7, float(x.biomass_burned_t), True, "#,##0"); put(wc, r, 8, f"=G{r}*{frow['burn_Gef_CH4']}/1000000", fmt="0.000"); put(wc, r, 9, f"=G{r}*{frow['burn_Gef_N2O']}/1000000", fmt="0.0000")
nC = len(Cx) + 1

wsu = sheet("Summary", ["Country", "Source", "CH4 (kt)", "N2O (kt)", "CO2e (kt)"], [10, 28, 14, 14, 16])
r = 2; tot = {}
for c in ("India", "Spain"):
    start = r
    lines = [("Enteric fermentation", f'=SUMIF(Enteric!A2:A{nL},"{c}",Enteric!F2:F{nL})', "=0"),
             ("Manure management", f"=SUMIF('Manure CH4'!A2:A{nL},\"{c}\",'Manure CH4'!F2:F{nL})",
              f"=SUMIF('Manure N'!A2:A{nL},\"{c}\",'Manure N'!J2:J{nL})+SUMIF('Manure N'!A2:A{nL},\"{c}\",'Manure N'!K2:K{nL})"),
             ("Rice cultivation", f'=SUMIF(Rice!A2:A3,"{c}",Rice!H2:H3)', "=0"),
             ("Synthetic fertilisers", "=0", f'=SUMIF(Fertiliser!A2:A3,"{c}",Fertiliser!E2:E3)'),
             ("Manure applied to soils", "=0", f"=SUMIF('Manure N'!A2:A{nL},\"{c}\",'Manure N'!N2:N{nL})"),
             ("Manure left on pasture", "=0", f"=SUMIF('Manure N'!A2:A{nL},\"{c}\",'Manure N'!M2:M{nL})"),
             ("Crop residues", "=0", f"=SUMIF('Crop residues'!A2:A{nC},\"{c}\",'Crop residues'!F2:F{nC})"),
             ("Burning of crop residues", f"=SUMIF('Crop residues'!A2:A{nC},\"{c}\",'Crop residues'!H2:H{nC})", f"=SUMIF('Crop residues'!A2:A{nC},\"{c}\",'Crop residues'!I2:I{nC})")]
    for s, f1, f2 in lines:
        put(wsu, r, 1, c); put(wsu, r, 2, s); put(wsu, r, 3, f1, fmt="#,##0.0"); put(wsu, r, 4, f2, fmt="#,##0.0")
        put(wsu, r, 5, f"=C{r}*{frow['GWP_CH4']}+D{r}*{frow['GWP_N2O']}", fmt="#,##0"); r += 1
    put(wsu, r, 1, c); wsu.cell(r, 2, "Total").font = Font(name=A, bold=True)
    for col in "CDE": put(wsu, r, "CDE".index(col) + 3, f"=SUM({col}{start}:{col}{r-1})", fmt="#,##0")
    tot[c] = r; r += 2
wb.save(ROOT / "workbook" / "agriculture_ghg_inventory_2020.xlsx"); print("workbook written", tot)
