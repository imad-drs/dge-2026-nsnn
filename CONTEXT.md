# CONTEXT: DGE 2026, FADERCO "Smart Quality Control"

Read this first. It is the single source of truth for the challenge. If something here is wrong, fix it here (small commit) and tell the team.

Tags: `[SOURCE]` public or official fact · `[ASSUMPTION]` our input, change it when we learn more · `[ESTIMATE]` our calculation.

---

## 1. The brief (from the opening slides, 3 Dec 2026)

**Title:** Smart Quality Control. *Automatisation du contrôle qualité des produits finis par vision artificielle.* Official FADERCO challenge. [SOURCE: opening slides]

**Event:** DGE (Défi des Grandes Écoles) 2026, ENP Algiers, organised by CAP. 2 days: 3 and 4 Dec 2026.
**Coach:** Safir El Hadeuf.
**Sponsors:** FADERCO / WellTech Center, BNA, CAAR, Air Algérie, K Prestige.

### What we must deliver at the end of the 2 days
**Technical part: proof of concept**
- Design and simulate an automatic defect detection system, **validated on an existing set of images or videos, without physical products**.
- The system **classifies products as conform / non-conform** with a model we design and test in simulation.
- Detected defects are **localised visually** (bounding boxes or heatmaps) on the test images.

**Industrial and financial part: viability and deployment**
- **Line integration:** an architecture suited to **high line speed**.
- **Costing:** a preliminary estimate of the deployment cost.
- **Profitability:** industrial benefits and expected gains.

### The 4-step prototype pipeline they expect
| Step | Name | What it means |
|---|---|---|
| 01 | Acquisition | Capture from images, videos or real products |
| 02 | Visual detection | Localise and identify the defect precisely |
| 03 | Classification | Automatic sort: conform vs non-conform |
| 04 | Signalling | Operator alert or ejection trigger |

### The 4 KPIs the jury measures
| KPI | Slide name | Meaning | What we report |
|---|---|---|---|
| 01 | Précision | Overall correctness of the model's predictions | Accuracy (and precision) on a held-out test set |
| 02 | Détection visuelle | Catch **all** real defects | **Recall** on defective items (the most important one) |
| 03 | Classification | Minimise conform products rejected by mistake | **False reject rate** (false positive rate) |
| 04 | Temps de traitement | Latency in ms compatible with high line speed | ms per image, measured on the demo hardware, vs the line's time budget |

Trap: accuracy looks great when defects are rare (95% "all good" = 95% accuracy and 0 recall). Always show recall and false rejects together, as a curve (threshold sweep), and say which operating point we pick and why.

### What the jury rewards
> "Produce a proof of concept that is functional, reproducible, and has industrial development potential. The jury will judge the robustness of your vision model as much as the economic and hardware relevance of its integration at FADERCO." [SOURCE: slide "De l'algorithme au terrain industriel"]

So, in order: **problem understanding**, **a working, reproducible demo**, **KPIs measured honestly**, **ROI in DA**, **fits FADERCO's existing line**. FADERCO's own innovation scoring (Soolvit) also weights "compatibility with existing industrial processes" and "technology maturity (prototype preferred)". [SOURCE: soolvit.com]

---

## 2. FADERCO in brief

| Fact | Value | Tag |
|---|---|---|
| Group | Founded 1986, ~3,000 staff, 11 brands, revenue ~$180M (2020) ≈ 24 bn DA | [SOURCE: TSA] |
| Main tissue site | Sétif: 30 kt/yr + 30 kt/yr extension, Valmet machines, recycled paper + imported pulp | [SOURCE: Algerie360 2018; TSA Jan 2026] |
| Converting | Gambini lines (rewind, emboss, log saw, wrap). This is where finished products are made, so this is where our camera goes | [SOURCE: Tissue World Magazine] |
| Products | Toilet paper, kitchen towel, facial tissue, napkins, baby and adult diapers, wet wipes | [SOURCE: faderco.dz brands] |
| New line | Mostaganem (Warrak), +65–70 kt/yr, start-up 2028, export only for the first 3 years | [SOURCE: TSA] |
| Exports | ~$100M over 2022–24; 2,500+ containers to 20+ countries in 2026 (UK, Benelux, Tunisia) | [SOURCE: TSA] |
| Model tonnage for our numbers | 60,000 t/yr tissue | [ASSUMPTION] |

**The money:** fibre is by far the biggest cost (~7.7 bn DA/yr at 60 kt, 1% = ~77 M DA/yr). Energy is cheap in Algeria (10% gas saving ≈ 3 M DA/yr). So every quality argument should be expressed in **fibre / product saved, claims avoided and export reputation**, not in energy. [ESTIMATE: 1.05 t fibre/t, $900/t, 135 DA/$]

---

## 3. Likely defects on finished tissue products (to confirm with the coach)

Ask the coach early: **which product, which defects, and is there a dataset?** It decides everything.

| Family | Examples | Detection approach |
|---|---|---|
| Roll defects | Loose/telescoped roll, crushed core, wrong diameter, bad tail glue, dirty or torn sheet | Object detection (boxes) + geometry (diameter) |
| Pack defects | Torn or open film, bad seal, missing roll (wrong count), crushed pack | Detection + counting |
| Print / label | Missing, misaligned or smudged print, wrong lot code | Classification / OCR |
| Surface | Holes, specks, stains, embossing faults | Anomaly detection (heatmaps), trained on good samples only |

Model plan (from the coordinator, challenge it if data says otherwise): **YOLOv8** for boxes on labelled defects, **PatchCore / anomaly model** for heatmaps when we only have good samples. Public datasets (e.g. MVTec AD) can stand in until FADERCO's images arrive.

---

## 4. First numbers for line integration and ROI (refine in TASKS workstream C)

| Item | Value | Tag |
|---|---|---|
| Converting output per line | ~150 packs/min ≈ 2.5 packs/s | [ASSUMPTION, ask coach] |
| Latency budget per item | < 400 ms per pack at 2.5/s; target < 50 ms per image so one GPU/edge box can serve several cameras | [ESTIMATE] |
| Manual inspection today | 1–2 inspectors per line per shift, sampling only | [ASSUMPTION, ask coach] |
| Inspector cost | ~70,000 DA/month loaded | [ASSUMPTION] |
| Hardware per inspection point | Industrial camera + lighting + edge PC/Jetson + reject actuator ≈ 0.8–1.5 M DA | [ESTIMATE, verify prices] |

ROI levers, biggest first: export claims and returned containers avoided, broke/rework caught earlier, inspector time moved to higher-value work, data for root cause (link a defect to a converting machine).

---

## 5. Big résumé of our prep (what we already know and decided)

- **Team:** 5 engineering students. Strong in microelectronics, sensors/instrumentation, embedded (ESP32), visual design. Everyone knows Python and MATLAB. No chemistry background.
- **Our edge:** measurement and hardware. A live demo (webcam or ESP32-CAM on a real tissue pack, with an ejection signal from a microcontroller) sets us apart, since the brief says no physical products are *required*.
- **Pitch structure (agreed):** problem → cost → solution → demo → ROI → roadmap.
- **Jury lesson from our mock (1 Dec):** the coach-style scoring rewarded problem understanding and ROI in DA most. Lead with a number, tag every figure, show the demo early.
- **Method:** frame the problem with a number, split work (TASKS.md), estimate before precision, freeze by Day 2 midday, red-team before the pitch.
- **Our hardware (confirmed by imad, 3 Dec 11:09):** laptops with an NVIDIA **GTX 1650** (4 GB), but training/eval runs on **Colab T4** by preference. Controller: **STM32 Nucleo-F446RE** (reject timing / trigger, not vision). Lighting: **ring light**. Test product: **tissue sheets** we can photograph. No ESP32-CAM listed; camera = laptop webcam or phone (TBC). Latency KPI must be measured on the laptop GPU, not Colab, since the brief says "on the demo hardware".
- **Model roadmap (imad):** PatchCore (unsupervised) now; add a supervised detector once FADERCO defect data is collected. Keep PatchCore as the safety net for unseen defects.
- **Calculations:** `calc/dge_calcs.py` has payback, NPV, IRR and sensitivity functions. Use it for the ROI.
- **Earlier prep (predictive maintenance, effluent, FADERCO problem guide, mock challenges)** is archived at commit `23b15cd` on `main` (tag it `archive/pre-hackathon`). Not needed now; use only the FADERCO facts above.

## 6. Open questions for the coach (ask in the first hour)
1. Which product line and which defects matter most? Any examples or a dataset?
2. Line speed (packs or rolls per minute) at the inspection point?
3. How is QC done today (manual sampling? how many people? what reject rate?)
4. Cost of one escaped defect: customer complaint, returned pallet, export claim?
5. Is a physical demo welcome at the final presentation? Format and length of the pitch?
