# Carbon accounting in one page

## Scopes (GHG Protocol)
- **Scope 1**: direct emissions from sources you own: boilers, furnaces, vehicles, process reactions, refrigerant leaks.
- **Scope 2**: purchased electricity, steam, heat.
- **Scope 3**: everything else in the value chain: raw materials, transport, product use, end of life, business travel. Usually the largest but hardest.

## Emission factors (typical, verify)
| Source | Factor |
|---|---|
| Natural gas | ~0.20 kg CO2/kWh, ~2.0 kg CO2/Nm³ |
| Diesel | ~2.68 kg CO2/L |
| Petrol | ~2.3 kg CO2/L |
| LPG | ~3.0 kg CO2/kg |
| Coal | ~0.34 kg CO2/kWh |
| Algerian grid | ~0.5–0.6 kg CO2/kWh (mostly gas) [ASSUMPTION] |
| Cement clinker (process + fuel) | ~0.8–0.9 t CO2/t clinker |
| Grey hydrogen (from gas, SMR) | ~9–11 kg CO2/kg H2 |
| Methane global warming potential (100 yr) | ~28–30 × CO2 |
| Common refrigerants (R404A / R134a) | GWP ~3,900 / ~1,400; ammonia ≈ 0 |

## Method
1. Activity data × emission factor = emissions. Sum by scope.
2. Pareto: find the 1–2 sources that dominate.
3. Abatement hierarchy: avoid → reduce (efficiency) → substitute (electrify, renewables, fuel switch) → capture → offset (last).
4. **Abatement cost** (currency/t CO2) = (annualised CAPEX + ΔOPEX) / t CO2 avoided per year. Negative = saves money. Plot a MAC curve (marginal abatement cost) to rank options.

## Why it matters for Algerian industry
- **CBAM** (EU Carbon Border Adjustment Mechanism): EU importers of cement, steel, aluminium, fertilisers, hydrogen and electricity pay for embedded emissions (definitive phase from 2026). Algerian exporters (e.g. steel, cement, fertilisers) are exposed. Verify current scope.
- Pharma, food and consumer goods: buyers and export partners increasingly ask for footprints.
- Gas saved at home can be exported at higher value: a national-level argument when domestic prices are subsidised.
- Flaring and methane leaks in oil and gas are a big national lever.
