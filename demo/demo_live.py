"""Live Smart-QC demo: camera -> PatchCore (+ optional YOLO) -> CONFORM / NON-CONFORM -> eject signal.

Sources (--source):
  0                          laptop webcam
  http://192.168.1.50:81/stream   ESP32-CAM (CameraWebServer example, MJPEG stream)
  line.mp4                   a video file (best for a reproducible jury demo)
  folder/                    a folder of images (loops)

Eject signal (any combination):
  --serial COM5              writes b"E" to an ESP32 on USB  (esp32_ejector.ino pulses a relay/LED/servo)
  --http http://192.168.1.60/eject   GET request to an ESP32 on Wi-Fi
  (always) beep-free console log + red frame + CSV log in demo_log.csv

Keys: q quit | space pause | t/T threshold down/up (live recall vs false-reject trade-off) | s save frame

Run:  python demo/demo_live.py --model outputs/qc_patchcore.pt --source 0
"""
from __future__ import annotations

import argparse
import csv
import sys
import threading
import time
import urllib.request
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "vision"))
from qc_core import IMG_EXT, PatchCore, heatmap_to_boxes, overlay  # noqa: E402


class Ejector:
    """Fire-and-forget eject signal so the vision loop never blocks on I/O."""

    def __init__(self, serial_port=None, http_url=None, baud=115200):
        self.ser, self.url = None, http_url
        if serial_port:
            import serial  # pip install pyserial
            self.ser = serial.Serial(serial_port, baud, timeout=0)
            time.sleep(2)  # ESP32 resets when the port opens

    def fire(self, delay_ms: int = 0):
        if self.ser:
            self.ser.write(f"E{delay_ms}\n".encode())
        if self.url:
            threading.Thread(target=self._get, args=(f"{self.url}?d={delay_ms}",), daemon=True).start()

    @staticmethod
    def _get(url):
        try:
            urllib.request.urlopen(url, timeout=0.5).read()
        except Exception as e:  # demo must never crash on a Wi-Fi hiccup
            print("eject HTTP failed:", e)


def frames(source):
    p = Path(str(source))
    if p.is_dir():
        imgs = sorted(f for f in p.iterdir() if f.suffix.lower() in IMG_EXT)
        while True:
            for f in imgs:
                yield cv2.imread(str(f))
    cap = cv2.VideoCapture(int(source) if str(source).isdigit() else str(source))
    if not cap.isOpened():
        sys.exit(f"cannot open source {source}")
    while True:
        ok, f = cap.read()
        if not ok:
            if p.is_file():  # loop video files
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0); continue
            break
        yield f


def center_crop(img):
    h, w = img.shape[:2]; s = min(h, w)
    return img[(h - s) // 2:(h + s) // 2, (w - s) // 2:(w + s) // 2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="outputs/qc_patchcore.pt")
    ap.add_argument("--yolo", default=None, help="optional yolo_best.pt (adds named boxes, OR-fused)")
    ap.add_argument("--source", default="0")
    ap.add_argument("--serial", default=None)
    ap.add_argument("--http", default=None)
    ap.add_argument("--eject-delay-ms", type=int, default=0,
                    help="camera-to-ejector travel time = distance / belt speed (e.g. 0.5 m / 1 m/s = 500)")
    ap.add_argument("--every", type=int, default=1, help="inspect 1 frame in N (a real line uses a photo-cell trigger)")
    args = ap.parse_args()

    pc = PatchCore.load(args.model)
    vmin, vmax = pc.score_range or (pc.threshold * 0.5, pc.threshold * 1.5)
    thr = pc.threshold
    yolo = None
    if args.yolo:
        from ultralytics import YOLO
        yolo = YOLO(args.yolo)
    ej = Ejector(args.serial, args.http)
    log = csv.writer(open("demo_log.csv", "a", newline=""))
    n = n_bad = 0
    lat_hist = []
    paused = False
    print(f"device={pc.device} threshold={thr:.3f}  keys: q quit, space pause, t/T threshold, s save")

    for i, frame in enumerate(frames(args.source)):
        if i % args.every:
            continue
        sq = center_crop(frame)
        rgb = cv2.cvtColor(cv2.resize(sq, (pc.size, pc.size)), cv2.COLOR_BGR2RGB)

        t0 = time.perf_counter()
        score, hm = pc.predict([rgb]); score, hm = float(score[0]), hm[0]
        bad = score >= thr
        yboxes = []
        if yolo is not None:
            r = yolo.predict(sq, imgsz=512, conf=0.25, verbose=False)[0]
            yboxes = r.boxes.xyxy.cpu().numpy().astype(int).tolist()
            bad = bad or len(yboxes) > 0
        lat = (time.perf_counter() - t0) * 1000
        lat_hist = (lat_hist + [lat])[-50:]

        n += 1
        if bad:
            n_bad += 1
            ej.fire(args.eject_delay_ms)
        log.writerow([time.strftime("%H:%M:%S"), n, f"{score:.3f}", int(bad), f"{lat:.1f}"])

        # ---------- display ----------
        view = cv2.cvtColor(overlay(rgb, hm, vmin, vmax), cv2.COLOR_RGB2BGR)
        view = cv2.resize(view, (512, 512)); k = 512 / pc.size
        for x, y, w, h in heatmap_to_boxes(hm, thr):
            cv2.rectangle(view, (int(x * k), int(y * k)), (int((x + w) * k), int((y + h) * k)), (255, 255, 255), 2)
        ky = 512 / sq.shape[0]
        for x1, y1, x2, y2 in yboxes:
            cv2.rectangle(view, (int(x1 * ky), int(y1 * ky)), (int(x2 * ky), int(y2 * ky)), (0, 165, 255), 2)
        color = (0, 0, 255) if bad else (0, 170, 0)
        cv2.rectangle(view, (0, 0), (511, 511), color, 10)
        cv2.rectangle(view, (0, 0), (512, 70), (0, 0, 0), -1)
        cv2.putText(view, "NON-CONFORM -> EJECT" if bad else "CONFORM", (12, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
        cv2.putText(view, f"score {score:.2f} / thr {thr:.2f} | {np.median(lat_hist):.0f} ms | "
                          f"rejected {n_bad}/{n}", (12, 58), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.imshow("Smart QC", np.hstack([cv2.resize(sq, (512, 512)), view]))

        key = cv2.waitKey(0 if paused else 1) & 0xFF
        if key == ord("q"):
            break
        if key == ord(" "):
            paused = not paused
        if key == ord("t"):
            thr *= 0.95; print(f"threshold {thr:.3f} (more recall, more false rejects)")
        if key == ord("T"):
            thr *= 1.05; print(f"threshold {thr:.3f} (fewer false rejects, less recall)")
        if key == ord("s"):
            cv2.imwrite(f"qc_{n:05d}.jpg", view)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
