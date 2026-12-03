# A. Vision model + KPIs

**Owner:** _(name)_ · Read `../CONTEXT.md` first.

**Task:** classify each product as conform / non-conform and localise defects (boxes and/or heatmaps) on images or video.
1. Pick the dataset: FADERCO's if the coach gives one, else a public stand-in (MVTec AD or a packaging dataset). Write down why.
2. Train YOLOv8 (labelled defects → boxes) and/or PatchCore (good samples only → heatmaps) on a laptop or Colab.
3. Evaluate on a held-out test set: accuracy, **recall on defects**, **false reject rate**, latency (ms/image), and the recall vs false-reject curve.

**Definition of done**
- [ ] This README has the one-command run, the dataset source and the KPI table.
- [ ] Saved weights + `predict(image) -> (label, score, boxes/heatmap)` importable by `demo/`.
- [ ] Recall vs false-reject curve (PNG) + 6 example images with boxes/heatmaps for `pitch/`.

**Latest result:** _(fill in)_
