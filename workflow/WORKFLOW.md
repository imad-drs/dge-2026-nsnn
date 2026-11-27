# The common workflow: 7 steps, any engineering problem

**Frame → Split → Research → Estimate → Generate & decide → Build proof → Pitch**

Timeboxes below assume an 8-hour challenge. Scale them to the real duration (for 4 hours, halve them). The Lead calls each transition.

| # | Step | Share of time | 8 h | Output (template) | Main agents / skills |
|---|---|---|---|---|---|
| 1 | Frame | 10% | 0:00–0:50 | Problem brief (`templates/problem-brief.md`) | `problem-framer`, skill `problem-framing` |
| 2 | Split | 3% | 0:50–1:05 | Task board (`templates/task-board.md`) | `dge-coordinator`, skill `task-splitter` |
| 3 | Research | 15% | 1:05–2:15 | Research log (`templates/research-log.md`) | `research-scout`, `chemistry-process`, skill `research-sprint` |
| 4 | Estimate | 10% | 2:15–3:00 | Baseline numbers + Fermi estimates | `energy-carbon`, `data-analyst`, skills `fermi-estimate`, `co2-quick-estimate` |
| 5 | Generate & decide | 12% | 3:00–4:00 | Options matrix (`templates/options-matrix.md`) | all engineers, skill `options-matrix`, `devils-advocate-judge` |
| 6 | Build proof | 30% | 4:00–6:30 | Calcs, simulation, prototype, business case | `electronics-embedded`, `sensors-instrumentation`, `data-analyst`, `business-economist`, skill `feasibility-calcs` |
| 7 | Pitch | 20% | 6:30–8:00 | Slides + script + Q&A (`templates/pitch-outline.md`) | `pitch-coach`, `visuals-diagrams`, skills `pitch-builder`, `pptx` |

**Freeze point:** at 60% of the time (end of step 5 at the latest) the solution is chosen. After that, only proof and pitch.
**Sync:** 5-minute stand-up every 45 minutes. Each person: done / doing / blocked.
**Red-team:** at the end of steps 1, 5 and 6, run the `devils-advocate-judge` on your current state.

---

## Step 1: Frame (what is the real problem?)
Answer in writing:
- **Goal** in one sentence, with a number. ("Cut the plant's CO2 by 30% by 2030 at a cost below X DA/t.")
- **KPI(s)**: what the jury will measure you on. Usually 1 technical, 1 economic, 1 environmental/social.
- **Baseline**: what is the situation today, in numbers?
- **Constraints**: budget, time, regulations, site, available resources, what cannot change.
- **Stakeholders**: who pays, who uses, who decides, who is affected.
- **Scope**: in / out. Write what you will NOT solve.
- **Winning looks like**: one sentence describing the ideal final slide.

Trap: solving the topic instead of the problem. "Desalination" is a topic. "Supply 50,000 m³/day of drinking water to a coastal city at lowest cost and CO2" is a problem.

## Step 2: Split (who does what, by when?)
- Turn every unknown into a task with: **owner, deliverable, deadline, consumer** (who uses the output).
- Max 3 open tasks per person. Prefer tasks that run in parallel.
- Every task produces a file in the shared folder. If it is not in the folder, it does not exist.

## Step 3: Research (timeboxed, 20 min per question)
- Start from questions, not from topics. Each question gets a 20-minute timebox.
- Order of sources: **organiser documents → cheat sheets → AI agent for orientation → primary sources (IEA, IRENA, ministries, papers, datasheets) to confirm numbers.**
- Log every number with its source in the research log. A number without a source is an assumption; mark it.
- Look for: how is this solved today, best-in-class numbers, the Algerian situation, failed attempts and why.

## Step 4: Estimate (do the numbers make sense?)
- Fermi estimate every key quantity before detailed modelling.
- Build the **baseline**: energy, water, CO2, cost today.
- Identify the **biggest lever**: which part of the system dominates the KPI? (Pareto: usually 1–2 items are 80% of the impact.)
- Use `calc/dge_calcs.py` for standard formulas.

## Step 5: Generate and decide
- 10 minutes of silent idea writing (everyone, 3+ ideas each), then group them.
- Mix ideas from 3 levels: **quick wins** (operations, efficiency), **technology swaps** (new equipment, renewables), **systemic / business model** (new service, partnership, data platform).
- Score the top 4–6 in the options matrix: impact on KPI, cost, feasibility in Algeria, innovation, time to deploy, risk.
- Choose a **main solution + 1–2 supporting quick wins**. Juries like a roadmap: short / medium / long term.
- Our differentiator: **measure, control, optimize.** Ask: can sensors + electronics + data make this solution smarter, cheaper, safer?

## Step 6: Build proof
Pick the proof that fits:
- **Calculation**: energy/mass balance, sizing, CO2 saved, cost, payback, NPV.
- **Simulation**: Python/MATLAB model, Simulink, LTspice, a quick dashboard.
- **Prototype or mockup**: sensor system architecture, circuit, app or dashboard mockup.
- **Business case**: CAPEX, OPEX, savings, payback, who pays, revenue model, risks.
- Always include a **sensitivity analysis**: "if the electricity price doubles, payback goes from 4 to 2.5 years".

## Step 7: Pitch
Story in 7 beats (one slide each, plus title):
1. The problem in one shocking number
2. Why it matters (cost, CO2, people, Algeria)
3. Root cause / where the losses are (the baseline chart)
4. Our solution (one diagram)
5. How it works (engineering proof)
6. The numbers (impact + business case)
7. Roadmap and ask (what happens next, who does what)
Then 5–8 backup slides for Q&A. Rehearse at least twice. Assign Q&A topics to the person who built that part.

---

See `example-desalination.md` for the full workflow on a real topic.
