"""Smart QC core: a compact PatchCore anomaly detector + KPI helpers.

Why our own PatchCore instead of anomalib: 120 lines, no version breakage
mid-hackathon, runs on CPU or GPU, trains on a folder of GOOD images only,
and we can explain every line to the jury.

PatchCore (Roth et al., CVPR 2022): pretrained CNN features of good images
form a memory bank; a test patch's anomaly score is its distance to the
nearest good patch. Image score = max patch score. Heatmap = patch scores.
"""
from __future__ import annotations

import time
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn.functional as F
import torchvision
from scipy.ndimage import gaussian_filter

IMG_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}
MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)


def list_images(folder) -> list[Path]:
    return sorted(p for p in Path(folder).rglob("*") if p.suffix.lower() in IMG_EXT)


def load_rgb(path, size: int) -> np.ndarray:
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    return cv2.resize(img, (size, size), interpolation=cv2.INTER_AREA)


class PatchCore:
    def __init__(self, size: int = 256, backbone: str = "wide_resnet50_2",
                 coreset_ratio: float = 0.1, max_bank: int = 20000,
                 device: str | None = None):
        self.size = size
        self.backbone_name = backbone
        self.coreset_ratio = coreset_ratio
        self.max_bank = max_bank  # caps memory + latency; 20k is plenty for one product
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.bank: torch.Tensor | None = None
        self.threshold: float | None = None
        self._build()

    # ---------- feature extractor ----------
    def _build(self):
        weights = "DEFAULT"
        if self.backbone_name == "wide_resnet50_2":
            net = torchvision.models.wide_resnet50_2(weights=weights)
        elif self.backbone_name == "resnet18":  # 4x faster, for CPU / edge
            net = torchvision.models.resnet18(weights=weights)
        else:
            raise ValueError(self.backbone_name)
        self.net = net.eval().to(self.device)
        self._feats = {}
        net.layer2.register_forward_hook(lambda m, i, o: self._feats.__setitem__("l2", o))
        net.layer3.register_forward_hook(lambda m, i, o: self._feats.__setitem__("l3", o))

    def _to_tensor(self, imgs_rgb: list[np.ndarray]) -> torch.Tensor:
        x = torch.from_numpy(np.stack(imgs_rgb)).permute(0, 3, 1, 2).float() / 255.0
        return ((x - MEAN) / STD).to(self.device)

    @torch.no_grad()
    def _embed(self, x: torch.Tensor) -> torch.Tensor:
        """Return patch embeddings (B, C, H, W) from layer2+layer3 with 3x3 local pooling."""
        self.net(x)
        l2, l3 = self._feats["l2"], self._feats["l3"]
        l2 = F.avg_pool2d(l2, 3, 1, 1)
        l3 = F.avg_pool2d(l3, 3, 1, 1)
        l3 = F.interpolate(l3, size=l2.shape[-2:], mode="bilinear", align_corners=False)
        return torch.cat([l2, l3], dim=1)

    # ---------- training (good images only) ----------
    @torch.no_grad()
    def fit(self, good_paths, batch: int = 16, verbose: bool = True):
        chunks = []
        for i in range(0, len(good_paths), batch):
            imgs = [load_rgb(p, self.size) for p in good_paths[i:i + batch]]
            e = self._embed(self._to_tensor(imgs))
            chunks.append(e.permute(0, 2, 3, 1).reshape(-1, e.shape[1]).half())
        feats = torch.cat(chunks)
        n_keep = min(self.max_bank, max(1000, int(len(feats) * self.coreset_ratio)))
        self.bank = self._coreset(feats.float(), n_keep).half()
        if verbose:
            print(f"memory bank: {len(feats):,} patches -> {len(self.bank):,} kept "
                  f"({self.bank.shape[1]} dims, {self.bank.numel()*2/1e6:.0f} MB)")
        return self

    @torch.no_grad()
    def _coreset(self, feats: torch.Tensor, n: int) -> torch.Tensor:
        """Greedy k-center coreset on a random projection (as in the paper)."""
        if n >= len(feats):
            return feats
        proj = torch.randn(feats.shape[1], 128, device=feats.device) / 128 ** 0.5
        z = feats @ proj
        idx = [int(torch.randint(len(z), (1,)))]
        dmin = ((z - z[idx[0]]) ** 2).sum(1)
        for _ in range(n - 1):
            nxt = int(torch.argmax(dmin))
            idx.append(nxt)
            dmin = torch.minimum(dmin, ((z - z[nxt]) ** 2).sum(1))
        return feats[idx]

    # ---------- inference ----------
    @torch.no_grad()
    def predict(self, imgs_rgb: list[np.ndarray]):
        """Return (image_scores [B], heatmaps [B, size, size]) for RGB images of any size."""
        imgs = [cv2.resize(im, (self.size, self.size)) if im.shape[0] != self.size else im
                for im in imgs_rgb]
        e = self._embed(self._to_tensor(imgs))
        b, c, h, w = e.shape
        q = e.permute(0, 2, 3, 1).reshape(-1, c).half()
        d = []
        for i in range(0, len(q), 4096):  # chunked nearest-neighbour search
            d.append(torch.cdist(q[i:i + 4096].float(), self.bank.float()).min(dim=1).values)
        patch = torch.cat(d).reshape(b, 1, h, w)
        maps = F.interpolate(patch, size=(self.size, self.size), mode="bilinear",
                             align_corners=False).squeeze(1).cpu().numpy()
        maps = np.stack([gaussian_filter(m, sigma=4) for m in maps])
        scores = maps.reshape(b, -1).max(axis=1)
        return scores, maps

    def predict_paths(self, paths, batch: int = 16):
        s, m = [], []
        for i in range(0, len(paths), batch):
            si, mi = self.predict([load_rgb(p, self.size) for p in paths[i:i + batch]])
            s.append(si); m.append(mi)
        return np.concatenate(s), np.concatenate(m)

    # ---------- save / load ----------
    def save(self, path):
        torch.save({"bank": self.bank.cpu(), "threshold": self.threshold, "size": self.size,
                    "backbone": self.backbone_name, "score_range": getattr(self, "score_range", None)},
                   path)

    @classmethod
    def load(cls, path, device=None):
        ck = torch.load(path, map_location="cpu")
        pc = cls(size=ck["size"], backbone=ck["backbone"], device=device)
        pc.bank = ck["bank"].to(pc.device)
        pc.threshold = ck["threshold"]
        pc.score_range = ck.get("score_range")
        return pc


# ---------- localisation: heatmap -> boxes ----------
def heatmap_to_boxes(heatmap: np.ndarray, thr: float, min_area: int = 30):
    mask = (heatmap >= thr).astype(np.uint8)
    n, _, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    return [tuple(int(v) for v in stats[i, :4]) for i in range(1, n) if stats[i, 4] >= min_area]


def overlay(img_rgb: np.ndarray, heatmap: np.ndarray, vmin: float, vmax: float, alpha=0.45):
    h = np.clip((heatmap - vmin) / (vmax - vmin + 1e-8), 0, 1)
    h = cv2.resize((h * 255).astype(np.uint8), img_rgb.shape[1::-1])
    color = cv2.cvtColor(cv2.applyColorMap(h, cv2.COLORMAP_JET), cv2.COLOR_BGR2RGB)
    return cv2.addWeighted(img_rgb, 1 - alpha, color, alpha, 0)


# ---------- KPIs (positive class = DEFECT / non-conform) ----------
def kpis(y_true, y_pred) -> dict:
    y_true, y_pred = np.asarray(y_true).astype(bool), np.asarray(y_pred).astype(bool)
    tp = int((y_true & y_pred).sum()); tn = int((~y_true & ~y_pred).sum())
    fp = int((~y_true & y_pred).sum()); fn = int((y_true & ~y_pred).sum())
    return {
        "accuracy_%": 100 * (tp + tn) / len(y_true),
        "recall_%": 100 * tp / max(tp + fn, 1),            # defects caught
        "false_reject_%": 100 * fp / max(fp + tn, 1),      # good products wrongly ejected
        "escaped_defects": fn, "false_rejects": fp, "TP": tp, "TN": tn,
    }


def threshold_for_recall(scores, y_true, target_recall: float = 0.99) -> float:
    """Highest threshold that still catches >= target_recall of defects."""
    s_def = np.sort(np.asarray(scores)[np.asarray(y_true).astype(bool)])
    k = int(np.floor((1 - target_recall) * len(s_def)))
    return float(s_def[k]) - 1e-9


def recall_vs_false_reject(scores, y_true, n: int = 400):
    scores, y = np.asarray(scores), np.asarray(y_true).astype(bool)
    ths = np.unique(np.quantile(scores, np.linspace(0, 1, n)))
    rec = np.array([(scores[y] >= t).mean() for t in ths]) * 100
    frr = np.array([(scores[~y] >= t).mean() for t in ths]) * 100
    return ths, rec, frr


def time_ms(fn, n: int = 30, warmup: int = 5) -> dict:
    for _ in range(warmup):
        fn()
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    t = []
    for _ in range(n):
        t0 = time.perf_counter(); fn()
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        t.append((time.perf_counter() - t0) * 1000)
    return {"median_ms": float(np.median(t)), "p95_ms": float(np.percentile(t, 95))}
