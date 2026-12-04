"""Smart QC dashboard: build the dataset, size the camera for the line, pick the threshold.

    pip install streamlit opencv-python numpy pandas
    streamlit run vision/synth/dashboard.py

Tab 1 Dataset    : sliders for the generator (synth.py), one-defect playground, build + download.
Tab 2 Line+camera: line speed, web width, camera, exposure, latency -> mm/px, blur, coverage, time budget.
Tab 3 Threshold  : model scores (CSV or stand-in) -> recall, false rejects, accuracy, DA/yr.
Tab 4 ROI        : 5 sliders -> payback, net savings, 3-year net; cash flow, scenarios, payback vs threshold (roi_tab.py).
Numbers default to roi/roi_model.xlsx "Expected" column. Every default is an ASSUMPTION unless tagged.
"""
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from types import SimpleNamespace

import cv2
import numpy as np
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
import synth  # noqa: E402
import roi_tab  # noqa: E402

st.set_page_config(page_title="Smart QC dashboard", layout="wide")
st.title("Smart QC: dataset, line, threshold and ROI")
tab1, tab2, tab3, tab4 = st.tabs(["1. Dataset", "2. Line + camera", "3. Threshold + KPIs", "4. ROI"])


@st.cache_resource
def demo_raw():
    d = Path(tempfile.mkdtemp()) / "raw"
    synth.make_fake_raw(d, np.random.default_rng(0))
    return str(d)


def bgr2rgb(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def draw_boxes(img, mask):
    out = img.copy()
    for c, x0, y0, x1, y1 in synth.boxes_from_mask(mask):
        cv2.rectangle(out, (int(x0), int(y0)), (int(x1), int(y1)), (0, 0, 255), 3)
        cv2.putText(out, synth.CLASSES[c], (int(x0), max(20, int(y0) - 6)), 0, 0.9, (0, 0, 255), 2)
    return out


# ================================================================ TAB 1
with tab1:
    st.subheader("Raw photos")
    c1, c2 = st.columns([2, 1])
    with c1:
        raw = st.text_input("Folder with good/ and defects/<class>/ (leave empty = fake demo photos)", "")
        up = st.file_uploader("...or upload a .zip of that folder", type="zip")
    if up is not None:
        d = Path(tempfile.mkdtemp())
        zipfile.ZipFile(up).extractall(d)
        found = [p.parent for p in d.rglob("good") if p.is_dir()]
        raw = str(found[0]) if found else str(d)
    raw = raw or demo_raw()
    raw_p = Path(raw)
    with c2:
        n_good = len(synth.list_imgs(raw_p / "good")) if (raw_p / "good").exists() else 0
        per = {c: len(synth.list_imgs(raw_p / "defects" / c)) for c in synth.CLASSES if (raw_p / "defects" / c).exists()}
        st.metric("Good photos", n_good)
        st.write({k: v for k, v in per.items()})
        if raw_p.joinpath("test").exists():
            st.success("Separate test/ batch found: KPIs will use it.")
        elif per and min(per.values()) < 15:
            st.warning("Under 15 photos per class: the test split has only ~2-3 real defects per class. Shoot a separate test/ batch.")

    st.subheader("One-defect playground")
    p1, p2 = st.columns([1, 2])
    with p1:
        cls = st.selectbox("Defect", synth.CLASSES, index=0)
        frac = st.slider("Size (% of sheet short side)", 1.0, 30.0, 8.0, 0.5) / 100
        method = st.radio("Method", ["procedural", "transplant real defect"], horizontal=True)
        flip = st.selectbox("Orientation", list(synth.orientations(True)))
        jitter = st.checkbox("Random lighting / blur / noise", True)
        pseed = st.number_input("Seed", 0, 10_000, 1)
    with p2:
        goods = synth.list_imgs(raw_p / "good") if (raw_p / "good").exists() else []
        if goods:
            rng = np.random.default_rng(int(pseed))
            base = synth.Photo(goods[rng.integers(len(goods))], None, 1024)
            img, sheet = base.img.copy(), base.sheet.copy()
            size = frac * synth.short_side(sheet)
            m = None
            donors = synth.list_imgs(raw_p / "defects" / cls) if (raw_p / "defects" / cls).exists() else []
            if method.startswith("transplant") and cls != "shape" and donors:
                d = synth.Photo(donors[rng.integers(len(donors))], cls, 1024)
                m = synth.transplant(img, sheet, d.img, (d.mask > 0).astype(np.uint8) * 255, size, rng)
            if m is None:
                m = synth.draw_shape(img, sheet, frac, rng) if cls == "shape" else synth.DRAW[cls](img, sheet, size, rng)
            mask = (m > 0).astype(np.uint8) * (synth.CLASSES.index(cls) + 1)
            img, mask = np.ascontiguousarray(synth.orientations(True)[flip](img)), np.ascontiguousarray(synth.orientations(True)[flip](mask))
            if jitter:
                img = synth.photometric(img, rng)
            a, b = st.columns(2)
            a.image(bgr2rgb(img), caption="What the model sees", width="stretch")
            b.image(bgr2rgb(draw_boxes(img, mask)), caption="Label (YOLO box)", width="stretch")
        else:
            st.info("No good/ photos found.")

    st.subheader("Build the dataset")
    g1, g2, g3 = st.columns(3)
    with g1:
        n = st.slider("Synthetic train images", 0, 30000, 800, 100)
        seed = st.number_input("Dataset seed", 0, 10_000, 42)
        size_px = st.select_slider("Image max side (px)", [512, 640, 768, 1024, 1280, 1600], 1024)
    with g2:
        classes = st.multiselect("Classes", synth.CLASSES, synth.CLASSES)
        sevs = st.multiselect("Severities", list(synth.SEVERITY), list(synth.SEVERITY))
        good_frac = st.slider("Defect-free share (fights false rejects)", 0.0, 0.8, 0.3, 0.05)
    with g3:
        tr_frac = st.slider("Real-defect transplant share (rest procedural)", 0.0, 1.0, 0.6, 0.05)
        tr, va = st.slider("Split train / val / test (by physical photo)", 0.0, 1.0, (0.6, 0.8), 0.05)
        geo = st.checkbox("Camera tilt / zoom / perspective on synthetic images", True)
        rot = st.checkbox("Add 90° rotations (8 orientations per photo instead of 4)", True)
        test_flips = st.checkbox("Also flip test photos (inflates the count, not recommended)", False)
    out_dir = st.text_input("Output folder", str(Path(tempfile.gettempdir()) / "smartqc_synth"))
    if st.button("Build dataset", type="primary", disabled=not classes or not sevs):
        args = SimpleNamespace(input=raw, out=out_dir, n=n, seed=int(seed), size=size_px, split=[tr, va - tr, 1 - va],
                               classes=classes, severities=sevs, good_frac=good_frac, transplant_frac=tr_frac,
                               test_flips=test_flips, rot=rot, geo=geo, clean=True)
        with st.spinner("Generating..."):
            counts = synth.generate(args)
        st.success(f"Done: {out_dir}")
        st.dataframe(pd.DataFrame(counts).fillna(0).astype(int))
        if (Path(out_dir) / "stats.txt").exists():
            st.code((Path(out_dir) / "stats.txt").read_text(), language=None)
        o = Path(out_dir)
        if (o / "preview.jpg").exists():
            st.image(bgr2rgb(cv2.imread(str(o / "preview.jpg"))), caption="12 random train images with labels")
        lc = sorted((o / "label_check").glob("*.jpg"))
        if lc:
            with st.expander(f"Auto-labels on your real photos ({len(lc)}): check them"):
                cols = st.columns(4)
                for i, f in enumerate(lc):
                    cols[i % 4].image(bgr2rgb(cv2.imread(str(f))), caption=f.name, width="stretch")
        shutil.make_archive(str(o), "zip", o)
        st.download_button("Download dataset (.zip, upload to Colab)", open(str(o) + ".zip", "rb"), "smartqc_synth.zip")

# ================================================================ TAB 2
with tab2:
    demo_vid = Path(__file__).parent / "media" / "scroll_demo.mp4"
    if demo_vid.exists():
        v1, v2 = st.columns([3, 2])
        v1.video(str(demo_vid), loop=True, autoplay=True, muted=True)
        v2.markdown("**The line in action** (simulation)\n\n"
                    "The web scrolls under the line-scan camera. Each defect gets a box and a score, "
                    "and its roll lane (red column) goes into the reject queue. After the log saw, only that roll is ejected, "
                    "not the whole log.\n\nSynthetic tissue, demo scale, not FADERCO data.")
        st.divider()
    st.caption("Defaults: roi_model.xlsx Expected column + assumptions. Ask the coach for the real line speed.")
    l1, l2, l3 = st.columns(3)
    with l1:
        st.markdown("**Line**")
        web = st.slider("Web speed at the rewinder (m/min) [ASSUMPTION]", 100, 1000, 500, 25)
        width = st.slider("Web width (m) [ASSUMPTION: 24 rolls × ~108 mm]", 0.5, 3.5, 2.6, 0.1)
        logs_min = st.slider("Logs per minute [ROI: 20]", 5, 40, 20)
        rolls_log = st.slider("Rolls per log [ROI: 24]", 4, 40, 24)
    with l2:
        st.markdown("**Camera**")
        px_x = st.select_slider("Pixels across the web", [1280, 1920, 2448, 4096, 8192, 16384], 2448)
        px_y = st.select_slider("Pixels along the web", [1024, 1200, 2048, 3000], 2048)
        n_cam = st.slider("Cameras across the web (per face)", 1, 6, 1)
        fps = st.slider("Camera frame rate (fps) [ASSUMPTION ~24 for 5 MP GigE]", 1, 200, 24)
        exp_us = st.slider("Exposure (µs)", 10, 5000, 100, 10)
        min_px = st.slider("Pixels a defect needs to be seen", 2, 10, 3)
    with l3:
        st.markdown("**Compute**")
        lat = st.slider("Model latency per image (ms) [measure on the GTX 1650]", 1, 500, 15)
        faces = st.radio("Faces inspected", [1, 2], index=1, horizontal=True)

    v = web / 60  # m/s
    mm_px = width * 1000 / (px_x * n_cam)
    smallest = mm_px * min_px
    blur_px = v * exp_us * 1e-6 * 1000 / mm_px
    frame_len = px_y * mm_px / 1000  # m along the web
    fps_need = v / frame_len
    coverage = min(1.0, fps / fps_need)
    imgs_s = fps_need * n_cam * faces
    gpu_load = imgs_s * lat / 1000
    budget_log = 60000 / logs_min

    k = st.columns(4)
    k[0].metric("Resolution", f"{mm_px:.2f} mm/px")
    k[1].metric("Smallest visible defect", f"{smallest:.1f} mm")
    k[2].metric("Motion blur", f"{blur_px:.1f} px", "OK" if blur_px <= 1 else "too blurry", delta_color="normal" if blur_px <= 1 else "inverse")
    k[3].metric("Web coverage", f"{coverage * 100:.0f} %", f"needs {fps_need:.1f} fps", delta_color="off")
    k = st.columns(4)
    k[0].metric("Images to process", f"{imgs_s:.1f} /s")
    k[1].metric("GPU load", f"{gpu_load * 100:.0f} %", "OK" if gpu_load < 0.7 else "over budget", delta_color="normal" if gpu_load < 0.7 else "inverse")
    k[2].metric("Time budget per log", f"{budget_log:,.0f} ms")
    k[3].metric("Time budget per image", f"{1000 / max(imgs_s, 1e-6):,.0f} ms")
    st.progress(min(1.0, gpu_load), text=f"Model uses {gpu_load * 100:.0f}% of real time (keep under 70%)")
    tips = []
    if blur_px > 1:
        tips.append(f"Blur: cut the exposure to {mm_px / v * 1e3:.0f} µs or less. That needs a strobed LED bar, not the ring light.")
    if coverage < 1:
        tips.append(f"Coverage {coverage * 100:.0f}%: raise fps to {fps_need:.1f}, or use a line-scan camera.")
    if gpu_load >= 0.7:
        tips.append("GPU over 70%: smaller model (YOLOv8n), smaller images, TensorRT, or a second PC.")
    if smallest > 3:
        tips.append(f"Defects under {smallest:.1f} mm are invisible: add cameras across the web or use a line-scan camera.")
    for t in tips:
        st.warning(t)
    if not tips:
        st.success("This setup sees, keeps up and stays sharp.")
    st.caption("Formulas: mm/px = width / pixels across; blur = speed × exposure / mm per px; "
               "frames needed = speed / frame length; GPU load = images/s × latency.")

# ================================================================ TAB 3
with tab3:
    st.caption("Upload the model's test scores (CSV with columns label [0 good / 1 defect], score), or use a stand-in.")
    up = st.file_uploader("scores.csv", type="csv", key="scores")
    s1, s2 = st.columns([1, 2])
    with s1:
        scores_src = "uploaded scores.csv" if up is not None else "stand-in scores"
        if up is not None:
            df = pd.read_csv(up)
            y, sc = df["label"].to_numpy().astype(int), df["score"].to_numpy().astype(float)
            st.success(f"{len(y)} test images, {y.sum()} defects")
        else:
            st.info("Stand-in scores (not a real model)")
            sep = st.slider("How well the model separates good / defect (d')", 0.5, 6.0, 3.0, 0.1)
            n_def = st.slider("Defects in the test set", 10, 500, 60)
            n_ok = st.slider("Good sheets in the test set", 10, 5000, 600)
            r = np.random.default_rng(0)
            sc = np.r_[r.normal(0, 1, n_ok), r.normal(sep, 1, n_def)]
            y = np.r_[np.zeros(n_ok, int), np.ones(n_def, int)]
        lo, hi = float(sc.min()), float(sc.max())
        thr = st.slider("Decision threshold (score ≥ threshold → reject)", lo, hi, float(np.quantile(sc[y == 0], 0.99)), (hi - lo) / 200)

    pred = sc >= thr
    tp, fn = int((pred & (y == 1)).sum()), int((~pred & (y == 1)).sum())
    fp, tn = int((pred & (y == 0)).sum()), int((~pred & (y == 0)).sum())
    recall = tp / max(tp + fn, 1)
    frr = fp / max(fp + tn, 1)
    acc = (tp + tn) / len(y)
    prec = tp / max(tp + fp, 1)
    rec_lo = 1 - 3 / (tp + fn) if fn == 0 else None  # rule of three

    with s2:
        k = st.columns(4)
        k[0].metric("Recall (defects caught)", f"{recall * 100:.1f} %", f"≥ {rec_lo * 100:.0f}% at 95% conf." if rec_lo else None, delta_color="off")
        k[1].metric("False reject rate", f"{frr * 100:.2f} %")
        k[2].metric("Accuracy", f"{acc * 100:.1f} %")
        k[3].metric("Precision", f"{prec * 100:.1f} %")
        st.table(pd.DataFrame({"AI: reject": [tp, fp], "AI: pass": [fn, tn]}, index=["Really defective", "Really good"]))
        ts = np.unique(np.quantile(sc, np.linspace(0, 1, 200)))
        curve = pd.DataFrame({
            "false reject %": [((sc >= t) & (y == 0)).sum() / max((y == 0).sum(), 1) * 100 for t in ts],
            "recall %": [((sc >= t) & (y == 1)).sum() / max((y == 1).sum(), 1) * 100 for t in ts],
        })
        st.markdown("**Recall vs false rejects (every threshold).** Our point: "
                    f"recall {recall * 100:.1f}%, false rejects {frr * 100:.2f}%")
        st.line_chart(curve[curve["false reject %"] <= 20], x="false reject %", y="recall %", height=260)

    st.subheader("What this threshold means for one line in a year")
    e1, e2, e3 = st.columns(3)
    with e1:
        hours = st.slider("Running hours per year [ROI: 4,500]", 1000, 8000, 4500, 100)
        lm = st.slider("Logs per minute [ROI: 20]", 5, 40, 20, key="lm3")
    with e2:
        p_def = st.slider("Share of logs with a defect (%) [ROI: 0.3]", 0.05, 2.0, 0.3, 0.05) / 100
        r_man = st.slider("Recall of today's manual check (%) [ROI: 70]", 30, 95, 70) / 100
    with e3:
        fr_cost = st.number_input("Cost per false reject (DA) [ESTIMATE: 2 rolls × 18.5 DA]", 0, 10_000, 37)
        esc_cost = st.number_input("Cost per escaped defective log (DA) [ESTIMATE: complaints / escapes]", 0, 100_000, 378)
        recheck = st.slider("False rejects put back by the operator (%) [ROI: 80]", 0, 100, 80) / 100
    logs = lm * 60 * hours
    defects = logs * p_def
    esc_today, esc_ai = defects * (1 - r_man), defects * (1 - recall)
    fr_year = (logs - defects) * frr
    gain = (esc_today - esc_ai) * esc_cost
    loss = fr_year * (1 - recheck) * fr_cost
    k = st.columns(4)
    k[0].metric("Escapes per year", f"{esc_ai:,.0f}", f"{esc_ai - esc_today:,.0f} vs today", delta_color="inverse")
    k[1].metric("False rejects per year", f"{fr_year:,.0f}", f"{fr_year / hours:,.1f} per hour", delta_color="off")
    k[2].metric("Escape savings", f"{gain / 1e6:,.2f} M DA/yr")
    k[3].metric("False-reject cost", f"{loss / 1e6:,.2f} M DA/yr")
    st.caption("Partial view (escapes and false rejects only). The full ROI (drift waste, OPEX, CAPEX, payback) is roi/roi_model.xlsx. "
               "Escape cost = Essity complaint rate 2.6/kt × avg claim 54.5k DA ÷ escapes today [ESTIMATE].")

# ================================================================ TAB 4
with tab4:
    roi_tab.render(y, sc, thr, scores_src)
