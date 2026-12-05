# Jury panel review 2: cahier des charges V3 (5 Dec 2026)

Agent: `.claude/agents/jury-panel.md`, retuned to the official FADERCO / CAP brief (Part A vision model 50 pts, Part B economic and material relevance 50 pts; public data allowed; the prototype is judged as a proof of concept, never against the industrial target).
Input: cahier des charges V3 (LaTeX, EN + FR, cover + 10 pages), model card v2, dataset v2 README, ROI workbook.

## 1. Scoreboard

| Version | Part A (model) | Part B (integration and money) | Penalty | **Total** |
|---|---|---|---|---|
| V2 (4 Dec), new rubric | 31 / 50 | 36 / 50 | −3 | **64 / 100** |
| **V3 (5 Dec)** | **37 / 50** | **41 / 50** | −2 | **76 / 100** |

The first review's 54 used a harsher, generic rubric. On the official rubric V2 scores 64 and V3 scores 76. The gain comes from a clear ejection rule, an honest test description, the recall proof plan and the removal of the prototype-vs-target comparison.

## 2. Scores, in plain words

| # | Criterion (weight) | Score | What the jury sees |
|---|---|---|---|
| A1 | Proof of concept works end to end (10) | 4/5 → **8** | The prototype finds holes, tears and folds, draws a box and a heat map, and runs live from the delivered code. Stains and wrong shapes had no training photos, so they are not shown working yet. |
| A2 | KPI 01 Précision (5) | 4/5 → **4** | Accuracy 94.1% is shown with the full confusion matrix and precision, which is the right way. It comes from the batch test, whose images share their source photos with training. |
| A3 | KPI 02 Détection visuelle (10) | 4/5 → **8** | The new rule ejects a roll on one confirmed defect, so a single 3 mm hole is no longer missed. Recall is proved on the line with 100 seeded defects, which is a real test plan. The prototype's 93.1% is honest but based on one paper type. |
| A4 | KPI 03 Classification (10) | 3.5/5 → **7** | The doc now separates per-photo (prototype) and per-log (target) rates and explains how the two-model check keeps false ejections low. The per-tile budget (≤ 13 false flags per million tiles) is still a target with no measurement behind it. |
| A5 | KPI 04 Temps de traitement (5) | 4/5 → **4** | 44 ms per image measured on a normal CPU, inside the 50 ms budget and far before the saw (3 s). The 131 tiles per second for the full web needs the GPU and is not measured yet. |
| A6 | Evidence and reproducibility (10) | 3/5 → **6** | Code, model files, dataset and split list are delivered, so anyone can rerun it. The only fully clean test is 10 real photos (10/10), which is small; the 1,200-image test is larger but not fully separate from training. |
| B1 | Problem specification (10) | 4.5/5 → **9** | FADERCO facts now cite the official brief, defects are tied to where they appear and which light shows them, and each requirement maps to Intelligent / Fiable / Économique. The line is a typical one built from public data, which is allowed and clearly tagged. |
| B2 | Line integration (10) | 4/5 → **8** | The doc now says exactly which roll is ejected: the box position gives the roll number across the web and the log along it, and the log is tracked through the accumulator to the saw. Watchdog, PLC link and manual fallback are there. |
| B3 | Hardware and science (10) | 4/5 → **8** | Camera, resolution, line rate and exposure are calculated, and each choice cites a study. Lights and the AI PC are priced by assumption, not by a quote. |
| B4 | Chiffrage (10) | 4/5 → **8** | CAPEX 2.86 M DA and OPEX 0.53 M DA/yr are itemised with landed cost and tags. Three of the biggest lines (two lights, PC) are assumptions. |
| B5 | Rentabilité and deployment (10) | 4/5 → **8** | Payback 10.0 months, NPV 10.1 M DA, sensitivity chart and pilot gates are clear. The complaint lever leans on a 500,000 DA export claim that has no source. |
| – | Consistency (−5 max) | **−2** | The visual PDFs, the "Synthèse jury" PDF, the web platform and the ROI workbook still say the second camera gives 11.0 months (now 12.8) and the tutorial video shows 7.5 months. |

## 3. What still costs points (most first)

1. **The clean test is only 10 photos.** The model card says the 1,200-image test images come from the same photos used in training, so a juror can dismiss it. Fix: run model v2 on `testset_b12_600` (600 images built only from the held-out photos, already in project files): about 1 minute of CPU, and it gives clean KPIs on 600 images. **+3 to +4 pts.**
2. **Old numbers in the other documents.** The visual PDFs (EN/FR), the Synthèse jury PDF, the platform and the workbook must show the same values as V3 (second camera 12.8 months, ejection rule, test wording). **+2 pts.**
3. **Export complaint cost has no source.** 500,000 DA per export claim drives most of lever A. Find a public figure (export claim or return cost) or call lever A "upside" and show payback on drift alone (19.5 months is already in the chart). **+1 to +2 pts.**
4. **Lights and AI PC are unquoted.** One online list price per item (2.6 m LED line light, GPU industrial PC) turns three assumptions into sources. **+1 to +2 pts.**
5. **Perforation, asked aloud.** The team chose not to write about it. Keep this oral answer ready: "the camera sits before winding; perforation lines are a fixed pattern at a known pitch, so they are masked by encoder position and learned as normal paper by the anomaly model."

## 4. Q&A each juror will ask

**Project manager**
1. *What do you need from us on day 1?* 2.86 M DA, one planned stop, 10 minutes of labelling per shift for 6 weeks, and the reject and complaint logs.
2. *What if drift happens 5 times a year, not 25?* Payback goes to about 24 months [ESTIMATE]; that is why Gate B scales only on measured savings.
3. *Who maintains it?* 12 engineer-days a year are budgeted; spare camera, lens and PC image allow repair within one shift.

**Quality-control manager**
1. *How do you count missed defects inside logs?* 100 marked defects spliced into a test jumbo; zero misses proves ≥ 97% at 95% confidence.
2. *How do you know which roll to throw away?* Box position across the web gives the roll (÷ 108 mm), encoder count gives the log, and the STM32 tracks the log through the accumulator to the saw.
3. *4.37% false rejects would ruin my line.* That is per photo on a phone-camera prototype; ejection stays off until Gate A shows ≤ 0.5% of good logs on the line.

**AI expert**
1. *Is your test set clean?* 10 real photos were set aside before training and never used: 10/10. (Stronger once the 600-image clean test is run.)
2. *Can two models really reach 13 false flags per million tiles?* The detector alone does not; requiring both to agree multiplies their error rates, and Gate A measures it before any ejection.
3. *mAP50 0.69: why trust the boxes?* The decision uses scores, not box precision; boxes guide the operator, and the box centre only has to fall in the right 108 mm roll.

**Next step:** run model v2 on the 600-image clean test set and put its numbers in section 3.1.
