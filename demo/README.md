# B. Live demo, edge hardware, ejection signal

**Owner:** _(name)_ · Read `../CONTEXT.md` first.

**Task:** show the brief's 4-step pipeline live: acquisition → detection → classification → signalling.
1. Webcam or ESP32-CAM stream → model from `vision/` → on-screen verdict with boxes.
2. Non-conform → ejection signal: serial/Wi-Fi command to an ESP32 driving an LED, buzzer or servo "pusher".
3. Measure end-to-end latency (frame in → signal out) in ms on the demo laptop.

**Definition of done**
- [ ] This README has the hardware list, wiring and one command to start.
- [ ] Runs live on a real tissue pack (good vs damaged) and on a recorded video fallback.
- [ ] Latency measured and sent to `pitch/`. 30-second backup video recorded in case live fails.

**Latest result:** _(fill in)_
