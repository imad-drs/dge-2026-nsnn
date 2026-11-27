# Worked example: water desalination

This shows the 7-step workflow on a made-up brief. Numbers are tagged. `[ESTIMATE]` and `[ASSUMPTION]` values are for practice only. **Verify any number before using it in a real pitch.**

> **Practice brief:** "A coastal city in western Algeria needs 50,000 m³/day of extra drinking water by 2030. The utility wants a solution that is affordable, low-carbon and reliable. Propose a solution."

---

## Step 1: Frame (0:00–0:50)

**Prompt used** (with `problem-framer` agent):
> Here is our brief: [paste]. Give the real goal with a number, KPIs, baseline we need, constraints, stakeholders, scope in/out, and what a winning final slide says.

**Problem brief v1:**
- **Goal:** supply 50,000 m³/day of potable water by 2030 at a water cost ≤ current desalination cost, with at least 40% lower CO2 per m³ than a grid-powered plant.
- **KPIs:** cost per m³ (DA/m³ or $/m³), energy per m³ (kWh/m³), CO2 per m³ (kg/m³), availability (%).
- **Baseline needed:** energy use of a standard seawater reverse osmosis (SWRO) plant, grid emission factor, water cost, existing Algerian plants.
- **Constraints:** coastal site, Mediterranean seawater (higher salinity than ocean), grid mostly gas-fired, electricity price subsidised, brine discharge rules, 4 years to build.
- **Stakeholders:** water utility (ADE / SEAAL-type operator), Ministry of Water Resources, Sonelgaz (power), the city, fishermen and the environment (brine).
- **Scope in:** technology choice, energy supply, monitoring, business case. **Out:** water distribution network inside the city.
- **Winning slide:** "50,000 m³/day, X% cheaper to run and Y% less CO2, thanks to solar + smart monitoring, ready in 2029."

## Step 2: Split (0:50–1:05)

| Task | Owner (role) | Deliverable | Deadline | Consumer |
|---|---|---|---|---|
| Desal technologies compared (RO, MSF, MED, ED), energy and cost numbers | Researcher | Research log, comparison table | 1:45 | Analyst, Pitcher |
| Algerian context: existing plants, grid factor, electricity price, solar resource | Researcher (2nd half) | Research log | 2:15 | Analyst |
| Baseline model: energy, CO2, cost of a 50,000 m³/d SWRO | Analyst | Python output + chart | 2:45 | Everyone |
| What can sensors/electronics improve in an RO plant? | Engineer | 1-page list with numbers | 2:15 | Options matrix |
| Slide skeleton, visual identity, process diagram of RO | Designer | Slides v0 | 2:00 | Pitcher |
| Jury questions on desalination | Red-teamer / Lead | 10 questions | 3:00 | Pitcher |

## Step 3: Research (1:05–2:15)

**Questions (20 min each):**
1. What energy does each desalination technology need per m³? Which is standard today?
2. What does Algeria already have, and what is the grid's CO2 per kWh?
3. Where is energy lost in an RO plant, and what improves it?
4. What happens to the brine, and can it be valued?

**Research log extract:**

| Fact | Value | Tag |
|---|---|---|
| SWRO energy use, modern plant with energy recovery | ~3–4 kWh/m³ | [SOURCE: verify via IDA / IEA desalination reports] |
| Thermodynamic minimum for seawater at 50% recovery | ~1.1 kWh/m³ | [SOURCE: verify, textbook value] |
| Thermal desalination (MSF) | much higher, mostly heat | [SOURCE: verify] |
| Brackish water RO | ~0.5–1.5 kWh/m³ | [SOURCE: verify] |
| Typical RO recovery on seawater | 40–50% | [SOURCE: verify] |
| Algeria relies heavily on desalination for coastal cities, with large SWRO plants (e.g. Magtaa near Oran, Hamma in Algiers) and new 300,000 m³/d plants in the 2020s | | [SOURCE: verify names and capacities on official sites / news] |
| Algerian grid emission factor | ~0.5–0.6 kg CO2/kWh (mostly natural gas) | [ASSUMPTION: verify] |
| PV yield in northern Algeria | ~1,600–1,800 kWh per kWp per year | [ESTIMATE: verify with PVGIS] |
| Industrial electricity price in Algeria | low, subsidised | [ASSUMPTION: use 0.04 $/kWh, test 0.08] |

**Insight:** energy is the biggest operating cost of SWRO (often a third to a half of the water cost) and its main CO2 source. That is the lever.

## Step 4: Estimate (2:15–3:00)

Fermi baseline (run with `calc/dge_calcs.py`):
- Energy: 50,000 m³/d × 3.5 kWh/m³ = **175 MWh/day** ≈ **7.3 MW** average load ≈ **64 GWh/year**.
- CO2: 64 GWh × 0.55 kg/kWh ≈ **35,000 t CO2/year** ≈ **1.9 kg CO2/m³**.
- Electricity cost: 64 GWh × 0.04 $/kWh ≈ **2.6 M$/year** (×2 if unsubsidised).
- Seawater intake: at 45% recovery, ~111,000 m³/d in, ~61,000 m³/d of brine out.

Biggest levers: (1) carbon intensity of the electricity, (2) kWh per m³, (3) membrane fouling and cleaning downtime.

## Step 5: Generate and decide (3:00–4:00)

| Option | Impact on KPI | Cost | Feasible in Algeria | Innovation | Time | Risk | Score /30 |
|---|---|---|---|---|---|---|---|
| A. Solar PV plant feeding the RO (grid backup) | 5 | 3 | 5 | 2 | 4 | 4 | 23 |
| B. Smart fouling monitoring (sensors + ML, predictive cleaning) | 3 | 5 | 4 | 5 | 5 | 4 | **26** |
| C. Flexible RO that follows solar output | 4 | 4 | 3 | 4 | 3 | 3 | 21 |
| D. Brine valorisation (salt, minerals) | 2 | 2 | 2 | 4 | 2 | 2 | 14 |
| E. Thermal desal with waste heat from industry | 3 | 2 | 2 | 3 | 2 | 2 | 14 |

Scores 1–5 each, 5 = best. Weights equal here; the real matrix should weight the jury criteria.

**Decision:** main solution **A + B** = "solar-assisted SWRO with a smart monitoring layer", with C on the roadmap and D as a long-term option. B is where the team's sensor/electronics strength shows, which supports the innovation criterion.

## Step 6: Build proof (4:00–6:30)

- **PV sizing:** 20 MWp × 1,700 kWh/kWp ≈ 34 GWh/yr ≈ 53% of plant energy → ~18,700 t CO2/yr avoided. [ESTIMATE]
- **PV economics:** 20 MWp × ~0.6 $/W ≈ 12 M$ CAPEX [ASSUMPTION]. Savings 34 GWh × 0.04 = 1.36 M$/yr → simple payback ~9 years. At 0.08 $/kWh: ~4.4 years. **Sensitivity is the story:** subsidised electricity hides the real value; the state saves gas it can export.
- **Smart monitoring:** pressure, flow, conductivity, temperature, turbidity/SDI sensors per RO train; a model that predicts fouling and schedules cleaning. Assume 5% energy saving + longer membrane life [ASSUMPTION, find a source]. 5% of 64 GWh = 3.2 GWh/yr ≈ 128–256 k$/yr, system cost ~100 k$ → payback < 1 year. [ESTIMATE]
- **Architecture diagram** (Engineer + Designer): sensors → edge controller (ESP32 / PLC gateway) → data platform → dashboard + alerts → operators.
- **Risks:** sand on PV (cleaning), data quality, operator adoption, brine impact.

## Step 7: Pitch (6:30–8:00)

1. "Every m³ of desalinated water in Algeria burns gas: ~1.9 kg CO2." (shocking number)
2. Coastal cities depend on desalination; demand grows, energy is the main cost.
3. Baseline chart: energy breakdown, 64 GWh/yr, 35 kt CO2.
4. Solution diagram: PV + smart monitoring layer.
5. How it works: sensors, fouling model, PV sizing.
6. Numbers: −53% CO2 from PV, −5% energy from monitoring, payback table with sensitivity.
7. Roadmap: pilot on one RO train (6 months) → full plant → replicate across plants. Ask: pilot partner.

Backup slides: technology comparison, sensor list, cost assumptions, brine plan, risk table.

---

## What to copy from this example
- The brief had a **number** in the goal from minute 50.
- Research was **question-driven** and logged with tags.
- The Fermi baseline showed **where the lever is** before anyone designed anything.
- The chosen solution **used the team's strengths** (sensors, electronics, data).
- The pitch led with **one number** and closed with a **roadmap and an ask**.
