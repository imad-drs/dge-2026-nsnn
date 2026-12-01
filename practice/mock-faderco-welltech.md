# Mock challenge: "The invisible losses" (FADERCO / WellTech Center)

**Purpose:** a DGE 2026 dress rehearsal built around what the coach's email says the FADERCO jury will judge:
1. **Did you understand the client's problem and what it costs them?** (discovery)
2. **Does your solution earn more than it costs?** (ROI)

The case is **fictional but realistic**. FADERCO facts come from public press; plant numbers are built from industry benchmarks (see [Sources](#sources)). It is not the real 2026 problem.

**Format: hybrid.** You get a short brief and a basic data table (below). The numbers that decide the ROI are in a **client file** held by the person playing the WellTech contact (Claude, or a friend). You only get a number if you ask for it. Ask as many questions as you want during the interview, and you can come back for one 5-minute follow-up later.

---

## Roles for the evening
| Who | Plays |
|---|---|
| Team (5) | Your normal DGE roles (Lead, Researcher, Analyst, Engineer, Designer/Pitcher, Red-teamer) |
| Claude (or a friend with the client file) | **The WellTech contact** during the interview, then **the jury** |

Do not open the client file. It lives outside this repo until after the mock.

---

## The brief (what WellTech "sends" you)

> **WellTech Center, open innovation challenge, DGE 2026**
>
> FADERCO's Sétif tissue plant runs 24/7. Our energy bills keep rising, our machines stop more often than we would like, and part of what we produce ends up as waste. Today we discover these losses at the end of the month, in the accounting figures, when it is too late to act.
>
> We want a solution that lets each site **see its losses in real time and act on them**, starting with one pilot line in Sétif, then rolled out across the group.
>
> Your proposal must show what it brings to FADERCO in dinars, what it costs, and how we would deploy it.

That is all the client gives. Everything vague in it is on purpose.

## Basic data (given to everyone)
| Item | Value | Tag |
|---|---|---|
| Company | FADERCO, Algerian hygiene paper group (tissue, nappies, wadding), HQ Sétif | [SOURCE: press, see below] |
| Exports | ~100 M USD over 2022–2024, ~30 countries | [SOURCE: TSA, Jan 2026] |
| New capacity | Valmet tissue line, +65,000 t/yr, Mostaganem (Warrak subsidiary) | [SOURCE: TSA, Jan 2026] |
| Pilot plant | Sétif tissue mill: 1 tissue machine (Yankee dryer + gas-fired hood) feeding 6 converting lines (toilet rolls, kitchen towels, napkins) | [FICTIONAL, plausible] |
| Tissue machine design capacity | 30,000 t/yr | [FICTIONAL, based on Sétif 4 wadding unit size] |
| Operation | 24/7, 350 days/yr, 4 shifts | [FICTIONAL] |
| Existing systems | Machine control system (DCS) on the tissue machine; converting lines mostly manual records | [FICTIONAL] |
| Energy | Electricity from Sonelgaz (one main meter), natural gas for the hood and steam boiler | [FICTIONAL] |
| Prices to use | Electricity 5.5 DA/kWh, gas 3 DA/Nm³ (subsidised, test ×3) | [ASSUMPTION] |

Benchmarks you may use: tissue converting OEE ~60% is an achievable average, 85%+ is world class [SOURCE: Valmet]. Unplanned downtime typically costs 2 to 6% of revenue, and 80% of plants cannot estimate it accurately [SOURCE: Valmet citing APQC].

---

## Timeline (3 h 30, tonight)
| Time | Step | Output |
|---|---|---|
| 20:30–20:40 | Read brief, prepare questions | List of questions, grouped (situation, problems, impact, causes, desired state, constraints, decision) |
| 20:40–21:05 | **Client interview** (Claude plays WellTech) | Notes; every number you got, tagged [CLIENT] |
| 21:05–21:20 | Frame | Problem brief: the loss in DA/yr, the KPI, the baseline, who decides |
| 21:20–21:25 | Split | Task board |
| 21:25–22:15 | Estimate + generate & decide | Loss breakdown (Pareto in DA), 3 options, options matrix, **freeze** |
| 22:15–22:20 | Optional 5-min follow-up with the client | Missing numbers |
| 22:20–23:20 | Build proof | Architecture (sensors, data, dashboard), pilot plan, CAPEX/OPEX, ROI, payback, sensitivity, risks |
| 23:20–23:45 | Pitch prep | Slides, script, Q&A list |
| 23:45–23:55 | **Pitch** (10 min max) | |
| 23:55–00:05 | **Jury Q&A** (Claude) | |
| 00:05 | Score + feedback, then 10-min retro in `retro-log.md` | |

## Discovery checklist (from the coach's method)
Cover each box in the interview. A box you skip is a number you won't have.
- **Situation:** what runs, how, who operates it, what is measured today
- **Problems:** what goes wrong, how often, since when
- **Technical impact:** hours lost, tonnes lost, kWh and m³ wasted
- **Business impact:** what one hour of stop or one tonne of waste costs in DA, who feels it
- **Root causes:** what they think causes it, what they have tried
- **Desired state:** target KPI, deadline, what "success" looks like for each stakeholder
- **Constraints and decision:** budget, payback expected, who signs, what scares them

## Deliverables
1. One-page problem brief with the loss in DA/yr and its breakdown
2. Solution architecture diagram
3. ROI table: CAPEX, OPEX, annual gain, payback, NPV, sensitivity (gain −50%, energy price ×3)
4. Pilot plan (first 3 months) and roll-out to the group
5. Pitch: 10 slides max, 10 minutes

---

## How the jury scores (/100)
Weighted toward the two things the coach says FADERCO will judge.

| # | Criterion | Points | 5/5 looks like |
|---|---|---|---|
| 1 | **Client understanding** | 25 | Loss stated in DA/yr with a breakdown that comes from the interview, root causes named, each stakeholder's concern known |
| 2 | **ROI** | 25 | Credible CAPEX and OPEX, gain tied to the client's own numbers, payback, sensitivity, honest about what is uncertain |
| 3 | Engineering | 20 | Right measurements in the right places, sized, uses what already exists, pilot is installable without stopping production |
| 4 | Innovation | 15 | Something a generic "IoT dashboard" team would not propose |
| 5 | Pitch and Q&A | 15 | One story, numbers on slides, short honest answers |

## Sources
Real companies and comparable challenges used to build this case:
- FADERCO Valmet tissue line, +65,000 t/yr, exports: [TSA Algérie, Jan 2026](https://www.tsa-algerie.com/lalgerien-faderco-double-sa-production-avec-une-ligne-valmet-et-vise-lexport/)
- FADERCO Sétif 4 wadding unit, 30,000 t/yr, >40 M EUR, 50% export: [Algérie360](https://www.algerie360.com/faderco-annonce-la-signature-dun-contrat-avec-le-geant-valmet-pour-equiper-la-nouvelle-unite-de-production-setif-4/)
- FADERCO / WellTech 2026 open-innovation brief (real-time multi-site energy, water, gas and QHSE monitoring): soolvit.com
- UPM #FlexibleEnergy hackathon at a paper mill (energy management + production data); the winning team started from an operator interview and a value proposition per stakeholder: [Estonian Chamber of Commerce](https://www.koda.ee/en/news/nortal-wins-upm-hackathon-unlock-potential-energy-production-improving-communication)
- Tissue OEE benchmarks: [Valmet, OEE in tissue converting](https://www.valmet.com/insights/blogs/tissue-converting/oee-improve-tissue-converting-production-profitability/)
- Cost of unplanned downtime: [Valmet, planned vs unplanned downtime](https://www.valmet.com/insights/blogs/tissue-converting/planned-downtime-unplanned-downtime-tissue-converting/)
- Sheet breaks cost "millions per line per year": [ABB sheet break performance](https://new.abb.com/pulp-paper/abb-in-pulp-and-paper/service/advanced-services/performance-services-for-paper-mills/sheet-break-performance)
- Paper machine energy fingerprint (1.8–2.4 t steam/t paper, ~10% savings with limited investment): [ABB Review 1/13](https://library.e.abb.com/public/be8f709f40eca7c0c1257b37003f6e4b/58-63%201m312_EN_72dpi.pdf)
- Tissue maker digital operations: [GE Digital, Cascades Tissue](https://www.ge.com/digital/asset/cascades-tissue-group-achieves-reliable-and-predictable-manufacturing-performance)
