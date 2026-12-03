# Smart QC: how to run (vision)

**Open in Colab (T4 GPU, Run all, ~25 min):**
https://colab.research.google.com/github/imad-drs/dge-2026-nsnn/blob/claude/project-thread-o40cpy/vision/smart_qc.ipynb

| File | What |
|---|---|
| `smart_qc.ipynb` | Full PoC: data → PatchCore (primary) → YOLOv8n (optional) → 4 KPIs + recall vs false-reject curve → exports |
| `qc_core.py` | PatchCore + KPI helpers (embedded in the notebook; edit here, then `python vision/build_notebook.py`) |

- **Primary model = PatchCore**, trained on good images only. Heatmap + boxes + conform/non-conform.
- **Default data = MVTec AD `carpet`** (texture proxy for tissue). Switch `CATEGORY` or point `OWN_DATA_DIR` at your phone photos (`good/`, `defect/`).
- **Threshold is set on a calibration half, KPIs are reported on the held-out half.**
- YOLO runs only when masks/boxes exist (MVTec has them; phone photos need labelling) — set `YOLO_EPOCHS = 0` to skip.
- Outputs (`outputs/`): `qc_patchcore.pt`, `yolo_best.pt`, `kpis.csv`, `recall_vs_false_reject.png`, `heatmaps.png` → feed `demo/demo_live.py`.
