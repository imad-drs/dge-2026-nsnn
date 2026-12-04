"""Build a separate synthetic TEST set that the trained model has (as far as possible) never seen.

    python vision/synth/make_testset.py --input <raw> --out data/synth_test --n 600 --seed 2026

Leakage rules (vs the training set made by synth.py with --seed 42 and the same --split):
  - the photo split is rebuilt exactly as synth.py did it, so we know which photos were train / val / test;
  - canvases and defect donors come ONLY from the val photos (never trained on);
  - the real test photos are left out completely (they stay the untouched real test);
  - negatives are fresh clean crops of the val photos; a capped share (--train-sheet-frac) are crops of
    the one clean sheet, which WAS in train (flagged in manifest.csv as source_split=train);
  - new seed, so new placements, sizes, angles and lighting.
Still synthetic and built from the same 21 photos: it measures generalisation to new compositions,
not to new paper, light or camera.
"""
import argparse
import csv
from pathlib import Path

import cv2
import numpy as np

import synth as S


def rebuild_split(raw, size, seed, split):
    rng = np.random.default_rng(seed)
    good, defects = S.load_set(raw, size)
    for c in defects:
        defects[c] = [p for p in defects[c] if p.mask.any()]
    pools = {s: [] for s in ("train", "val", "test")}
    for key, items in [("good", good)] + list(defects.items()):
        tr, va, te = S.split_list(items, rng, tuple(split))
        pools["train"] += tr
        pools["val"] += va
        pools["test"] += te
    return pools


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", default="data/synth_test")
    ap.add_argument("--n", type=int, default=600)
    ap.add_argument("--seed", type=int, default=2026, help="must differ from the training seed")
    ap.add_argument("--train-seed", type=int, default=42, help="seed used for the training set (to rebuild its split)")
    ap.add_argument("--split", type=float, nargs=3, default=[0.6, 0.2, 0.2])
    ap.add_argument("--size", type=int, default=640)
    ap.add_argument("--neg-frac", type=float, default=0.45, help="share of defect-free images (to measure false rejects)")
    ap.add_argument("--train-sheet-frac", type=float, default=0.4, help="max share of negatives cut from the train clean sheet")
    ap.add_argument("--classes", nargs="+", default=["hole", "tear", "fold"])
    ap.add_argument("--canvas-split", choices=["val", "train", "heldout"], default="val",
                    help="val = strict (unseen photos); train = same-paper test (new compositions of the training photos); "
                         "heldout = canvases, donors and negatives only from <input>/test (photos synth.py never trains on)")
    ap.add_argument("--severities", nargs="+", default=list(S.SEVERITY), help="e.g. medium large = clearly visible defects only")
    ap.add_argument("--min-vis", type=float, default=12, help="drop invisible synthetic defects (same rule as synth.py)")
    args = ap.parse_args()
    assert args.seed != args.train_seed, "use a different seed from the training set"
    if args.canvas_split == "train":
        args.train_sheet_frac = 1.0  # all negatives from the training paper too

    held_good = []
    if args.canvas_split == "heldout":
        # whole real photos kept out of training (synth.py puts <input>/test in the test split only, no flips)
        tg, td = S.load_set(Path(args.input) / "test", args.size)
        held = [p for v in td.values() for p in v if p.mask.any()]
        held_good, train_good = tg, []
        print("held-out photos (canvases + donors):", sorted(p.path.name for p in held))
        print("held-out clean sheets (negatives):", sorted(p.path.name for p in held_good))
    else:
        pools = rebuild_split(Path(args.input), args.size, args.train_seed, args.split)
        # val (default): photos the model never trained on. train: same photos as training ("same paper")
        # but NEW defects, placements, crops and lighting; no training image is reused.
        held = [p for p in pools[args.canvas_split] if p.cls is not None] or pools[args.canvas_split]
        train_good = [p for p in pools["train"] if p.cls is None]
        print("train photos:", sorted(p.path.name for p in pools["train"]))
        print(f"{args.canvas_split} photos (canvases + donors):", sorted(p.path.name for p in held))
        print("real test photos (left out):", sorted(p.path.name for p in pools["test"]))

    rng = np.random.default_rng(args.seed)
    out = Path(args.out)
    W = S.Writer(out)
    ORI = S.orientations(True)

    def crop_from(photos):
        for _ in range(50):
            c = S.Crop(photos[rng.integers(len(photos))], rng)
            if c.ok:
                return c
        return None

    # 1. the held real photos themselves, 8 orientations, new lighting
    for p in held + held_good:
        for k, f in ORI.items():
            img, m = np.ascontiguousarray(f(p.img)), np.ascontiguousarray(f(p.mask))
            W.save("test", S.photometric(img, rng), m, method=f"real_{args.canvas_split}_photo", source=p.path.name,
                   cls=p.cls or "good", severity="", transform=k)

    classes = [c for c in args.classes if c in S.CLASSES and c != "shape"]
    n_left = max(0, args.n - W.count)
    for i in range(n_left):
        neg = rng.random() < args.neg_frac
        if neg and args.canvas_split == "heldout":
            if held_good and rng.random() < 0.5:  # a whole held-out clean sheet
                base, method = held_good[rng.integers(len(held_good))], "full_sheet"
            else:  # defect-free crop of any held-out photo
                base, method = crop_from(held_good + held), "clean_crop"
            if base is None:
                continue
            img, mask = base.img.copy(), base.mask.copy()
            src_split, cls_tag, sev = "heldout", "good", ""
        elif neg:
            from_train = bool(train_good) and rng.random() < args.train_sheet_frac
            if from_train and rng.random() < 0.5:  # the whole clean sheet (only full-sheet negative we have)
                base = train_good[rng.integers(len(train_good))]
                method = "full_sheet"
            else:
                base = crop_from(train_good if from_train else held)
                method = "clean_crop"
            if base is None:
                continue
            img, mask = base.img.copy(), base.mask.copy()
            src_split, cls_tag, sev = ("train" if from_train else "val"), "good", ""
        else:
            u = rng.random()
            if held_good and u < 0.35:  # a whole held-out clean sheet gets synthetic defects
                base = held_good[rng.integers(len(held_good))]
                img, sheet, mask, method = base.img.copy(), base.sheet.copy(), base.mask.copy(), "on_clean_sheet"
            elif u < 0.65 if held_good else u < 0.5:
                base = held[rng.integers(len(held))]  # held photo: its real defects stay labelled
                img, sheet, mask, method = base.img.copy(), base.sheet.copy(), base.mask.copy(), "on_" + args.canvas_split + "_photo"
            else:
                base = crop_from(held_good + held)
                if base is None:
                    continue
                img, sheet, mask, method = base.img.copy(), base.sheet.copy(), base.mask.copy(), "on_clean_crop"
            src_split = "heldout" if args.canvas_split == "heldout" else "val"
            want, added = (2 if rng.random() < 0.2 else 1), 0
            for _ in range(want * 4):  # retry until the defect is visible (same rule as training)
                if added >= want:
                    break
                before = img.copy()
                c = classes[rng.integers(len(classes))]
                sev = args.severities[rng.integers(len(args.severities))]
                if c == "fold" and sev == "small":  # invisible on embossed paper
                    sev = "medium"
                size = rng.uniform(*S.SEVERITY[sev]) * S.short_side(sheet)
                cid = S.CLASSES.index(c) + 1
                donors = [p for p in held if (p.cut == cid).any()]
                m = None
                if donors and rng.random() < 0.4:
                    d = donors[rng.integers(len(donors))]
                    n_c, lab = cv2.connectedComponents((d.cut == cid).astype(np.uint8))
                    one = (lab == rng.integers(1, n_c)).astype(np.uint8) * 255
                    if c == "fold":
                        one &= cv2.erode(d.sheet, np.ones((S.odd(S.short_side(d.sheet) * 0.04),) * 2, np.uint8))
                    if one.any():
                        m = S.transplant(img, sheet, d.img, one, size, rng, free=(c != "fold"))
                tag = "transplant" if m is not None else "procedural"
                if m is None:
                    m = S.DRAW[c](img, sheet, size, rng)
                if S.visibility(before, img, m) < args.min_vis:
                    img[:] = before
                    continue
                mask[(m > 0) & (mask == 0)] = cid
                added += 1
                method += "+" + tag
            cls_tag = "+".join(sorted({S.CLASSES[v - 1] for v in np.unique(mask) if v}))
        k = list(ORI)[rng.integers(len(ORI))]
        img, mask = np.ascontiguousarray(ORI[k](img)), np.ascontiguousarray(ORI[k](mask))
        img, mask = S.geometric(img, mask, rng)
        W.save("test", S.photometric(img, rng), mask, method=method, source=f"{base.path.name}({src_split})",
               cls=cls_tag, severity=sev, transform=k)

    W.finish()
    names = "\n".join(f"  {i}: {c}" for i, c in enumerate(S.CLASSES))
    (out / "data.yaml").write_text(  # same class ids as the training set; every split points at the test images
        f"# separate synthetic test set (seed {args.seed}); run: yolo detect val ... split=test\n"
        f"train: images/test\nval: images/test\ntest: images/test\nnames:\n{names}\n")
    S.dataset_stats(out)
    rows = list(csv.DictReader(open(out / "manifest.csv")))
    neg = sum(r["n_boxes"] == "0" for r in rows)
    leak = sum("(train)" in r["source"] for r in rows)
    print(f"{len(rows)} images, {neg} defect-free ({neg / len(rows):.0%}), {leak} cut from the train clean sheet")
    # preview of 12 test images with labels
    files = sorted((out / "images" / "test").glob("*.jpg"))
    pick = [files[j] for j in np.random.default_rng(0).permutation(len(files))[:12]]
    tiles = []
    for f in pick:
        im = cv2.imread(str(f))
        h, w = im.shape[:2]
        for line in (out / "labels" / "test" / f"{f.stem}.txt").read_text().split("\n"):
            q = line.split()
            if len(q) == 5:
                c, xc, yc, bw, bh = int(q[0]), *map(float, q[1:])
                cv2.rectangle(im, (int((xc - bw / 2) * w), int((yc - bh / 2) * h)), (int((xc + bw / 2) * w), int((yc + bh / 2) * h)), (0, 0, 255), 2)
                cv2.putText(im, S.CLASSES[c], (int((xc - bw / 2) * w), max(16, int((yc - bh / 2) * h) - 4)), 0, 0.6, (0, 0, 255), 2)
        tiles.append(cv2.resize(im, (400, 300)))
    while len(tiles) % 4:
        tiles.append(np.zeros((300, 400, 3), np.uint8))
    cv2.imwrite(str(out / "preview.jpg"), np.vstack([np.hstack(tiles[j:j + 4]) for j in range(0, len(tiles), 4)]))


if __name__ == "__main__":
    main()
