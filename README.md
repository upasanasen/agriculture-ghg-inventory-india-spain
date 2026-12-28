# LIEBIG — Livestock, Inputs & Emissions Baseline Inventory Guide

## Question

What are the farm-gate agricultural emissions of India and Spain by source and by gas? How far does my own Tier 1 inventory agree with FAOSTAT and with each country's official inventory?

I chose two countries on purpose. One method, applied to two very different farm systems, shows what the method captures and what it misses.

The rule I set myself: I do not download finished emission figures and present them. I compute emissions from activity data and IPCC default factors. Published figures are used only as a check.

## Short answer

| 2020 | India | Spain |
|---|---|---|
| Methane (kt CH4) | 18,653 | 1,001 |
| Nitrous oxide (kt N2O) | 721 | 57 |
| Total (MtCO2e, AR5) | 713.3 | 43.1 |
| Per hectare of agricultural land (tCO2e) | 4.00 | 1.65 |
| Change in total, 2001 to 2023 | +26.7% | -7.9% |

![Source mix](results/figures/01_source_mix_2020.png)

1. **The source mix differs sharply.** Enteric fermentation leads in both countries. After that, India's emissions come from fertiliser and rice, and Spain's from manure management, which is 28% of its total against 5% in India. Pigs produce 78% of Spain's manure methane in my inventory.
2. **My inventory matches FAOSTAT where the method is fully specified.** Enteric fermentation and synthetic fertiliser agree exactly in every year. Manure methane, manure N2O, crop residues and residue burning agree within about 7%.
3. **Tier 1 defaults overstate both national inventories.** On the same gases and the same global warming potentials, my 2020 total is 45% above India's and 24% above Spain's. The gap is the difference between regional defaults and country-specific factors. It is a finding, not an error.

![Against national inventories](results/figures/04_against_national_inventories_2020.png)

## Data

| Input | Source | Licence |
|---|---|---|
| Livestock numbers by species | FAOSTAT, Emissions from livestock domain, element "Stocks" | CC BY 4.0 |
| Rice area, crop area and production | FAOSTAT, Crops and livestock products | CC BY 4.0 |
| Synthetic nitrogen fertiliser use | FAOSTAT, Fertilizers by Nutrient | CC BY 4.0 |
| Agricultural land | FAOSTAT, Land Use | CC BY 4.0 |
| Emission factors | IPCC 2006 Guidelines, Volume 4, Chapters 2, 10 and 11. IPCC 2019 Refinement, Volume 4, Chapter 5, for rice | |
| Check 1 | FAOSTAT Emissions Totals, source "FAO TIER 1" | CC BY 4.0 |
| Check 2, India | Fourth Biennial Update Report to the UNFCCC, inventory year 2020 | |
| Check 2, Spain | Documento de Inventario Nacional (NID), edition 2026, series 1990 to 2024 | |

All files were downloaded on 4 December 2026. `data/SOURCES.md` has links and notes. Every factor sits in `data/factors_*.csv` next to its IPCC table number.

Period: 2001 to 2023. This is the latest year where the livestock, crop and fertiliser series all have data that FAOSTAT does not mark as a forecast.

## Method

Emissions = activity data x emission factor, source by source.

| Source | Gas | Activity data | Factors |
|---|---|---|---|
| Enteric fermentation | CH4 | Head by species | Tables 10.10 and 10.11 |
| Manure management | CH4 | Head by species | Tables 10.14 and 10.15, by annual mean temperature |
| Manure management | N2O | Nitrogen excreted, split by management system | Tables 10.19, 10.21, 10.22 and Annex Tables 10A-4 to 10A-9 |
| Manure applied to soils | N2O | Managed nitrogen left after storage losses | Tables 10.23, 11.1 and 11.3 |
| Manure left on pasture | N2O | Nitrogen excreted on pasture | Tables 11.1 and 11.3 |
| Synthetic fertilisers | N2O | Nitrogen applied | Tables 11.1 and 11.3 |
| Rice cultivation | CH4 | Area harvested | 2019 Refinement Tables 5.11, 5.11A, 5.12 and 5.13 |
| Crop residues | N2O | Area and production of 11 crops | Table 11.2, Tables 11.1 and 11.3 |
| Burning of crop residues | CH4, N2O | Area of wheat, maize and rice | Tables 2.4, 2.5 and 2.6 |

India uses the "Indian Subcontinent" rows where the IPCC gives them, "Asia" for nitrogen excretion, and "developing countries" elsewhere. Spain uses "Western Europe" and "developed countries".

I report CH4 and N2O separately first, then CO2-equivalent with the IPCC AR5 100-year values: 28 for CH4 and 265 for N2O.

**Which guideline.** IPCC 2006 for everything except rice. For rice I use the 2019 Refinement, because it replaced the single global baseline factor of 2006 with regional ones and added default cultivation periods.

## Results

### 2020 by source

| Source | India CH4 (kt) | India N2O (kt) | India CO2e (kt) | Spain CH4 (kt) | Spain N2O (kt) | Spain CO2e (kt) |
|---|---|---|---|---|---|---|
| Enteric fermentation | 14,303 | | 400,492 | 620 | | 17,348 |
| Manure management | 1,234 | 14.7 | 38,428 | 355 | 7.6 | 11,938 |
| Rice cultivation | 2,990 | | 83,709 | 24 | | 669 |
| Synthetic fertilisers | | 424.8 | 112,583 | | 22.1 | 5,845 |
| Manure applied to soils | | 40.1 | 10,638 | | 10.1 | 2,673 |
| Manure left on pasture | | 146.1 | 38,718 | | 10.8 | 2,853 |
| Crop residues | | 91.5 | 24,251 | | 6.1 | 1,618 |
| Burning of crop residues | 127 | 3.3 | 4,432 | 3 | 0.1 | 110 |
| **Total** | **18,653** | **720.6** | **713,251** | **1,001** | **56.7** | **43,054** |

The full series is in `results/inventory_by_source.csv`.

![Trend](results/figures/02_trend_indexed.png)

### Check 1: FAOSTAT, source by source

Ratio of my estimate to FAOSTAT's, mean of 2001 to 2023. A value of 1.00 means the same result.

| Source | Gas | India | Spain | Known difference in method |
|---|---|---|---|---|
| Enteric fermentation | CH4 | 1.00 | 1.00 | Same data, same factors |
| Synthetic fertilisers | N2O | 1.00 | 1.00 | Same data, same factors |
| Manure management | CH4 | 1.02 | 1.06 | Temperature: I use one national mean, FAOSTAT uses the FAO GAEZ dataset |
| Manure management | N2O | 1.05 | 1.03 | FAOSTAT takes system shares for small animals and poultry from the 1996 IPCC Guidelines. I assume them |
| Crop residues | N2O | 1.02 | 1.04 | Not traced |
| Burning of crop residues | CH4 | 0.94 | 1.00 | FAOSTAT also covers sugar cane |
| Manure applied to soils | N2O | 0.75 | 0.75 | Same as manure management N2O |
| Manure left on pasture | N2O | 0.63 | 1.07 | Same as manure management N2O |
| Rice cultivation | CH4 | 0.63 | 0.46 | Different guideline: FAOSTAT uses the 1996 IPCC factors |

![Agreement with FAOSTAT](results/figures/03_agreement_with_faostat.png)

### Check 2: national inventories, 2020

India's report uses older global warming potentials (CH4 21, N2O 310). So I compare in kilotonnes of gas, not in CO2e.

| Country | Source | Gas | National (kt) | Mine (kt) | Difference |
|---|---|---|---|---|---|
| India | Enteric fermentation | CH4 | 10,602 | 14,303 | +35% |
| India | Manure management | CH4 | 184 | 1,234 | +569% |
| India | Manure management | N2O | 29.7 | 14.7 | -51% |
| India | Rice cultivation | CH4 | 3,225 | 2,990 | -7% |
| India | Agricultural soils | N2O | 304.6 | 702.6 | +131% |
| India | Burning of crop residues | CH4 | 280 | 127 | -55% |
| Spain | Enteric fermentation | CH4 | 603 | 620 | +3% |
| Spain | Manure management | CH4 | 312 | 355 | +14% |
| Spain | Manure management | N2O | 5.9 | 7.6 | +29% |
| Spain | Rice cultivation | CH4 | 37.5 | 23.9 | -36% |
| Spain | Agricultural soils | N2O | 24.7 | 49.0 | +98% |

What explains the large gaps:

- **India, enteric fermentation.** India's report lists Tier 1 and Tier 2 methods with default and country-specific factors for this category. Its result is 26% below what the IPCC regional defaults give.
- **India, agricultural soils.** India applies a country-specific direct factor of 0.55% of nitrogen applied and a leaching fraction of 10%. The IPCC defaults I use are 1% and 30%.
- **India, manure methane.** The IPCC default per head, times 300 million cattle and buffalo, gives far more than India reports. I could not find India's factors in the report, so I cannot say more.
- **Spain, agricultural soils.** Spain's inventory reports 6,548 kt CO2e for this category. My Tier 1 result is about twice that. Spain uses national methods for this category. I have not traced which parameter drives the gap.
- **Spain, rice.** Spain uses a 138-day season and a correction for straw left on the field of 1.25 to 1.74. I use the 123-day default and no straw correction.

Two figures from my brief, checked against the documents themselves:

- India's agriculture sector at 406 MtCO2e in 2020, 13.72% of the national total: confirmed. The report gives 405,983 Gg of 2,958,589 Gg, with the older global warming potentials.
- Spain: the 2026 inventory gives agriculture at 33,249 kt of 267,707 kt gross in 2024, which is 12.4%. I did not check the 12.3% figure for 2025, which comes from a separate advance estimate.

### India against Spain

| Indicator, 2020 | India | Spain |
|---|---|---|
| Emissions per hectare of agricultural land (tCO2e) | 4.00 | 1.65 |
| Enteric methane per head of cattle and buffalo (kg CH4) | 42.9 | 64.3 |
| Methane share of total CO2e | 73% | 65% |
| Livestock share of total CO2e (enteric plus all manure) | 68% | 81% |
| Rice share of total CO2e | 12% | 2% |

India carries 1.71 cattle and buffalo per hectare of agricultural land against 0.25 in Spain, and applies 114 kg of fertiliser nitrogen per hectare against 41 kg. It also harvests 45 million hectares of rice. Per animal the picture reverses: the IPCC default for an Indian bovine is lower than for a Spanish one.

## Assumptions

| Assumption | Reason |
|---|---|
| Annual mean temperature: Spain 14 °C, India 26 °C | Needed to pick manure methane factors. Spain: AEMET reports 14.7 °C for 2020, 1.0 °C above the 1981 to 2010 mean. India: my assumption of a warm climate. The Indian factors barely change between 25 and 27 °C. |
| Sheep, goats, horses, mules, asses and camels leave all manure on pasture | IPCC 2006 gives no default system shares for these species. |
| All poultry manure is managed as "poultry with litter" | Same reason. |
| Poultry in India have the body mass the IPCC lists for developed countries | The IPCC gives no mass for developing countries. |
| Manure burned for fuel is left out of agricultural N2O | The IPCC treats burned dung outside this category. Half of Indian cattle and buffalo manure falls here. |
| Liquid slurry is counted with a natural crust | The IPCC gives two values. I use the higher one. |
| India's rice water regimes in 2020 apply to all years | The Biennial Update Report gives shares for 2020 only. I map "flood prone" to the regular rainfed factor. |
| No straw or organic amendment on rice | Tier 1 has no activity data for it. |
| 10% of wheat, maize and rice area is burnt | FAOSTAT's assumption, taken from the IPCC 2000 Good Practice Guidance. |
| No residue is removed from fields | IPCC default when no data exist. |
| Leaching fraction of 0.30 in both countries | IPCC default for wet or irrigated regions. Much of Spain is dry, so this overstates Spain. |
| Where the IPCC gives no loss fraction for a species and system, I borrow the nearest one | Each case is marked in `data/factors_mms_systems.csv`. |

## Limits

- Tier 1 uses regional defaults. The differences from the national inventories are expected.
- Land-use change, energy use on farms, liming, urea and emissions beyond the farm gate are out of scope.
- Organic soils, sewage sludge and compost are not included.
- Many FAOSTAT livestock figures for recent years are estimates, flagged "E" or "I" in the activity files.
- I read the 2019 Refinement rice tables through a text extraction of the IPCC PDF, not the PDF pages themselves. Two values were cross-checked: 1.56 for Europe against Spain's inventory document, and 0.85 for South Asia against a second source.

## How to reproduce

```
pip install -r requirements.txt
python scripts/01_inventory.py
python scripts/02_compare.py
python scripts/03_charts.py
python scripts/04_build_workbook.py
```

The scripts read only the files in `data/`. The workbook `workbook/agriculture_ghg_inventory_2020.xlsx` has one sheet per source for 2020, with live formulas, so the accounting can be audited by hand.

## References

- IPCC (2006). 2006 IPCC Guidelines for National Greenhouse Gas Inventories, Volume 4: Agriculture, Forestry and Other Land Use. https://www.ipcc-nggip.iges.or.jp/public/2006gl/vol4.html
- IPCC (2019). 2019 Refinement to the 2006 IPCC Guidelines, Volume 4, Chapter 5: Cropland.
- FAO. FAOSTAT: Emissions from livestock, Emissions from crops, Emissions Totals, Crops and livestock products, Fertilizers by Nutrient, Land Use. https://www.fao.org/faostat
- FAO. FAOSTAT methodological notes for the domains Emissions from livestock and Emissions from crops.
- Ministry of Environment, Forest and Climate Change, Government of India (2024). India: Fourth Biennial Update Report to the UNFCCC.
- Ministerio para la Transición Ecológica y el Reto Demográfico (2026). Documento de Inventario Nacional de Gases de Efecto Invernadero 1990-2024.
- AEMET (2021). Avance Climático Anual del año 2020 en España.

## Author

Upasana Sen. Code under the MIT licence. FAOSTAT data are reproduced under CC BY 4.0.
