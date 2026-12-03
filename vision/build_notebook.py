"""Regenerate smart_qc.ipynb from the cells below (keeps qc_core.py embedded and in sync).
Run: python vision/build_notebook.py
"""
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).parent
core = (HERE / "qc_core.py").read_text()

md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = [
md("""# Smart QC: defect detection PoC (FADERCO challenge)

**What this notebook does, end to end (about 25 min on a free Colab T4 GPU):**
1. Gets a defect dataset (MVTec AD by default, or your own `good/` + `defect/` folders or videos).
2. Trains **PatchCore** on *good images only* → anomaly score + heatmap + boxes. No defect labels needed.
3. Trains **YOLOv8n** on the few labelled defects → named boxes.
4. Picks the decision threshold on a *calibration* half, reports the 4 jury KPIs on the *held-out* half:
   **accuracy, recall, false-reject rate, latency (ms)**, plus the **recall vs false-reject curve**.
5. Exports `qc_patchcore.pt` + `yolo_best.pt` for `demo/demo_live.py`.

**Colab:** Runtime → Change runtime type → **T4 GPU**, then Runtime → Run all.
**Laptop:** works on CPU too (set `BACKBONE = "resnet18"`, slower training, still < 15 min).

Positive class = **defect (non-conform)**. Recall = share of defects caught. False reject = share of good products ejected."""),

code("""# 1) Setup
import sys, subprocess, importlib
def pip(*p): subprocess.run([sys.executable, "-m", "pip", "install", "-q", *p], check=True)
for mod, pkg in [("ultralytics", "ultralytics"), ("cv2", "opencv-python-headless"), ("sklearn", "scikit-learn"), ("pandas", "pandas")]:
    if importlib.util.find_spec(mod) is None:
        pip(pkg)
import torch; print("torch", torch.__version__, "| GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "none (CPU)")"""),

md("`qc_core.py` (PatchCore + KPI helpers) is embedded below so the notebook runs alone. Same file as `vision/qc_core.py` in the repo."),
code("%%writefile qc_core.py\n" + core),

code("""# 2) Config: the only cell you should need to edit
CATEGORY      = "carpet"   # MVTec proxy for tissue texture. Try: carpet, leather, grid, tile (textures) or bottle, capsule (objects)
OWN_DATA_DIR  = None       # YOUR PHOTOS: e.g. "/content/tissue" with good/ and defect/ (+ optional masks/, same file names).
                           # Phone photos of real packs work: ~30+ good, 10+ defect, same framing + light. 60% of good/ trains
                           # PatchCore, the rest + all defect/ become the test set. Upload a zip to Colab and unzip it there.
OWN_VIDEOS    = {}         # e.g. {"good": "line_ok.mp4", "defect": "line_ko.mp4"} -> frames extracted into OWN_DATA_DIR
TARGET_RECALL = 0.98       # operating point: catch >= 98% of defects, then minimise false rejects
IMG_SIZE      = 256
BACKBONE      = "wide_resnet50_2" if torch.cuda.is_available() else "resnet18"
YOLO_EPOCHS   = 60         # ~6 min on T4. Set 0 to skip YOLO.
SEED          = 0
OUT = "outputs"; import os; os.makedirs(OUT, exist_ok=True)
MVTEC_URL = ("https://www.mydrive.ch/shares/163178/c8212c2166a9e4dfe22dd1bed476a345/"
             "download/420938113-1629960298/mvtec_anomaly_detection.tar.xz")  # official, 4.9 GB, ~3 min on Colab"""),

code("""# 3) Data: own videos -> frames (optional)
import cv2
from pathlib import Path
def video_to_frames(video, out_dir, every_n=5):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    cap, i, k = cv2.VideoCapture(str(video)), 0, 0
    while True:
        ok, f = cap.read()
        if not ok: break
        if i % every_n == 0:
            cv2.imwrite(str(out_dir / f"{Path(video).stem}_{i:05d}.jpg"), f); k += 1
        i += 1
    print(f"{video}: {k} frames -> {out_dir}")
for label, vid in OWN_VIDEOS.items():
    video_to_frames(vid, Path(OWN_DATA_DIR) / label)"""),

code("""# 4) Data: download MVTec category (skipped if you use your own data)
import tarfile, urllib.request, shutil
DATA = Path("data")
if OWN_DATA_DIR is None and not (DATA / CATEGORY).exists():
    DATA.mkdir(exist_ok=True)
    arc = DATA / "mvtec.tar.xz"
    if not arc.exists():
        print("downloading MVTec AD (4.9 GB)...")
        subprocess.run(["wget", "-q", "-O", str(arc), MVTEC_URL], check=True) if os.name != "nt" else urllib.request.urlretrieve(MVTEC_URL, arc)
    print("extracting", CATEGORY, "(2-4 min, xz is slow)...")
    if os.name != "nt":
        subprocess.run(["tar", "-xJf", str(arc), "-C", str(DATA), "--wildcards", f"*{CATEGORY}/*"], check=True)
    else:
        with tarfile.open(arc) as t:
            t.extractall(DATA, members=[m for m in t if m.name.lstrip("./").split("/")[0] == CATEGORY])
    if not (DATA / CATEGORY).exists():   # archive had a top-level folder
        hit = next(DATA.rglob(CATEGORY)); shutil.move(str(hit), str(DATA / CATEGORY))
print("ready" if OWN_DATA_DIR or (DATA / CATEGORY).exists() else "MANUAL: download the category from mvtec.com/company/research/datasets/mvtec-ad and unzip into data/")"""),

code("""# 5) Build file lists + stratified 50/50 split (calibration | held-out evaluation)
import numpy as np, random
from qc_core import list_images
rng = random.Random(SEED)
def mask_for(p):
    if OWN_DATA_DIR:
        m = Path(OWN_DATA_DIR) / "masks" / p.name
    else:
        m = p.parents[2] / "ground_truth" / p.parent.name / f"{p.stem}_mask.png"
    return m if m.exists() else None

if OWN_DATA_DIR:
    good_all = list_images(Path(OWN_DATA_DIR) / "good"); rng.shuffle(good_all)
    n_tr = int(0.6 * len(good_all))
    train_good, test_good = good_all[:n_tr], good_all[n_tr:]
    test_def = list_images(Path(OWN_DATA_DIR) / "defect")
else:
    root = DATA / CATEGORY
    train_good = list_images(root / "train" / "good")
    test_good = list_images(root / "test" / "good")
    test_def = [p for p in list_images(root / "test") if p.parent.name != "good"]

def split(lst):
    lst = lst[:]; rng.shuffle(lst); h = len(lst) // 2; return lst[:h], lst[h:]
cal_good, ev_good = split(test_good); cal_def, ev_def = split(test_def)
cal = cal_good + cal_def; y_cal = np.r_[np.zeros(len(cal_good)), np.ones(len(cal_def))]
ev  = ev_good + ev_def;   y_ev  = np.r_[np.zeros(len(ev_good)),  np.ones(len(ev_def))]
print(f"train good: {len(train_good)} | calibration: {len(cal_good)} good + {len(cal_def)} defect | "
      f"evaluation: {len(ev_good)} good + {len(ev_def)} defect")
print("defect types:", sorted({p.parent.name for p in test_def}))"""),

md("## A. PatchCore: unsupervised, trained on good products only"),
code("""# 6) Train PatchCore (memory bank of good patches) and score everything
import time
from qc_core import PatchCore, threshold_for_recall, kpis, recall_vs_false_reject, time_ms, load_rgb
t0 = time.time()
pc = PatchCore(size=IMG_SIZE, backbone=BACKBONE).fit(train_good)
print(f"training time: {time.time()-t0:.0f} s")
s_cal, m_cal = pc.predict_paths(cal)
s_ev,  m_ev  = pc.predict_paths(ev)
pc.threshold = threshold_for_recall(s_cal, y_cal, TARGET_RECALL)    # chosen on calibration half ONLY
pc.score_range = [float(np.percentile(s_cal, 1)), float(np.percentile(s_cal, 99))]
print(f"threshold = {pc.threshold:.3f} (target recall {TARGET_RECALL:.0%} on calibration set)")"""),

code("""# 7) The 4 jury KPIs on the HELD-OUT half
import pandas as pd
from sklearn.metrics import roc_auc_score
img = load_rgb(ev[0], IMG_SIZE)
lat_pc = time_ms(lambda: pc.predict([img]))
k_pc = kpis(y_ev, s_ev >= pc.threshold) | {"latency_median_ms": lat_pc["median_ms"], "latency_p95_ms": lat_pc["p95_ms"],
                                            "AUROC": 100 * roc_auc_score(y_ev, s_ev)}
pd.DataFrame([k_pc], index=["PatchCore"]).round(1)"""),

code("""# 8) Recall vs false-reject curve (the slide the jury needs)
import matplotlib.pyplot as plt
def plot_curve(ax, scores, y, thr, name, color):
    _, rec, frr = recall_vs_false_reject(scores, y)
    ax.plot(frr, rec, color=color, lw=2, label=name)
    k = kpis(y, scores >= thr); ax.scatter([k["false_reject_%"]], [k["recall_%"]], color=color, s=70, zorder=3, edgecolor="k")
    ax.annotate(f"{k['recall_%']:.0f}% recall @ {k['false_reject_%']:.1f}% FR", (k["false_reject_%"], k["recall_%"]),
                textcoords="offset points", xytext=(10, -15), fontsize=9)
fig, ax = plt.subplots(figsize=(6, 4.5))
plot_curve(ax, s_ev, y_ev, pc.threshold, "PatchCore", "#1f5fbf")
ax.set_xlabel("False rejects (% of good products ejected)"); ax.set_ylabel("Recall (% of defects caught)")
ax.set_title(f"Recall vs false rejects, held-out set ({CATEGORY})"); ax.grid(alpha=.3); ax.legend(loc="lower right")
ax.set_xlim(-1, 60); ax.set_ylim(0, 101); fig.tight_layout(); fig.savefig(f"{OUT}/recall_vs_false_reject.png", dpi=200); plt.show()"""),

code("""# 9) Localisation: heatmaps + boxes (+ ground truth contour where a mask exists)
from qc_core import overlay, heatmap_to_boxes
vmin, vmax = pc.score_range
idx = [i for i in range(len(ev)) if y_ev[i] == 1][:6] + [i for i in range(len(ev)) if y_ev[i] == 0][:2]
fig, axs = plt.subplots(2, len(idx), figsize=(2.6 * len(idx), 5.6))
for c, i in enumerate(idx):
    im = load_rgb(ev[i], IMG_SIZE); ov = overlay(im, m_ev[i], vmin, vmax).copy()
    for x, y, w, h in heatmap_to_boxes(m_ev[i], pc.threshold):
        cv2.rectangle(ov, (x, y), (x + w, y + h), (255, 255, 255), 2)
    mk = mask_for(ev[i])
    if mk is not None:
        g = cv2.resize(cv2.imread(str(mk), 0), (IMG_SIZE, IMG_SIZE))
        cs, _ = cv2.findContours((g > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(im, cs, -1, (0, 255, 0), 2)
    verdict = "NON-CONFORM" if s_ev[i] >= pc.threshold else "CONFORM"
    axs[0, c].imshow(im); axs[0, c].set_title(ev[i].parent.name, fontsize=9)
    axs[1, c].imshow(ov); axs[1, c].set_title(f"{verdict}\\nscore {s_ev[i]:.2f}", fontsize=9,
                                             color="red" if verdict == "NON-CONFORM" else "green")
for a in axs.flat: a.axis("off")
fig.tight_layout(); fig.savefig(f"{OUT}/heatmaps.png", dpi=150); plt.show()
pc.save(f"{OUT}/qc_patchcore.pt"); print("saved", f"{OUT}/qc_patchcore.pt")"""),

md("## B. YOLOv8: supervised, named defect boxes\nLabels are generated automatically from the segmentation masks (one box per connected defect region). One class `defect`: with ~50 labelled images, splitting into 5 classes would starve each one."),
code("""# 10) Build a YOLO dataset from the CALIBRATION half (eval half stays unseen)
import shutil, yaml
Y = Path("yolo_ds")
if YOLO_EPOCHS:
    shutil.rmtree(Y, ignore_errors=True)
    for sub in ["images/train", "labels/train"]: (Y / sub).mkdir(parents=True)
    n_box = 0
    bg = cal_good + rng.sample(train_good, min(60, len(train_good)))   # background images teach "no defect"
    for p in cal_def + bg:
        im = cv2.imread(str(p)); H, W = im.shape[:2]
        name = f"{p.parent.name}_{p.stem}"
        cv2.imwrite(str(Y / "images/train" / f"{name}.jpg"), im)
        lines = []
        mk = mask_for(p) if p in cal_def else None
        if mk is not None:
            g = cv2.resize(cv2.imread(str(mk), 0), (W, H)) > 127
            n, _, st, _ = cv2.connectedComponentsWithStats(g.astype(np.uint8))
            for j in range(1, n):
                x, y, w, h, a = st[j]
                if a < 20: continue
                lines.append(f"0 {(x + w/2)/W:.5f} {(y + h/2)/H:.5f} {w/W:.5f} {h/H:.5f}"); n_box += 1
        (Y / "labels/train" / f"{name}.txt").write_text("\\n".join(lines))
    yaml.safe_dump({"path": str(Y.resolve()), "train": "images/train", "val": "images/train", "names": {0: "defect"}},
                   open(Y / "data.yaml", "w"))
    print(f"{len(cal_def)} defect images, {n_box} boxes, {len(bg)} background images")
    if n_box == 0:
        YOLO_EPOCHS = 0; print("No masks -> no boxes: YOLO skipped. Label boxes in Roboflow/CVAT to enable it.")"""),

code("""# 11) Train YOLOv8n (nano = fastest, the one you would put on a line)
from ultralytics import YOLO
if YOLO_EPOCHS:
    yolo = YOLO("yolov8n.pt")
    yolo.train(data=str(Y / "data.yaml"), epochs=YOLO_EPOCHS, imgsz=512, batch=16, seed=SEED,
               project=OUT, name="yolo", exist_ok=True, verbose=False, plots=False)
    yolo = YOLO(f"{OUT}/yolo/weights/best.pt"); shutil.copy(f"{OUT}/yolo/weights/best.pt", f"{OUT}/yolo_best.pt")"""),

code("""# 12) YOLO image score = max box confidence; same KPIs on the held-out half
YOLO_CONF = 0.25
def yolo_scores(paths):
    out = []
    for i in range(0, len(paths), 16):
        for r in yolo.predict([str(p) for p in paths[i:i+16]], imgsz=512, conf=0.01, verbose=False):
            out.append(float(r.boxes.conf.max()) if len(r.boxes) else 0.0)
    return np.array(out)
rows = {"PatchCore": k_pc}
if YOLO_EPOCHS:
    sy_ev = yolo_scores(ev)
    lat_y = time_ms(lambda: yolo.predict(str(ev[0]), imgsz=512, verbose=False))
    rows["YOLOv8n"] = kpis(y_ev, sy_ev >= YOLO_CONF) | {"latency_median_ms": lat_y["median_ms"], "latency_p95_ms": lat_y["p95_ms"],
                                                       "AUROC": 100 * roc_auc_score(y_ev, sy_ev)}
    # Fusion: eject if EITHER model flags it -> recall up, false rejects slightly up
    fused = (s_ev >= pc.threshold) | (sy_ev >= YOLO_CONF)
    rows["PatchCore OR YOLO"] = kpis(y_ev, fused) | {"latency_median_ms": lat_pc["median_ms"] + lat_y["median_ms"]}
res = pd.DataFrame(rows).T.round(1); res.to_csv(f"{OUT}/kpis.csv"); res"""),

code("""# 13) Final comparison curve + export bundle
fig, ax = plt.subplots(figsize=(6, 4.5))
plot_curve(ax, s_ev, y_ev, pc.threshold, "PatchCore (good images only)", "#1f5fbf")
if YOLO_EPOCHS: plot_curve(ax, sy_ev, y_ev, YOLO_CONF, "YOLOv8n (labelled defects)", "#d9480f")
ax.set_xlabel("False rejects (% of good products ejected)"); ax.set_ylabel("Recall (% of defects caught)")
ax.set_title(f"Held-out set: {len(ev_good)} good / {len(ev_def)} defect ({CATEGORY})"); ax.grid(alpha=.3); ax.legend(loc="lower right")
ax.set_xlim(-1, 60); ax.set_ylim(0, 101); fig.tight_layout(); fig.savefig(f"{OUT}/recall_vs_false_reject.png", dpi=200); plt.show()
shutil.make_archive("smart_qc_outputs", "zip", OUT)
try:
    from google.colab import files; files.download("smart_qc_outputs.zip")
except ImportError:
    print("bundle: smart_qc_outputs.zip  (copy qc_patchcore.pt + yolo_best.pt next to demo/demo_live.py)")"""),

md("""## Reading the results (say this to the jury)
- **Threshold is chosen on one half, KPIs reported on the other.** No peeking: the numbers are what the line would see.
- **Recall is the safety KPI, false rejects is the money KPI.** Moving along the curve trades one for the other; the ROI sheet (`roi/`) prices both.
- **PatchCore needs zero defect labels.** FADERCO has millions of good products and few photographed defects: this is why it is the main model. YOLO adds named boxes once labelled defects accumulate.
- **Latency** here is per image, batch 1. On the line, a Jetson Orin with TensorRT FP16 typically cuts it 2 to 4x [ESTIMATE: typical TensorRT FP16 vs PyTorch speed-up]."""),
]

nb = nbf.v4.new_notebook(cells=cells, metadata={
    "kernelspec": {"name": "python3", "display_name": "Python 3"},
    "accelerator": "GPU", "colab": {"provenance": [], "gpuType": "T4"}})
nbf.write(nb, HERE / "smart_qc.ipynb")
print("wrote", HERE / "smart_qc.ipynb")
