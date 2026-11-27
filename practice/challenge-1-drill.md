# Practice challenge 1: the drill (90 minutes)

**Purpose:** practise splitting tasks, working in parallel and merging. The solution itself can be simple. You are graded on process.

**Rules**
- Strict timer. The Lead calls every transition.
- Use the workflow (`workflow/WORKFLOW.md`) and the templates.
- Rotate roles: nobody takes the role they expect to hold on the day.
- Every output must be a file in the shared folder.

---

## The brief

> **"The 20% campus."** The faculty building where your department is housed pays too much for electricity. The dean wants a plan to cut the building's electricity consumption by 20% within 12 months, with a budget of 3,000,000 DA. Present your plan in 3 minutes with at most 5 slides.

### Data provided (fictional, use as given)
| Item | Value |
|---|---|
| Annual electricity use | 420,000 kWh |
| Electricity price | 5 DA/kWh [fictional] |
| Lighting | 35% of consumption, mostly fluorescent tubes, ~1,200 tubes of 36 W |
| Air conditioning (split units) | 40% of consumption, ~90 units, many left on overnight and in empty rooms |
| Computers and lab equipment | 20% |
| Other | 5% |
| Occupancy | 08:00–17:00, Sunday–Thursday; building closed in August |
| Roof | 1,500 m² flat, unshaded |

---

## Timeline

| Time | Step | Expected output |
|---|---|---|
| 0:00–0:10 | Frame | Problem brief: goal with number, KPIs, baseline |
| 0:10–0:15 | Split | Task board with 5 tasks, one per person |
| 0:15–0:35 | Research + estimate | Each person sizes one lever (LED swap, AC scheduling, occupancy sensors, PV on roof, behaviour campaign) |
| 0:35–0:50 | Decide | Options matrix, pick a combination that hits 20% within budget |
| 0:50–1:10 | Proof + slides | Savings table, cost, payback, 5 slides |
| 1:10–1:15 | Pitch | 3-minute pitch |
| 1:15–1:30 | Retro | What was slow? Where did people wait? What template was missing? |

## Suggested task split (by role, rotate who takes it)
1. **Lead:** task board, timekeeping, merges the savings table.
2. **Researcher:** typical savings of LED retrofits and AC scheduling, PV yield in Algeria.
3. **Analyst:** baseline breakdown chart and savings calculation (`calc/dge_calcs.py`).
4. **Engineer:** design a simple occupancy + temperature sensor system that switches AC/lighting off (block diagram, rough component cost).
5. **Designer:** 5 slides with the template.

## Retro questions (write the answers in `practice/retro-log.md`)
- How long did framing take compared to the plan?
- Did anyone wait for someone else? Why?
- Which number took longest to find?
- What did the AI do well and badly?
- One change to a template or file before the next practice.

<details>
<summary>Check your numbers (open after the pitch)</summary>

- Baseline cost: 420,000 × 5 = 2.1 M DA/year. Target: 84,000 kWh saved.
- Lighting: 147,000 kWh. Swapping 36 W tubes for ~18 W LED tubes saves roughly half → ~73,000 kWh. Cost ~1,200 × ~1,000 DA [ASSUMPTION] ≈ 1.2 M DA.
- AC: 168,000 kWh. Scheduling + occupancy control saving 15–25% → 25,000–42,000 kWh.
- LED + AC control alone ≈ 100,000–115,000 kWh ≈ 24–27%. Target met. PV is a bonus, not needed for the 20%.
- Lesson: the biggest lever was found by the baseline breakdown, not by the coolest technology.
</details>
