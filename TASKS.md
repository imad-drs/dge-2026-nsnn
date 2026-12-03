# TASKS: workstreams for DGE 2026 Smart Quality Control

Four parallel workstreams. Each person (and their Claude) works **only in their workstream's folder** and reads `CONTEXT.md` first. Fill in the owner names yourselves.

| WS | Name | Owner | Folder | Feeds |
|---|---|---|---|---|
| A | Vision model + KPIs | _(name)_ | `vision/` | B (model file), D (KPI table, images) |
| B | Live demo, edge hardware, ejection signal | _(name)_ | `demo/` | D (demo video, latency) |
| C | Line architecture + cost / ROI | _(name)_ | `roi/` | D (ROI slide, architecture diagram) |
| D | Pitch deck + jury Q&A | _(name)_ | `pitch/` | Final presentation |
| Lead | Integration, timekeeping, questions to the coach | _(name)_ | root docs | Everyone |

Root docs (`CONTEXT.md`, `TASKS.md`, `CLAUDE.md`, `README.md`) are edited only by the Lead, or by small PRs that touch nothing else.

---

## A. Vision model + KPIs (`vision/`)
**Goal:** classify conform / non-conform and localise defects (boxes and/or heatmaps) on images or video.
- Pick the dataset (FADERCO's if given, else public: MVTec AD or a packaging/roll dataset) and write down why.
- Train a detector (YOLOv8) and/or an anomaly model (PatchCore) on a laptop or Colab.
- Evaluate on a held-out test set: accuracy, **recall on defects**, **false reject rate**, latency (ms/image), plus the threshold curve.

**Definition of done:**
- [ ] `vision/README.md` with the one-command run, dataset source, and the KPI table.
- [ ] Saved model weights + an inference function `predict(image) -> (label, score, boxes/heatmap)` that B can import.
- [ ] Recall vs false-reject curve (PNG) and 6 example images with boxes/heatmaps for the deck.

## B. Live demo, edge hardware, ejection signal (`demo/`)
**Goal:** show the 4-step pipeline live: acquisition → detection → classification → signalling.
- Webcam (or ESP32-CAM stream) → model from A → on-screen verdict with boxes.
- Non-conform → ejection signal: serial/Wi-Fi command to an ESP32 driving an LED/buzzer/servo "pusher".
- Measure end-to-end latency (frame in → signal out) in ms on the demo laptop.

**Definition of done:**
- [ ] `demo/README.md`: hardware list, wiring, one command to start.
- [ ] Runs live on a real tissue pack (good vs damaged) and with a recorded video fallback.
- [ ] Latency number measured and given to D. 30-second backup video recorded in case live fails.

## C. Line architecture + cost / ROI (`roi/`)
**Goal:** prove it fits a high-speed FADERCO converting line and pays back.
- Architecture: where the camera sits (after the wrapper / before palletising), lighting, trigger sensor, edge PC, reject actuator, link to MES/SCADA.
- Time budget: line speed → ms available per item → check vs B's latency.
- CAPEX per inspection point and per line, OPEX, savings (claims, broke, labour, data), payback, NPV with `calc/dge_calcs.py`, sensitivity on the 2–3 shakiest assumptions. All in DA, every number tagged.

**Definition of done:**
- [ ] `roi/README.md` with the architecture diagram and the cost table.
- [ ] ROI script or notebook that recomputes everything from an assumptions block.
- [ ] One-line result for the deck: "X M DA CAPEX, Y M DA/yr savings, payback Z months", plus the tornado/sensitivity chart.

## D. Pitch deck + jury Q&A (`pitch/`)
**Goal:** a clear story in the agreed order: problem → cost → solution → demo → ROI → roadmap.
- Build the deck as soon as A, B, C have first numbers (placeholders first, real numbers later).
- Write the speaker script with timings and assign speakers.
- Prepare 15 jury questions with short answers (KPIs, data, false rejects, cost, scaling to the Mostaganem line, maintenance, what if lighting changes).

**Definition of done:**
- [ ] Deck (PPTX or PDF) in `pitch/` with one number per slide and the 4 KPIs on one slide.
- [ ] `pitch/qa.md` with questions and answers.
- [ ] Two full timed rehearsals done; red-team pass with the `devils-advocate-judge` agent.

---

## Checkpoints (adjust to the official schedule)
| When | What |
|---|---|
| Day 1, +1 h | Coach questions answered (CONTEXT §6), dataset chosen |
| Day 1, end | A: first model + KPIs · B: live pipeline with a dummy model · C: architecture + first ROI · D: deck skeleton |
| Day 2, midday | **Freeze**: no new features, only fixes and rehearsals |
| Day 2, final | Pitch |
