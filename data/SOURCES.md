# Sources and licence notes

All files were accessed on 4 December 2026.

## Activity data, in data/activity

| File | Source | Bulk file | Licence |
|---|---|---|---|
| livestock_stocks.csv | FAOSTAT, Emissions from livestock, element "Stocks", source "FAO TIER 1" | Emissions_livestock_E_All_Data_(Normalized).zip | CC BY 4.0 |
| crops_area_production.csv | FAOSTAT, Crops and livestock products | Production_Crops_Livestock_E_All_Data_(Normalized).zip | CC BY 4.0 |
| nitrogen_fertiliser_use.csv | FAOSTAT, Fertilizers by Nutrient, element "Agricultural Use" | Inputs_FertilizersNutrient_E_All_Data_(Normalized).zip | CC BY 4.0 |
| agricultural_land.csv | FAOSTAT, Land Use | Inputs_LandUse_E_All_Data_(Normalized).zip | CC BY 4.0 |
| faostat_emissions_totals_check.csv | FAOSTAT, Emissions Totals, source "FAO TIER 1". Used only as a check | Emissions_Totals_E_All_Data_(Normalized).zip | CC BY 4.0 |

Bulk files come from https://bulks-faostat.fao.org/production/ followed by the file name. The FAOSTAT flag column is kept: A official, E estimated, I imputed, X from an international organisation.

## Factors

| File | Source |
|---|---|
| factors_livestock.csv | IPCC 2006, Volume 4, Chapter 10: Tables 10.10, 10.11, 10.14, 10.15, 10.19 and Annex Tables 10A-4 to 10A-9 |
| factors_mms_shares.csv | IPCC 2006, Volume 4, Chapter 10: Annex Tables 10A-4 to 10A-8. Two rows per country are my assumptions and say so |
| factors_mms_systems.csv | IPCC 2006, Volume 4, Chapter 10: Tables 10.21, 10.22 and 10.23 |
| factors_crops.csv | IPCC 2006, Volume 4, Chapter 11: Table 11.2. Chapter 2: Tables 2.4 and 2.6 |
| factors_rice_water.csv | Shares: India Fourth Biennial Update Report, section 3.C; Spain NID 2026, Table 5.5.3. Scaling factors: IPCC 2019 Refinement, Volume 4, Chapter 5, Table 5.12 |
| factors_other.csv | IPCC 2006, Volume 4, Chapter 11: Tables 11.1 and 11.3. Chapter 2: Table 2.5. IPCC 2019 Refinement, Chapter 5: Tables 5.11, 5.11A and 5.13. IPCC AR5 for global warming potentials |

IPCC 2006 Table 10.11 was replaced by a corrigendum in 2009. I read the table from the chapter file now on the IPCC site.

## Checks

| Document | Used for | Link |
|---|---|---|
| India: Fourth Biennial Update Report to the UNFCCC | 2020 inventory by category and gas, rice water regimes, global warming potentials used | https://unfccc.int/documents/645149 |
| Spain: Documento de Inventario Nacional, edition 2026 | Tables 5.1.1, 5.3.1, 5.5.3 and 5.6.1 | https://libreria.miteco.gob.es/libro/documento-de-inventario-nacional-de-gases-de-efecto-invernadero-1990-2024_5416/ |
| FAOSTAT methodological notes | How FAOSTAT computes its Tier 1 figures | https://files-faostat.fao.org/internal/GLE/GLE_e.pdf and https://files-faostat.fao.org/internal/GCE/GCE_e.pdf |
