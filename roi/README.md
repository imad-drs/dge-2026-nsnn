# C. Line architecture + cost / ROI

**Latest result (Expected scenario, literature KPIs, before our model's results):**
**CAPEX ≈ 1.9 M DA per line, net savings ≈ 9.6 M DA/yr, payback ≈ 2.4 months, NPV (5 yr, 10%) ≈ 35 M DA. It pays back even if only ~15 customer complaints a year are avoided.** [ESTIMATE: `roi_model.xlsx`]

The catch: **the false-reject rate decides the ROI.** Each +0.1 pt of false rejects costs ≈ 0.8 M DA/yr per line. Expected break-even is 1.7% false rejects. In the pessimistic world (manual inspection already finds 80%, few drifts, cheap complaints) the project loses money unless false rejects stay under ~0.12%. So we tune the threshold for false rejects ≤ 0.5% and keep an operator re-check on the reject bin.

| Per line, per year | Pessimistic | Expected | Optimistic |
|---|---|---|---|
| AI recall / false-reject rate | 90% / 1% | 94.3% / 0.5% | 97.15% / 0.09% |
| Escaped defective logs: today → with AI | 6,750 → 3,375 | 27,000 → 5,130 | 115,500 → 6,584 |
| A. Complaints and claims saved | 0.8 M DA | 6.4 M DA | 19.0 M DA |
| B. Waste cut (drifts caught in 1 min, not 15) | 0.8 M DA | 7.5 M DA | 64.7 M DA |
| C. False-reject cost | −10.8 M DA | −4.0 M DA | −0.6 M DA |
| CAPEX | 2.5 M DA | 1.9 M DA | 1.6 M DA |
| **Net savings** | **−9.5 M DA/yr** | **9.6 M DA/yr** | **85 M DA/yr** |
| **Payback** | never | **2.4 months** | 0.2 months |

Sanity check: industry web-inspection paybacks are "< 6 months" [S23], and our expected case falls inside that range.

## Files
- `roi_model.xlsx`: the model, with live formulas. Sheets: **Dashboard** (answer), **Inputs** (every number, three scenarios, tag + source), **Model_KPIs** (paste the test-set confusion matrix here), **Savings** (confusion matrix on a year of production + levers A–D), **BOM**, **Finance** (payback, NPV, IRR, break-even, N-line scale-up), **Sources**.
- `build_roi_model.py`: rebuilds the workbook from code: `python roi/build_roi_model.py`, then recalculate with `python .claude/skills/xlsx/scripts/recalc.py roi/roi_model.xlsx` (or just open it in Excel).

## How to plug in the model results (~18:00)
1. Open **Model_KPIs** and type the vision team's test-set counts: TP, FN, FP, TN, plus the latency per image (ms) measured on the GTX 1650 laptop.
2. Set **"Use model results" = 1**. The Expected column now uses our recall and false-reject rate. Dashboard updates.
3. The values in there now are an **example**, not our results.

## The logic in one line
`logs/yr × defect rate × (AI recall − manual recall)` = escapes avoided → complaints avoided (Essity rate 2.6 per kt [S3]) × cost per complaint, **plus** drift waste avoided (events × minutes saved × logs/min × loss per log), **minus** false rejects (good logs × FPR × (1 − re-check) × loss per log), minus OPEX.

Unit = one **log** at the rewinder/log-saw infeed. A defective sheet means the whole log is rejected, which lines already do at every mother-roll change [S5]. Time budget at 30 logs/min = **2,000 ms per log**, so a 10 ms model uses about 1% of it.

## Confusion matrix (what each cell means for FADERCO)
| | AI says defect (reject) | AI says good (pass) |
|---|---|---|
| **Really defective** | **TP**: caught, no complaint | **FN**: escapes to the customer. This is the *recall* KPI |
| **Really good** | **FP**: good product thrown away. This is the *false-reject* KPI | **TN**: passes, normal |

Recall = TP/(TP+FN). False-reject rate = FP/(FP+TN). Accuracy = (TP+TN)/all, which is misleading alone: with 1% defects, "always pass" scores 99%.

## Benchmarks (sourced)
| What | Value | Source |
|---|---|---|
| Tissue complaint rate, world leader | 2.6 complaints per 1,000 t | Essity 2018 [S3] |
| Converting waste, stable SKUs | < 3–5%; waste & scrap 2–8% of material cost | Umbrex primer [S4] |
| Outgoing case defects | < 200–500 ppm | Umbrex primer [S4] |
| Logs rejected at each mother-roll change | 3–4 logs, about every 45 min | TAPPI Tissue360 [S5] |
| Converting OEE | typically 45–50%, world class 80%+ | Pulmac [S6] |
| Human inspection finds | ~80% of defects (Juran) | [S7] |
| 100% visual inspection | 80–85% effective | Pharm. Technology [S8] |
| Visual inspection error rates | 20–30% common | Sandia [S9] |
| Cost of poor quality, manufacturing | ~15% of sales (5–35%) | IISE [S10] |
| AI on paper web | FPR 0.09%, miss 2.85% | VISAPP 2024 [S1] |
| YOLOv8n on paper products | recall 94.3%, 100 FPS | Forests 2025 [S2] |
| AI inspection on tissue rolls/packs | "+27% yield" (vendor claim) | Elementary [S22] |

**FADERCO's own defect or complaint rates are not public.** We searched and found none, so every FADERCO-specific rate is tagged ASSUMPTION. Public FADERCO facts used: two Gambini converting lines at Sétif [S13], a +65 kt/yr Valmet line at Mostaganem and 65+ production lines group-wide [S15], and an export target of 25% of revenue by 2028 [S14].

## Bill of materials (1 inspection station = 1 line)
| Item | Qty | Unit price | DA (landed ×1.35) | Tag |
|---|---|---|---|---|
| Hikrobot MV-CS050-10GC 5 MP GigE camera | 2 | $990 | 360,855 | SOURCE [S19] |
| 12 mm C-mount lens | 2 | $250 | 91,125 | ASSUMPTION |
| 300 mm LED bar + strobe controller | 2 | $450 | 164,025 | ASSUMPTION |
| Industrial PC + GPU (alt: Jetson Orin Nano Super $249 [S21]) | 1 | $2,500 | 455,625 | ASSUMPTION |
| STM32 Nucleo-F446RE + 24 V I/O | 1 | $50 | 9,113 | ASSUMPTION |
| Trigger sensor | 1 | $150 | 27,338 | ASSUMPTION |
| Festo VUVG 5/2 solenoid valve | 1 | $91.90 | 16,749 | SOURCE [S20] |
| Reject flap / air nozzle + FRL (reuse the line's reject gate if it has one) | 1 | $350 | 63,788 | ASSUMPTION |
| IP65 enclosure, mounts, cables, PoE switch, UPS | 1 | $900 | 164,025 | ASSUMPTION |
| Integration (2 eng × 15 d), on-site labelling (10 d), training (2 d) | 42 d | 7,091 DA/d | 297,818 | ESTIMATE [S18] |
| Contingency 15% | | | 247,569 | ASSUMPTION |
| **Total** | | | **≈ 1.90 M DA** | |

FX: 135 DA/$ [ASSUMPTION, team rate]; 151.0 DA/€ official [S16]. Discount rate 10% = Bank of Algeria policy rate 2.75% [S17] + risk premium [ASSUMPTION].

## Ask the coach (these move the result most)
1. Line speed in logs or packs per minute, and the number of converting lines.
2. How often a repeating defect (drift) happens, and how long it runs before someone sees it.
3. Cost of one export claim, and roughly how many complaints a year.
4. Is there a log-reject gate already on the line? If so, the reject actuator is nearly free.

## Sources
| ID | Source |
|---|---|
| S1 | [Dini et al., VISAPP 2024](https://scitepress.org/publishedPapers/2024/124062/pdf/index.html) |
| S2 | [Zhang et al., Forests 2025](https://www.mdpi.com/1999-4907/16/12/1818) |
| S3 | [Essity Annual & Sustainability Report 2018, H2](https://reports.essity.com/2018/annual-and-sustainability-report/financial-statements-and-notes/non-financial-notes/h2-customers-and-consumers.html) |
| S4 | [Umbrex tissue converting primer](https://umbrex.com/resources/industry-primers/forest-products-pulp-paper-packaging-industry-primers/tissue-converting-hygiene-products-industry-primer/) |
| S5 | [TAPPI Tissue360, converting waste](https://tissue360.tappi.org/2021/10/19/why-converting-line-tissue-waste-is-desperate-for-a-kaizen-event/) |
| S6 | [Pulmac, converting OEE](https://pulmac.com/improving-tissue-converting-oee-percentage/) |
| S7 | [Kulkarni 2015, quality inspection task (Juran)](https://media.neliti.com/media/publications/416211-a-study-of-the-quality-inspection-task-9ec59704.pdf) |
| S8 | [Torbeck, Pharmaceutical Technology 2010](https://www.pharmtech.com/view/statistical-solutions-visual-inspection-goes-viral) |
| S9 | [Sandia, Visual Inspection Reliability Study 2014](https://www.osti.gov/servlets/purl/1142011) |
| S10 | [IISE, Measuring the cost of quality](https://iise.org/details.aspx?id=22118) |
| S11 | [Fastmarkets, EU tissue jumbo roll prices, Oct 2026](https://www.fastmarkets.com/insights/european-tissue-jumbo-roll-prices-flat-in-october-pressure-on-prices-continues/) |
| S12 | [Valmet Perini X6 Pro](https://valmet.com/tissue/tissue-converting/converting-lines-for-tissue-rolls/start-up-lines-xseries/perini-x6-pro) |
| S13 | [Tissue World, Faderco + Gambini](https://www.tissueworldmagazine.com/world-news/faderco-increases-converting-capacity-with-investment/) |
| S14 | [TSA, Faderco exports](https://www.tsa-algerie.com/faderco-le-geant-algerien-de-lhygiene-veut-tripler-ses-exportations-trois-marches-vises/) |
| S15 | [Algérie Eco, Faderco 3rd Valmet line](https://algerie-eco.com/2026/01/15/faderco-investit-dans-une-troisieme-ligne-de-production-de-papier-hygienique-avec-valmet/) |
| S16 | [Observ'Algérie, official EUR/DZD, 16 Nov 2026](https://observalgerie.com/2026/11/16/economie/taux-de-change-en-algerie-leuro-baisse-face-au-dinar-voici-les-cours-officiel-et-parallele/) |
| S17 | [Bank of Algeria policy rate 2.75%](https://www.tunisienumerique.com/la-banque-dalgerie-abaisse-son-taux-directeur-de-25-points-de-base-pour-le-fixer-a-275/) |
| S18 | [Les Afriques, salaries in Algeria 2026](https://lesafriques.com/en/2026/06/smic-algeria-2026-15-all-salaries-by-sector/) |
| S19 | [Hikrobot MV-CS050-10GC price](https://www.roboticscenter.ai/store/product/hikrobot-mv-cs050-10gc/) |
| S20 | [Festo VUVG valve price, Tameson](https://tameson.com/products/festo-5-2-monostable-air-solenoid-valve-g1-8-700-780l-min-574371) |
| S21 | [NVIDIA Jetson Orin Nano Super](https://blogs.nvidia.com/blog/jetson-generative-ai-supercomputer) |
| S22 | [Elementary tissue case study](https://elementaryml.com/success-stories/case-study-automated-inspection-packaging) |
| S23 | [Hilden, TAPPI PaperCon 2011](https://www.tappi.org/content/events/11papercon/documents/249.599.pdf) |
| S24 | [Fabrico, OEE for tissue converting](https://www.fabrico.io/blog/oee-for-tissue-converting/) |
