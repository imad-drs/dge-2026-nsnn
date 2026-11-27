---
name: feasibility-calcs
description: Run standard engineering and economic feasibility calculations (energy balance, PV and battery sizing, pump and motor savings, heat recovery, payback, NPV, LCOE, cost per m3) using the team's Python library. Use during the proof step.
---

# Feasibility calculations

Use `calc/dge_calcs.py` (import it or copy the functions). Each calc prints inputs, formula and result with units.

## Typical checks
- **Energy balance**: inputs = outputs + losses. Heat: Q = m·cp·ΔT. Electric: E = P·t.
- **PV sizing**: kWp = annual kWh needed / specific yield (kWh/kWp/yr). Area ≈ 5–6 m²/kWp.
- **Battery**: kWh = daily energy to shift / depth of discharge / efficiency.
- **Pumps & fans with VSD**: power ∝ speed³ (affinity laws), so 80% speed ≈ 51% power.
- **Heat recovery**: Q = m·cp·ΔT × effectiveness.
- **Economics**: simple payback = CAPEX / annual savings; NPV with discount rate; LCOE = annualised cost / annual energy.
- **Sensitivity**: ±30% on CAPEX and savings, energy price ×1 and ×3.

## Output
A table: Quantity | Formula | Inputs | Result | Unit | Tag. Then one sentence: "So what?".
