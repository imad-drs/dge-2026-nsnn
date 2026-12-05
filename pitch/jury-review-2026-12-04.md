# Jury panel review: SolVision cahier des charges V2 (4 Dec 2026)

Agent: `.claude/agents/jury-panel.md`. Input: `En-SolVision_Cahier_des_charges_V2_Visuel.pdf` (10 pages), `roi/`, `vision/`, open PRs #12 (ROI tab) and #13 (synth v3). Every number below was recomputed in Python.

## 1. Scoreboard

| | Score | Verdict |
|---|---|---|
| **Panel** | **54 / 100** | Clean ROI math and honest limits, but the detection chain contradicts itself (per-photo vs per-log, 2-tile rule) and the QC manager can sink it with one question on perforation. |
| PM (project manager) | 65 | Plan, gates and cost tables are good. Payback rests 100 % on two assumptions. |
| QC (plant quality manager) | 48 | Inspection point ignores the perforator; recall proof plan can't see buried defects; shape defects are born after the camera. |
| AI (machine-vision expert) | 48 | Test set described two incompatible ways; prototype false-reject rate is per photo, target per log; model name differs from the code. |

## 2. Scores (1–5)

| # | Criterion (weight) | PM | QC | AI | Points |
|---|---|---|---|---|---|
| 1 | Problem and inspection point (10) | | 3: free span is right, perforator missing | | 6 |
| 2 | Recall (15) | | 2: no way to count misses inside logs | 2: 2-tile rule drops 3 mm defects | 6 |
| 3 | False rejects (15) | | 2: per-photo 4.37 % vs per-log 0.5 % | | 6 |
| 4 | Accuracy and evidence (10) | | | 2: "split by photo" vs "may overlap training" | 4 |
| 5 | Latency and throughput (10) | | | 3: 44 ms CPU measured, 131 tiles/s on GPU not shown | 6 |
| 6 | Line integration (10) | 3: encoder-only timing to the saw | 3: accumulator between rewinder and saw | | 6 |
| 7 | Cost and ROI (15) | 3: math checks out, levers are assumptions | | | 9 |
| 8 | Deployment and risk (10) | 4: gates A/B, shadow mode, data plan | | | 8 |
| 9 | Consistency and sourcing (5) | 3 | | 3 | 3 |

Checked and correct ✓: line chain (5.4 M logs, 129.6 M rolls, 13 kt, 44 defective logs/day), optics (0.63 mm/px, 13.1 kHz, 4.7 px, 131 tiles/s), confusion matrix (94.1 / 97.2 / 93.1 / 4.37 %, F1 0.951), CAPEX 2,857,311 DA, OPEX 532,804 DA, levers A/B/C, payback 10.0 months, NPV 10.1 M DA, +7.38 M DA at 3 years, 900 → 90 ppm, 13 t paper, data-collection days, rule of three.

## 3. Critical errors (ranked by damage)

1. **False rejects: per photo ≠ per log** (p. 6–7, 9). A log is ~393 tiles [ESTIMATE: 131 tiles/s × 3 s]. At 4.37 % per tile, 100 % of good logs get flagged; with the 2-tile rule still ~53 % [ESTIMATE: independent errors]. So "the prototype would take 59 months" is wrong: as tested it never pays back. The 0.5 %/log target needs **≤ ~0.36 % per tile** with the 2-tile rule. **Fix:** add the per-tile target to EP-2, replace "59 months" with "per-log rate not measured yet; needs 12× fewer false flags per tile".
2. **The 2-tile rule kills small-defect recall** (p. 3). A tile is 406 mm along the web; a 3 mm hole lands in one tile, so the roll is never ejected. Contradicts EP-1 and EP-3. **Fix:** 50 % tile overlap (every point seen twice; 262 tiles/s, still one GPU) or "2 tiles in a row OR 1 tile above a high threshold τ_h".
3. **Perforation is missing** (p. 1, 4). On most rewinders the perforator sits between embosser and winding. Perforation lines shine in transmitted light exactly like tears. **Fix:** say where the camera sits relative to the perforator; mask perforation lines by encoder phase (known pitch) and train the anomaly model on perforated paper. [I'm not sure of FADERCO's layout: ask the coach.]
4. **Test set described two ways** (p. 6–7). "Split by source photo, never seen" vs "part of the 1,200 photos may overlap training images". Also the "1,200 photos" are synthetic images built from 40 real photos. **Fix:** "1,200 synthetic test images from held-out photos" if true, otherwise delete the split claim and lead with the 10/10 held-out real photos (95 % lower bound 69 %).
5. **Payback rests on assumptions only** (p. 9). Lever A: 1.50 of 1.65 M DA comes from one 500,000 DA export complaint [ASSUMPTION]; Essity's 2.6/kt counts all complaints, not visual defects. Lever B (73 % of net) rests on 25 drifts/yr and 80 % loss [ASSUMPTION]. Without export claims: net 1.9 M DA, payback **18 months** [ESTIMATE]. **Fix:** say it on the ROI slide ("payback lives on drift; week 0 = your reject and complaint logs") rather than let the jury find it.
6. **Second camera underpriced** (p. 5, 10). The hidden face also needs its own low-angle light (+456 k DA), and the backlight already occupies the space under the web. Real add-on ≈ 0.79 M DA → payback **12.8 months**, which breaks EC-2 (≤ 12). **Fix:** requote, or say "second camera + light: ~13 months".
7. **One roll or two?** Cover "one-roll ejector", EF-4 "only the affected roll", EP-2 and lever C "2 rolls". Also a tile (406 mm wide) spans ~4 lanes of 108 mm. **Fix:** "1 roll; 2 when the defect is on a lane boundary; we budget 2 (worst case)". Lane = box position, not tile.

Also wrong, lower damage:
- **Model name**: PDF says YOLO11n; repo notebook trains `yolov8s` (PR #13) / `yolov8n` (main). Anomaly model and OpenVINO export are not in the repo. Align the doc or push the code.
- **Shape / size defects** are mostly born at the log saw, downstream of the camera. The geometry gauge can only check web edges. Narrow the claim.
- **Timing to the saw**: logs pass through an accumulator before the saw, so "encoder pulses on the STM32" won't land on the right log. Need log tracking (log ID + photo-eye at saw infeed).
- **Drift "caught in 1 min"** vs alarm rule "≥ 3 folds in 10 min". True for a repeating fold (20 logs/min), so say that.
- **Re-check labour** costed at 607 DA/h vs 886 DA/h from the stated day rate: OPEX low by ~0.1 M DA [ESTIMATE].
- **"Fanless + RTX GPU" for $2,500**: RTX cards need fans; fanless options are Jetson-class. I'm not sure of the price: quote one.

## 4. Unsupported or untagged numbers
- FADERCO "founded 1986, ~30 % of the market, 60,000 t a year at Sétif" (p. 1): no tag.
- "Cotex": product name not verified; a FADERCO juror knows their brands. Say "a typical line" or check with the coach.
- "~5 mm by eye" today (p. 7) and 70 % manual recall from pharma/precision-part studies, not tissue.
- 135 DA/$ [ASSUMPTION] next to an official €-rate [S16]: use the official $ rate too (138 DA/$; payback 10.0 → ~10.1).
- Defect shares 30/25/20/20/5 % (tagged, fine, but say they drive the 15-day data plan).

## 5. Fixes ranked (points per hour)

| # | Time | Gain | Change |
|---|---|---|---|
| 1 | 20 min | +6 | Per-tile FR target (≤ 0.36 %) in EP-2; drop "59 months"; state per-log FR unmeasured |
| 2 | 15 min | +5 | 50 % tile overlap or τ_h single-tile rule; throughput 262 tiles/s |
| 3 | 15 min | +5 | One line on perforation + encoder-phase masking |
| 4 | 10 min | +4 | Rewrite the test-set sentence; lead with held-out real photos |
| 5 | 10 min | +3 | ROI slide: "drift pays, complaints are upside"; show 18-month case without export |
| 6 | 10 min | +2 | 1 roll vs 2 rolls, one sentence everywhere |
| 7 | 10 min | +2 | Second camera = camera + light, ~13 months |
| 8 | 15 min | +2 | Recall proof by **seeded defects** (100 marked defective sheets spliced in the jumbo) instead of an audit that can't see inside logs |
| 9 | 5 min | +1 | YOLO11n vs yolov8: match the code |
| 10 | 10 min | +1 | Log tracking through the accumulator; tag the FADERCO facts |

## 6. Q&A each juror will ask

**PM**
1. *If drift happens 5 times a year, not 25, what is payback?* B drops to 0.5 M DA; net ~1.4 M DA; ~24 months [ESTIMATE]. "That's why week 0 is your reject log; Gate B scales only on measured savings."
2. *What do you need from us on day 1?* "2.86 M DA, one planned stop, 10 min of labelling per shift for 6 weeks, and your reject and complaint logs."
3. *Who maintains it after you leave?* Have an answer: integrator contract or WellTech engineer, 12 days/yr budgeted.

**QC**
1. *How do you count missed defects inside logs?* "Seeded defects: we splice 100 marked defective sheets into a jumbo; zero misses proves ≥ 97 % at 95 % confidence."
2. *Your camera sees perforation as tears. How many false alarms?* Answer with the masking plan (error 3).
3. *4.37 % false rejects on my line means I lose half my production.* "That's per photo on a prototype; ejection is gated at ≤ 0.5 % of good logs measured over one week, shadow mode until then."

**AI**
1. *Were any of the 1,200 test images built from training photos?* Must have one clear answer (error 4).
2. *44 ms on CPU, you need 131 tiles/s and two models. Show it.* "29 img/s on CPU today; the GPU target is 7.6 ms per tile for both models, not yet measured."
3. *mAP50 0.69: why trust the boxes?* "The decision uses the score, not the box; boxes are for the operator. The anomaly map backs the detector."

**Next step:** fix errors 1–4 in the PDF (about 1 hour), then rerun `jury-panel` on V3.
