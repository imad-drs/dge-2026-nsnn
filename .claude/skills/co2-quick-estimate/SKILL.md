---
name: co2-quick-estimate
description: Compute a quick carbon footprint (scope 1, 2 and main scope 3) of a plant, product or project and the CO2 avoided by a solution, with emission factors tagged. Use for decarbonization, energy or sustainability challenges.
---

# CO2 quick estimate

1. List activity data by source: natural gas (Nm³ or kWh), electricity (kWh), diesel/petrol (L), LPG, process emissions (e.g. clinker, chemical reactions), refrigerant leaks, transport, waste.
2. Apply emission factors. Defaults in `cheatsheets/carbon-accounting.md` (all to verify):
   - Natural gas ~0.20 kg CO2/kWh (≈2.0 kg/Nm³)
   - Diesel ~2.68 kg CO2/L, petrol ~2.3 kg CO2/L
   - Algerian grid electricity ~0.5–0.6 kg CO2/kWh [ASSUMPTION]
3. Split into scope 1 (direct fuel, process), scope 2 (purchased electricity/heat), scope 3 (main upstream/downstream only if relevant).
4. Table + Pareto (sorted bar chart). State the share of the top source.
5. For each solution: CO2 avoided/yr = activity reduced × factor. Also cost per t CO2 avoided = (annualised CAPEX + ΔOPEX) / t avoided.
6. Use `calc/dge_calcs.py` functions `co2_from_*` and `abatement_cost`.

Mention CBAM (EU carbon border adjustment) when the client exports to Europe (steel, cement, aluminium, fertilisers, hydrogen, electricity).
