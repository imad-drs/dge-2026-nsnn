# Practice challenge 2: full mock (4 hours + Q&A)

**Purpose:** a dress rehearsal in DGE conditions. Fixed roles, real timer, real deliverable, a jury (the Red-teamer + the `devils-advocate-judge` agent, or invite a friend or teacher).

**Rules**
- 4 hours from reading the brief to the end of the pitch. No extensions.
- Fixed roles as you plan to hold them on the day.
- Pitch: 5 minutes, then 5 minutes of jury questions.
- Score with `practice/rubric.md`.

---

## The brief

> **"Decarbonise the dairy."** A mid-size dairy plant near Sétif produces pasteurised milk, yoghurt and cheese. Its owner faces rising costs and buyers (supermarkets, an export partner) are starting to ask for its carbon footprint. The owner wants a credible plan to **cut the plant's CO2 emissions by 40% by 2030** while staying profitable. Budget for investment: up to 150 M DA over 4 years. Present a solution and a business case.

### Data provided (fictional, use as given)
| Item | Value |
|---|---|
| Milk processed | 120,000 litres/day, 300 days/year |
| Natural gas (steam boiler for pasteurisation, cleaning, cheese) | 1,800,000 Nm³/year |
| Electricity (refrigeration ~55%, compressed air ~10%, pumps/motors ~20%, lighting/other ~15%) | 3,200,000 kWh/year |
| Diesel (own delivery trucks) | 180,000 litres/year |
| Boiler | 15 years old, ~80% efficiency, no economiser, condensate partly lost |
| Refrigeration | ammonia system, constant-speed compressors, cold rooms with old doors |
| Wastewater | 400 m³/day, high organic load (whey), treated in a basic lagoon |
| Site | 3 ha, flat, high solar resource, 1 km from a gas pipeline |
| Prices | gas 1.5 DA/Nm³ and electricity 5 DA/kWh [both fictional, assume subsidised; test ×3] |

Useful factors [verify before real use]:
- Natural gas: ~10.5 kWh/Nm³ (LHV ~9.5), ~2.0 kg CO2/Nm³
- Grid electricity Algeria: ~0.55 kg CO2/kWh [ASSUMPTION]
- Diesel: ~2.68 kg CO2/litre

---

## Timeline (4 h)

| Time | Step |
|---|---|
| 0:00–0:25 | Frame (problem brief, KPI, baseline needed) |
| 0:25–0:35 | Split (task board) |
| 0:35–1:10 | Research (20-min questions) |
| 1:10–1:35 | Estimate (baseline CO2 by source, Pareto chart) |
| 1:35–2:05 | Generate and decide (options matrix) **← freeze** |
| 2:05–3:15 | Build proof (sizing, CO2 saved, CAPEX, payback, sensor/monitoring system, risks) |
| 3:15–3:50 | Pitch prep (slides, script, Q&A list, 2 rehearsals) |
| 3:50–4:00 | Pitch |
| +5 min | Jury Q&A |
| +30 min | Retro |

## Things a strong answer usually includes (open only after the mock)
<details>
<summary>Spoilers</summary>

- A baseline by source: gas ≈ 3,600 t, electricity ≈ 1,760 t, diesel ≈ 480 t → total ≈ 5,840 t CO2/yr. Gas is the biggest lever (~60%).
- Quick wins on steam: economiser, condensate return, insulation, steam trap survey, boiler tuning (often 10–20% of gas).
- Heat pumps or heat recovery from the refrigeration system to pre-heat water for cleaning and pasteurisation (refrigeration rejects heat at the same time as the plant needs hot water).
- Solar: PV for electricity, and/or solar thermal for low-temperature process heat.
- Whey / wastewater → anaerobic digestion → biogas to replace part of the gas. Turns a waste problem into fuel.
- VSDs on compressors, pumps and fans; fix compressed air leaks; cold-room doors.
- A monitoring layer: sub-metering of steam, gas, electricity per line, with sensors and a dashboard to verify savings (measurement, reporting, verification). This is where the team's sensor/electronics profile shines.
- Business case: subsidised energy makes payback long. Show sensitivity at real/export prices, plus non-energy value (export market access, carbon footprint label, waste treatment cost avoided).
- A phased roadmap: year 1 quick wins + metering, years 2–3 heat recovery + PV, year 4 biogas.
</details>
