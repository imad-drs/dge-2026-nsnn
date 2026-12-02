# FADERCO problem guide (DGE 2026)

**Use:** when the brief lands, find its stage here, read the "why" and the money, ask WellTech the listed questions, then pick a roadmap. Problems only + 3-step directions, no detailed designs.

**Tags:** `[SOURCE]` public fact · `[ASSUMPTION]` our input, change it · `[ESTIMATE]` our calc · `[MOCK]` from our 1 Dec drill, not real data.

---

## 1. The three things to remember

1. **Fibre is the money, energy is not.** At Algerian subsidised prices, a 1% fibre saving (~77 M DA/yr) beats a 10% gas saving (~3 M DA/yr). Lead with fibre, broke, downtime and quality; use energy/CO2 as the export/image argument, not the ROI.
2. **FADERCO told us its priorities in 2025:** 4 of 7 research topics are *product quality* (softness, absorption, strength, antimicrobial) and 3 are *effluent* (COD, biological basins, sludge). A solution that touches one of these speaks their language.
3. **Our edge is measurement.** Chemistry teams will invent coatings and enzymes. We win by saying "you can't improve what you don't measure online" and putting a number and a sensor on it.

## 2. FADERCO in 10 lines

| Fact | Value | Tag |
|---|---|---|
| Group | Founded 1986, ~3,000 staff, 11 brands, revenue ~$180M (2020) ≈ 24 bn DA | [SOURCE: TSA, 13 Nov 2026] |
| Tissue (Sétif 4, Valmet) | 30,000 t/yr + 30,000 t/yr extension, made from recycled paper per press | [SOURCE: Algerie360 2018; TSA Jan 2026] |
| New line (Warrak, Mostaganem) | Valmet Advantage DCT 200TS, +65–70 kt/yr, start-up 2028, first 3 years export only | [SOURCE: TSA Jan & Nov 2026] |
| Converting | Gambini lines on site | [SOURCE: Tissue World Magazine] |
| Exports | ~$100M over 2022–24; 2,500+ containers to 20+ countries in 2026; UK, Benelux, Tunisia; target 25% of revenue by 2028 | [SOURCE: TSA] |
| Wastewater | Own treatment plants with biological basins at FADERCO and WARAK | [SOURCE: 2025 school email] |
| Innovation | WellTech Center; Soolvit briefs: carbon (2024), smart dispensers (2025), real-time multi-site energy/water/QHSE + traceability (2026) | [SOURCE: soolvit.com] |
| Model used below | 60,000 t/yr tissue | [ASSUMPTION] |

## 3. Where the money is (cost stack, 60 kt/yr)

| Item | DA/yr | Lever worth | Tag |
|---|---|---|---|
| Fibre (1.05 t/t, $900/t, 135 DA/$) | ~7.7 bn | 1% = **77 M** | [ESTIMATE] |
| Export freight (2,500 × 40' at ~$2,500) | ~840 M | 10% better fill = **84 M** | [ESTIMATE] |
| Electricity (1,000 kWh/t, 5.5 DA/kWh) | ~330 M | 5% = 16 M | [ESTIMATE; SOURCE Toscotec for kWh/t] |
| Broke / lost capacity (6%, $400/t margin) | ~195 M | halve it = **97 M** | [ESTIMATE] |
| Unplanned downtime (mock plant) | ~148 M | 30% = 44 M | [MOCK] |
| Gas (1,900 kWh/t, 3 DA/Nm³) | ~33 M (×3 if subsidy cut: ~98 M) | 10% = 3–10 M | [ESTIMATE] |
| Water (10 m³/t, 50 DA/m³) | ~30 M | small in DA, big in risk | [ASSUMPTION] |
| Sludge disposal (9,600 t wet) | ~29 M | turn cost into revenue | [ESTIMATE] |

> Check first with WellTech: tonnage, fibre mix (virgin vs recycled), pulp price, broke %, freight per container. These five numbers move every ROI.

---

## 4. Problems along the chain

Format per row: **problem** · why it happens · impact · real-world evidence · roadmap (direction → 3 steps).

### A. Fibre sourcing (recycled paper + imported pulp)

| # | Problem | Why | Impact | Evidence | Roadmap |
|---|---|---|---|---|---|
| A1 | **Imported pulp price & FX swings** | Long fibre not available in Algeria; paid in $, DA weak | 1% = 77 M DA/yr; margins squeezed | Sotipapier (TN): output −17%, revenue −9% in Q4 2025, blamed on imported raw-material cost [SOURCE: allAfrica, Feb 2026]. Azur Papier (TN) imports 20% fresh fibre from Metsä, reported a feedstock shortage [SOURCE: Metsä 2024] | Reduce fibre per tonne: (1) measure real fibre/t per grade, (2) cut over-grammage (see C3), (3) test cheaper/local fibre share |
| A2 | **Recovered paper: low and dirty supply** | Weak sorted collection in Algeria; competitors now buy the same waste | Contaminants → specks, holes, breaks, sludge; price rises | Général Emballage collected 45 kt in 2025, targets 400 kt and a $300M recycling plant by 2028 → competes for the same paper [SOURCE: TSA Feb 2026]. Tonic once had 80 kt/yr recovery [SOURCE: Algerie360 2013] | Secure + grade supply: (1) incoming bale quality check (moisture, ash, plastics) with a quick sensor, (2) pay suppliers by quality, (3) own collection with retailers/hotels (B2B AFH clients) |
| A3 | **Dependence on one fibre type** | Furnish recipe fixed, no local alternative | Supply shock = stop | Essity makes tissue with wheat-straw pulp (Mannheim) [SOURCE: Essity, verify]; Algeria pulped alfa grass historically (Baba Ali, Mostaganem) [SOURCE: history, verify] | Local alt-fibre: (1) lab test alfa / date-palm fibre share 5–10%, (2) check softness/strength, (3) business case vs $ import |

### B. Stock preparation (pulping, cleaning, refining)

| # | Problem | Why | Impact | Evidence | Roadmap |
|---|---|---|---|---|---|
| B1 | **Fibre lost to the sewer** | Screens/cleaners reject good fibre; no save-all/DAF tuning | Fibre cost + higher COD/sludge | Iranian OCC mill: 21.6 kg fibre/t lost before DAF, 3.2 kg/t after [SOURCE: BioResources 2024] | (1) mass balance of fibre in vs out, (2) online consistency/turbidity at rejects, (3) tune or add recovery |
| B2 | **Over-refining** | Refining for strength costs kWh and kills softness & absorption | Electricity + quality trade-off | Strength vs softness is the classic tissue trade-off (links to email topics 1, 2, 4) | (1) log refiner kWh/t vs strength/softness, (2) find the sweet spot, (3) closed-loop refining on a quality signal |
| B3 | **Stickies / contaminants** | Glue, plastics in recycled paper | Holes, deposits on Yankee, breaks | Valmet lists deposits and web breaks as first symptoms of poor water/stock quality [SOURCE: Valmet] | (1) count stickies per shift, (2) link to breaks, (3) targeted cleaning/chemistry dosing |

### C. Tissue machine (former, press, Yankee, hood, reel)

| # | Problem | Why | Impact | Evidence | Roadmap |
|---|---|---|---|---|---|
| C1 | **Sheet breaks & unplanned stops** (done in mock) | Stock variability, felt wear, Yankee coating, power dips | ~148 M DA/yr in mock plant | Downtime = 2–6% of revenue, 80% of plants can't estimate it [SOURCE: Valmet/APQC] | Already drilled: (1) break log with causes, (2) Pareto in DA, (3) early-warning on top 2 causes |
| C2 | **Low dryness after press** | Felt condition, press load, vacuum | Each +1% dryness ≈ −55 kg water/t to evaporate | +2% dryness saved ~166 kWh/t, >€350k/yr on 200 t/d mill [SOURCE: Valmet]; steel Yankee + bigger press cut ~64–71 kWh/t [SOURCE: Toscotec] | (1) measure dryness/felt moisture each shift, (2) felt change by condition not calendar, (3) press/vacuum optimisation |
| C3 | **Basis-weight giveaway** | Mills aim high to stay in spec when CD/MD variation is large | 1% over-grammage = 1% fibre = 77 M DA/yr | Standard QCS justification in the sector [ESTIMATE] | **Strong fit for us:** (1) measure variation (2σ) per reel, (2) tighten control, (3) lower target by the saved margin |
| C4 | **Yankee coating & creping blade wear** | Chemistry drift, temperature, deposits | Softness loss, holes, blade changes, Yankee grinding (very expensive) | Valmet lists Yankee coating & wear among water-quality failure modes [SOURCE: Valmet] | (1) log blade changes & coating dosing, (2) monitor Yankee surface/vibration, (3) predictive blade change |
| C5 | **Hood/Yankee heat loss** | Exhaust air too humid/too dry, no heat recovery, uninsulated heads | Gas (cheap now) + CO2 for export customers | Head insulation saves ~5% steam [SOURCE: Toscotec] | (1) measure exhaust humidity, (2) tune hood balance, (3) heat recovery to process water |
| C6 | **Power quality from the grid** | Sonelgaz dips/cuts, summer peaks | Every dip = break + restart (~30–60 min) | Tonic was paralysed by a Sonelgaz cut (2008, unpaid bills, extreme case) [SOURCE: Echorouk]; Azur Papier runs gas cogeneration and sells surplus to STEG [SOURCE: Metsä] | (1) log dips vs breaks, (2) cost each event, (3) UPS on drives or cogeneration case |
| C7 | **Mostaganem start-up curve (2028)** | New line, new crew, export-only output | Months at low efficiency, quality claims abroad | Typical for new Valmet lines [ASSUMPTION] | (1) digital twin/training on Sétif data, (2) start-up KPI dashboard, (3) transfer best practice Sétif → Mostaganem |

### D. Converting (Gambini lines: rewind, emboss, log saw, wrap)

| # | Problem | Why | Impact | Evidence | Roadmap |
|---|---|---|---|---|---|
| D1 | **Low OEE** | Changeovers, jams, parent-roll defects, manual records | Converting is often the real bottleneck | Achievable OEE ~60%, world class 85%+ [SOURCE: Valmet] | (1) auto-capture stops per line, (2) top-3 losses, (3) SMED changeovers |
| D2 | **Roll length/diameter giveaway** | Firmness control loose, extra sheets to meet claims | Fibre given away for free | Sector practice [ESTIMATE] | (1) weigh/measure sample rolls, (2) control loop, (3) cut giveaway to legal tolerance |
| D3 | **Converting waste (trim, cores, tails)** | Parent-roll defects, splicing | Repulpable but costs capacity | WEPA: 74% of production waste recycled, target 100% [SOURCE: WEPA] | (1) weigh waste per line, (2) root causes, (3) close loop to stock prep |
| D4 | **Tissue dust** | Cutting, embossing | Fire/explosion risk, health, cleaning stops | Known sector hazard [ASSUMPTION, find a case] | (1) dust monitoring (PM sensors), (2) extraction tuning, (3) alarms + cleaning plan |

### E. Packaging & logistics

| # | Problem | Why | Impact | Evidence | Roadmap |
|---|---|---|---|---|---|
| E1 | **Shipping air** | Tissue is bulky: trucks/containers fill by volume, not weight | ~840 M DA/yr freight; 10% = 84 M | 2,500+ containers in 2026 [SOURCE: TSA] | (1) measure fill rate per container, (2) compression packing/pallet pattern, (3) negotiate per-tonne |
| E2 | **Plastic film packaging** | PE film for packs, EU rules tightening | Export compliance, image | EU packaging regulation (PPWR) [SOURCE: EU, verify date] | (1) film g/pack audit, (2) thinner film/paper wrap trial, (3) recycled content |
| E3 | **Traceability & stock** | Many SKUs, distributors, no live data | Stock-outs, expired promos, no sell-out view | It's FADERCO's own 2026 Soolvit brief [SOURCE: soolvit] | (1) lot code → distributor, (2) sell-out data, (3) demand forecast |

### F. Utilities: energy, water

| # | Problem | Why | Impact | Evidence | Roadmap |
|---|---|---|---|---|---|
| F1 | **No sub-metering** | One main meter per site | Can't allocate energy/water to machine or product | It's the 2026 Soolvit brief [SOURCE]; mock theme | (1) sub-meters on top 5 users, (2) kWh/t & m³/t per grade, (3) alarms on drift |
| F2 | **Fresh water use / Sétif water stress** | Open loops, poor white-water reuse | Low cost in DA, high licence-to-operate risk (drought, ADE) | Feasible ~3 m³/t with good water quality [SOURCE: Valmet]; Azur Papier recycles 100% of water [SOURCE: Metsä] | (1) water balance, (2) reuse loops, (3) monitor conductivity/COD to avoid deposits (Valmet tipping point) |
| F3 | **Gas subsidy risk & CO2 pressure from customers** | Cheap gas today; UK/EU retailers want footprints | Gas ×3 → ~100 M DA/yr; lost tenders | WEPA SBTi −52.5%/t by 2030 [SOURCE: WEPA]; Sofidel hydrogen trial in Yankee hood [SOURCE: verify] | (1) carbon footprint per tonne, (2) quick wins (C2, C5), (3) PV / cogen / heat pump case |

### G. Effluent, biological basins, sludge (FADERCO's email topics 5–7)

| # | Problem | Why | Impact | Evidence | Roadmap |
|---|---|---|---|---|---|
| G1 | **COD above limit** | Dissolved organics from recycled paper, starch, chemicals | Fines, ADE/environment inspector, shutdown risk | Algerian limit COD ~120 mg/L (Décret 06-141) [SOURCE: verify]; OCC effluent ~7.5 kg COD/t [SOURCE: BioResources] | (1) online COD/UV254 proxy at inlet/outlet, (2) find the peak sources, (3) adsorbent/pre-treatment pilot (email topic 5) |
| G2 | **Biological basins unstable** | Load shocks, temperature, low N/P, O2 not controlled | COD fails, aerator energy wasted | Email topic 6 (enzymes) shows they see low yield | (1) DO, pH, temp, ORP sensors per basin, (2) dose nutrients/O2 on demand, (3) then test enzymes on a stable baseline |
| G3 | **Sludge = cost** | 30–60 kg dry sludge/t, mostly fibre + fillers | ~29 M DA/yr disposal | WEPA aims 100% waste recycled [SOURCE]; Metsä zero-waste-to-landfill [SOURCE: Metsä] | (1) sludge composition (fibre, ash, moisture), (2) dewatering, (3) valorise: cement kiln fuel, bricks, compost, absorbent (email topic 7) |
| G4 | **Spent activated carbon** | Used in water treatment | Waste stream | FADERCO's 2024 Soolvit brief asked to valorise it [SOURCE] | Link with G1: regenerate or reuse |

### H. Product quality (FADERCO's email topics 1–4)

| # | Problem | Why | Impact | Evidence | Roadmap |
|---|---|---|---|---|---|
| H1 | **Softness not good enough / not consistent** | Fibre mix, creping, refining; measured off-line or by hand panel | Lose shelf to Lotus/Essity-type brands in export | Email topic 1 | **Our angle:** (1) measure softness per reel (lab TSA device / proxy), (2) link to process data, (3) only then add coating |
| H2 | **Absorption / wet strength low** | Over-refining, wet-strength resin dosing, fibre | Kitchen towel claims, complaints | Email topics 2, 4 | (1) absorption test per reel, (2) correlate with dosing, (3) dose control |
| H3 | **Strength vs fibre** | Strength usually bought with more fibre/grammage | Fibre cost | Email topic 4 | Same as C3 + B2: find strength without extra grams |
| H4 | **Hygiene/antimicrobial demand** | Post-COVID demand, AFH (hotels, hospitals) | New premium line | Email topic 3; 2025 Smart Care brief [SOURCE] | (1) market size AFH Algeria, (2) partner coating supplier, (3) pilot one SKU |

### I. QHSE

| # | Problem | Why | Impact | Evidence | Roadmap |
|---|---|---|---|---|---|
| I1 | **Yankee = big pressure vessel** | Steam-heated cast iron/steel cylinder | Catastrophic failure risk, mandatory inspections | Sector standard [ASSUMPTION] | (1) pressure/temp/vibration watch, (2) inspection log, (3) predictive |
| I2 | **Hand injuries at log saws, forklifts** | Manual jams clearing | Lost-time accidents | Sector-common [ASSUMPTION] | (1) incident log, (2) near-miss reporting app, (3) guarding |
| I3 | **Paper records for QHSE** | Manual checklists | No real-time view across sites | 2026 Soolvit brief (real-time QHSE) [SOURCE] | (1) digital checklists, (2) dashboard multi-site, (3) KPIs to management |

### J. Market & business

| # | Problem | Why | Impact | Evidence | Roadmap |
|---|---|---|---|---|---|
| J1 | **Price-sensitive local market, cheap converters** | Small converters buy jumbo rolls and sell cheap | Margin pressure | Tonic (public) collapsed: 10 bn DA deficit, unpaid wages 2020 [SOURCE: Algerie Eco] | Premium + AFH segments, smart dispensers (2025 brief) |
| J2 | **Export certifications** | UK/EU private label needs FSC/PEFC, BRC, footprint | Lose tenders | Target 25% export revenue by 2028 [SOURCE: TSA] | (1) gap list, (2) data for audits, (3) certify Mostaganem from day 1 |
| J3 | **Labour disputes / skills** | Strikes, operator skills on new tech | Stops | Sotipapier strike Sep–Oct 2025 cut output [SOURCE] | Training + digital work instructions |

### K. Diapers / other hygiene (short)
Fluff pulp and SAP are imported ($), machine waste at high speed, glue and nonwoven costs. Same levers: waste per shift, OEE, giveaway of SAP grams. [ASSUMPTION: FADERCO makes nappies per press, details unknown]

---

## 5. Ranked shortlist for us (money × FADERCO signal × team fit)

| Rank | Problem | DA/yr at stake | FADERCO signal | Team fit (sensors) |
|---|---|---|---|---|
| 1 | C3 Basis-weight + D2 roll giveaway | ~77 M per 1% | Topic 4 (strength without fibre) | High |
| 2 | Broke + downtime (C1, D1) | ~100–150 M | Mock theme / Soolvit 2026 | High (done) |
| 3 | H1 Softness measured online | Shelf share (hard to price) | Topic 1 | Medium–high |
| 4 | G1–G2 COD + basins monitoring | Avoided fines/shutdown | Topics 5, 6 | High |
| 5 | E1 Container fill | ~84 M per 10% | Exports goal | Medium |
| 6 | G3 Sludge valorisation | ~29 M cost → revenue | Topic 7 | Low (chemistry) |
| 7 | F1 Sub-metering energy/water | ~16 M + data for everything else | Soolvit 2026 | High |

**Weak spot to avoid:** pitching energy savings alone. At 5.5 DA/kWh and 3 DA/Nm³ the payback looks bad; the jury knows their bills.

## 6. Questions to ask WellTech (any topic)
1. Tonnes/yr per machine and grade mix (toilet, towel, napkin, jumbo export)?
2. Fibre: % virgin vs recycled, price per tonne, where from?
3. Broke % and converting waste %, and who measures them?
4. Top 3 causes of stops last month, and cost of 1 hour stop?
5. COD at basin outlet vs limit; any fines or warnings?
6. What is measured online today vs by lab vs by hand?
7. Who decides and what payback do they accept (months)?

## Sources
- TSA, Faderco Valmet line, Jan 2026: https://www.tsa-algerie.com/lalgerien-faderco-double-sa-production-avec-une-ligne-valmet-et-vise-lexport/
- TSA, Faderco exports, Nov 2026: https://www.tsa-algerie.com/faderco-le-geant-algerien-de-lhygiene-veut-tripler-ses-exportations-trois-marches-vises/
- Algerie360, Sétif 4 Valmet, 2018: https://www.algerie360.com/faderco-annonce-la-signature-dun-contrat-avec-le-geant-valmet-pour-equiper-la-nouvelle-unite-de-production-setif-4/
- Tissue World, Faderco & Gambini: https://www.tissueworldmagazine.com/?p=29123
- Valmet, water: https://www.valmet.com/insights/articles/tissue/low_water_consumption_case/
- Valmet, energy: https://valmet.com/media/articles/tissue/rethinking-energy-sustainability-in-tissue-production
- Toscotec/Papermart, thermal energy: https://papermart.in/reduction-of-thermal-energy-consumption-in-a-conventional-tissue-paper-manufacturing-process/
- WEPA performance: https://www.wepa.eu/en/sustainability/ecological-performance-of-our-production
- Metsä, Azur Papier: https://www.metsagroup.com/metsafibre/news-and-publications/news-and-releases/stories/2024/azur-papier-keeps-growing-in-north-africa/
- Sotipapier Q4 2025: https://fr.allafrica.com/stories/202602050547.html
- Général Emballage collection: https://www.tsa-algerie.com/general-emballage-veut-passer-de-45-000-a-400-000-tonnes-de-cartons-collectes/
- Tonic: https://algerie-eco.com/2020/02/26/deficit-de-10-mds-da-pour-tonic-les-travailleurs-en-greve-ouverte/ and https://www.echoroukonline.com/tonic-paralyse-sonelgaz-suspend-lalimentation-en-electricite/amp
- Rouhani et al. 2024, OCC mill water/fibre loss: https://bioresources.cnr.ncsu.edu/wp-content/uploads/2024/07/BioRes_19_3_6470_Rouhani_RMS_Water_Costs_Fiber_Loss_Wastewater_OCC_Recycling_23263.pdf
- "verify" tags: Essity straw pulp, alfa history, Sofidel hydrogen, Décret 06-141 COD limit, PPWR dates. Not checked today.
