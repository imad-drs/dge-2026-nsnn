# vision/synth: synthetic defect dataset generator

Turns ~10 real photos per defect into a YOLO dataset (images + boxes + pixel masks), reproducibly.

```bash
pip install opencv-python numpy
python vision/synth/synth.py --demo                         # self-test on fake photos (~20 s)
python vision/synth/synth.py --input data/raw --out data/synth --n 800 --seed 42 --clean
yolo detect train data=data/synth/data.yaml model=yolov8n.pt imgsz=1024   # then train
```

## Colab training (batch1 dataset)

```python
# upload dataset_batch1_3k_640.zip to Google Drive first
!pip -q install ultralytics
from google.colab import drive; drive.mount('/content/drive')
!unzip -q /content/drive/MyDrive/dataset_batch1_3k_640.zip -d /content/ds
!yolo detect train data=/content/ds/data.yaml model=yolov8n.pt imgsz=640 epochs=60 batch=32 patience=15 fliplr=0 mosaic=1.0
!yolo detect val data=/content/ds/data.yaml model=runs/detect/train/weights/best.pt split=test
```
`fliplr=0` because the flips are already in the data. Report recall on `split=test` (real photos only).

## Separate synthetic test set

```bash
python vision/synth/make_testset.py --input <raw> --out data/synth_test --n 600 --seed 2026
```
Rebuilds the training split (same `--train-seed 42` and `--split`), then uses only the **val** photos as canvases and defect donors, leaves the real test photos out, and makes ~45% defect-free images (fresh clean crops; up to 40% of them from the one clean sheet, which was in train and is flagged `(train)` in `manifest.csv`). New seed = new placements, sizes and lighting. Still synthetic and from the same photos.

## Batch 1 + 2 (40 real photos)

Batch 2 added 19 new photos (10 defective, 9 clean; labels in `real_labels/batch2/`). 10 whole photos are held out in `raw/test/` (p01 p06 p09 p12 b2_01 b2_05 b2_10 + 3 clean sheets) and never trained on.

```bash
python vision/synth/synth.py --input raw --out data/b12_train --n 2750 --seed 42 --size 640 --rot --classes hole tear fold --min-vis 15 --clean
python vision/synth/make_testset.py --input raw --out data/b12_test --n 600 --seed 2026 --canvas-split heldout --severities medium large --min-vis 20
```
`--canvas-split heldout`: every canvas, donor and negative comes from `raw/test/` only. Test defects are medium/large and pass a stricter visibility filter (clearly visible, as the spec "visible defect" asks).

## Dashboard

```bash
pip install streamlit pandas
streamlit run vision/synth/dashboard.py
```

1. **Dataset**: sliders for every generator option, a one-defect playground (class, size, method, flip), build + download a zip for Colab.
2. **Line + camera**: web speed, width, camera pixels, fps, exposure, model latency → mm per pixel, smallest visible defect, motion blur, web coverage, GPU load, time budget, with fixes when a limit is hit.
3. **Threshold + KPIs**: upload `scores.csv` (`label,score` from the model on the real test set) or use stand-in scores → threshold slider, recall, false rejects, accuracy, confusion matrix, recall vs false-reject curve, escapes and false rejects per year in DA.

The line-cadence simulation can plug in as another tab.

## 1. Take the photos

```
data/raw/good/*.jpg                    defect-free sheets (take 20+, they are the canvas)
data/raw/defects/hole/*.jpg            ~10 per class: hole, tear, fold, stain, shape
data/raw/test/good/, test/defects/<class>/   OPTIONAL: separate photos used only for the KPIs
```

- **Dark backdrop** (black cloth), ring light, fixed camera height. The script finds the sheet as "bright paper on dark", and holes/tears show black through the paper, which makes them easy to label.
- `shape` = wrong size or shape (cut corner, skewed cut, sheet too short/narrow). Its label is the whole sheet.
- Hand labels: a `.txt` box is trusted as drawn and its class comes from the line, so one photo can hold several defects. For holes/tears only the dark opening + fringe is cut for transplants; folds are transplanted at ±20% size and 90° turns only, so the emboss pattern still matches. See `real_labels/`.
- Labels are optional: put `photo.txt` (YOLO box) or `photo.png` (white = defect) next to a photo. Otherwise the script auto-labels it. **Folds are faint: label them by hand.** The script prints the photos where it found nothing.

## 2. What the script does (principle)

| Step | What | Why |
|---|---|---|
| 1. Split first | Each *physical photo* goes to train / val / test (60/20/20, seeded) **before** any augmentation | A flipped copy of a test photo in train is a leak: the KPIs would look great and be fake |
| 2. Find the sheet | Otsu threshold (paper vs backdrop) → biggest contour → convex hull | Defects are only placed on paper; edge tears stay inside the hull |
| 3. Auto-label | Compare each pixel to the local paper background (big median filter); keep strong differences + dark pixels (backdrop seen through a hole) | Turns 50 photos into masks without drawing boxes |
| 4. Flips | Every real train/val photo → original, flip X, flip Y, flip XY (×4). Boxes are recomputed from the flipped mask | Your request; free and 100% realistic |
| 5. Transplant (60% of synthetic defects) | Cut a real defect with its mask, **resize X and Y independently** (severity), rotate 0–360°, flip, paste on a good sheet with **Poisson blending** (`cv2.seamlessClone`) or a feathered alpha blend | "Tweak the dimensions": real defect texture, new size, new place |
| 6. Procedural (40%) | Hole = wobbly ellipse showing the backdrop + white fibre fringe; tear = jagged path from an edge inward, getting thinner; fold = crease highlight + shadow band; stain = fractal (Perlin-like) noise blob, coffee/tea/dirt tint; shape = cut corner, wedge or shrink | Shapes and sizes the 10 photos don't cover |
| 7. Domain randomisation | Random brightness, contrast, white balance, gamma, blur, sensor noise; 2 blending methods | The model can't learn the generator's fingerprint |
| 8. Negatives | 30% of synthetic images stay defect-free (flips + lighting only) | Teaches "good" too: fights **false rejects** |
| 8b. Camera realism | Small turn (±8°) and tiny perspective on synthetic images; uneven light (ring-light vignette, side gradient). **No zoom on purpose**: the camera height is fixed on the line, so sheet size is the signal for `shape` | Real photos are never perfectly square or evenly lit |
| 8c. `--rot` | Adds 90°/270° turns: 8 orientations per real photo instead of 4 | Sheets have no "up" |
| 8d. Safety | A defect photo where no defect was found is **skipped** (else it would teach "this defect is good"); `stats.txt` gives boxes per class and split, defect-free share, median box size | Catch imbalance before training |
| 8e. Few clean sheets | Defect photos are also used as canvases (their real defects stay labelled, synthetic ones are added), and defect-free crops of defect photos become extra negatives (`--crops`, `--no-defect-canvas`) | Batch1 had 1 clean sheet: without this every synthetic image had the same background |
| 8f. No zoom shortcut | Crops are canvases for defects too, 50% crop share among defect and defect-free images; small folds bumped to medium (a 3–6% crease is invisible on embossed paper) | Otherwise "zoomed-in paper = good" is a shortcut the model can learn |
| 9. Test set | Real photos only, no flips (`--test-flips` to override) | KPIs on real defects; the count of unique defects is honest |

Severity = defect size as a share of the sheet's short side: **small 3–6%, medium 6–12%, large 12–25%** (`--severities small medium`).

## 3. Outputs

`data.yaml` (Ultralytics), `images/ labels/ masks/` per split (mask pixel = class id + 1, for segmentation or PatchCore pixel-AUROC), `manifest.csv` (source photo, method, class, severity, flip of every image), `preview.jpg` (12 train images with boxes), `label_check/` (auto-labels on your real photos: **look at these first**).

Same `--seed` + same photos = same dataset, byte for byte.

## 4. Limits (say them before the jury does)

- **Synthetic ≠ real.** Report recall and false rejects on the real test photos only. With 60 real test defects and 0 misses, recall ≥ 95% (rule of three: 3/60). With 10 photos per class, the default split gives only 2 test photos per class: **take a separate `raw/test/` batch** (≥ 12 per class).
- Wrong *size* in mm needs a fixed camera height (mm per pixel). A geometric check (sheet contour → width × length in mm vs spec ± tolerance) is more reliable than a learned detector for that class.
- Transplanted tears can land in the middle of the sheet; procedural tears always start at an edge.

| Option | Default | Meaning |
|---|---|---|
| `--n` | 800 | synthetic train images |
| `--size` | 1024 | max image side (px) |
| `--split` | 0.6 0.2 0.2 | train/val/test by physical photo (ignored if `raw/test/` exists) |
| `--classes` | all 5 | e.g. `--classes hole tear` |
| `--good-frac` | 0.3 | share of synthetic images left defect-free |
| `--transplant-frac` | 0.6 | share of defects cut from real photos (rest procedural) |
| `--rot` | off | 8 orientations per real photo |
| `--no-geo` | | turn off tilt/perspective |

Speed and size: ~0.1 s and ~150 KB per image at 1024 px. 10,000 images ≈ 17 min and 1.5 GB. For YOLO at `imgsz=640`, use `--size 640`: about 3× smaller.
