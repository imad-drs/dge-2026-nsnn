# Prior work: computer-vision QC of paper / tissue products

Research only, 3 Dec 2026. Every row below was opened and read; numbers are quoted from the source. "n/s" = not stated in the source.

## Bottom line

1. **No peer-reviewed paper or thesis does exactly our project** (CV QC of finished tissue rolls/packs on a converting line). The industry does it with commercial systems (ISRA, Procemex/ANDRITZ, Elementary), which publish defect lists and savings but no accuracy/recall numbers.
2. **Closest academic match:** Tampere University + Procemex (2024), unsupervised anomaly detection on a running paper web, trained on normal images only. That's the same approach as our PatchCore plan.
3. **Benchmarks to cite:** YOLOv8n on paper products gives 94% recall at 100 FPS (≈10 ms/image). Anomaly detection on a paper web gives a 0.09% false-positive rate with a 2.85% miss rate on the good camera.
4. **ROI anchors:** tissue mill savings of "up to €500,000/yr" per paper machine (ISRA, vendor claim), and web inspection paybacks under 6 months (Papertech, TAPPI 2011).

## A. Academic papers

| # | Source | Year | Inspected | Method | Data | Results | Speed | Cost/ROI |
|---|---|---|---|---|---|---|---|---|
| A1 | Dini, Rahtu (Tampere Univ.), Mettänen (Procemex), *Anomaly Detection and Localization for Images of Running Paper Web*, VISAPP 2024. [link](https://scitepress.org/publishedPapers/2024/124062/pdf/index.html) | 2024 | Running paper web, cameras on both sides | **Unsupervised**: convolutional autoencoder (SSIM + L1) + edge attention, trained on normal images only; YOLO only to crop the web | Train ≈11k normal; test 2,418 normal + 54 anomalies | Back camera: Acc 99.91%, **FPR 0.09%, FNR 2.85%**. Front camera: FNR 47.4% (fails) | Camera 50–100 FPS; model n/s | n/s |
| A2 | Zhang et al. (Beijing Inst. of Graphic Communication), *Printing Defects on Wood-Derived Paper Products, Improved YOLOv8n*, Forests 16(12):1818. [link](https://www.mdpi.com/1999-4907/16/12/1818) | 2025 | Roll-to-roll printed paper adhesive media | YOLOv8n + SE attention + EIoU loss (supervised boxes) | 1,200 images → 4,500 after augmentation, 3 classes (missing print, spots, cracks) | **P 95.1%, R 94.3%, mAP@0.5 94.1%** (baseline YOLOv8n R 94.2%) | **100.2 FPS** end-to-end, RTX 4070 | n/s |
| A3 | Wang, Zhang, Chen (Qingdao Univ. of Tech.), *DLA-FCOS anchor-free defect detection*, Sci. Reports 14:10886. [link](https://www.nature.com/articles/s41598-024-61324-8.pdf) | 2024 | Cut tobacco on packets (mould, foreign paper/rope/metal) | Anchor-free FCOS detector + attention | 4,118 images, 2 classes | mAP 96.8% | 20.7 FPS, RTX 3090 | n/s |
| A4 | Mamatha et al. (India/Iraq/UTS), *Deep Learning for Automated Product Defect Detection*, Passer J. 8(1). [link](https://opus.lib.uts.edu.au/bitstream/10453/197318/2/10.24271_psr.2025.478006.1734.pdf) | 2026 | PCB, PVC, **fabric** (spot, hole, crease, loose thread) | YOLOv5 + ECA attention | n/s | Fabric: acc 89%, recall 86% | 10–15 ms/image, RTX 3090; edge tests on Jetson | "≈40% cost saving vs manual" (no calculation) |
| A5 | AbdullahImran, *Paper-Defect-Detection* (Hugging Face, student project). [link](https://huggingface.co/AbdullahImran/Paper-Defect-Detection) | n/s | Paper surface | HOG/Gabor features + SVM/LogReg + CNN ensemble | n/s | Test acc 81%, F1 0.80 (train 99% → overfits) | n/s | n/s |

## B. Theses (Algeria / France)

None of the theses found is on paper or tissue. They're useful only as proof that local labs do vision QC, and as method references.

| # | Source | Year | Inspected | Method | Result |
|---|---|---|---|---|---|
| B1 | Mentouri Z., PhD, Univ. 8 Mai 1945 Guelma. [link](https://dspace.univ-guelma.dz/jspui/bitstream/123456789/6220/1/These%20mentouri%202018.pdf) | 2018 | Hot-rolled steel surface (scale, scratch, crazing…) | BSIF descriptors + SVM/k-NN, real-time section | Numbers not in readable part |
| B2 | Benketira & Berdji, Master, Univ. Mostaganem. [link](https://e-biblio.univ-mosta.dz/bitstreams/630c6f10-01fb-4ae2-b2e0-35ede0a6241c/download) | 2026 | Steel plates (NEU-CLS, 1,800 images) | LBP + Gabor + SVM (classical) | Acc 98.33% |
| B3 | Beghdad R., Master, Univ. Blida. [link](https://di.univ-blida.dz/jspui/bitstream/123456789/24880/1/M%c3%a9moire2023%2004-07-2023%20%281%29%20%282%29.pdf) | 2023 | Weld radiographs | CNNs (LeNet, AlexNet, VGG19, EfficientNet) | n/s in readable part |
| B4 | Voiry M., PhD, Univ. Paris XII. [link](https://theses.fr/2008PEST0077.pdf) | ≈2008 | Optical parts | Neural networks (pre-deep-learning) | n/s |

## C. Industrial cases (tissue)

| # | Source | Inspected | Technology | Performance | Cost / ROI |
|---|---|---|---|---|---|
| C1 | ISRA VISION, Papeterie Le Bourray case (France). [link](https://www.isravision.com/en-en/company/newsroom/product-news/papeterie-le-bourray) | 100% of tissue sheets on 3 tissue machines; holes, stains | WIS web inspection + web break monitoring, high-speed cameras | Line **>3,000 m/min**; web breaks cut "up to 50%" | "could go up to **€500,000 annually** for some paper machines" (vendor claim, not measured by the mill) |
| C2 | ISRA VISION tissue page + 2025 brochure. [page](https://www.isravision.com/en-en/industries/paper-board-tissue-production/tissue-web-inspection-solutions) · [pdf](https://www.isravision.com/content/dam/brands/isravision/markets/tissue/documents/mvs-pa-br-tissue-en-2025-11-web.pdf.coredownload.pdf) | Tissue machine → converting | Imaging + classification | n/s | "higher ROI", no figure |
| C3 | ANDRITZ Procemex, tissue. [link](https://www.andritz.com/pulp-and-paper-en/pulp-production/automation-and-digitalization-pulp-en/andritz-intelligent-instruments-smart-series-portfolio/procemex-vision-systems/tissue) | Tissue machine **and converting line** | Smart cameras + LED strobe; "traditional and neural network classification"; TAPPI/ISO dirt count | n/s | n/s |
| C4 | Elementary, "Premium Tissue Brand" case (replaced a Cognex system). [link](https://elementaryml.com/success-stories/case-study-automated-inspection-packaging) | **Finished tissue rolls and packs**, holes in clear plastic wrap | Multi-camera AI + auto reject + operator alerts | n/s | "**increased yield by 27%** overnight" |
| C5 | Hilden (Papertech), *Improving papermaking efficiency with web inspection cameras*, TAPPI PaperCon 2011. [link](https://www.tappi.org/content/events/11papercon/documents/249.599.pdf) | Paper, board, tissue machines, converting | GigE cameras, web inspection + monitoring | Tissue machines: ">20 breaks/day", seen with 4–6 cameras | Paybacks **<6 months** (pulp example: >$500k/yr saved), <3 months, <2.2 months |
| C6 | KEYENCE, AI inspection ROI blog. [link](https://www.keyence.com/blog/ai-inspection-roi-payback-period-machine-vision.jsp) | Generic | — | — | "payback within a year or two" is typical (generic) |

Couldn't be read (access blocked): Tampere thesis (trepo.tuni.fi raunio.pdf), Lorraine HAL thesis tel-02132788, US patent 11051991 (absorbent articles on a converting line), PMC11154475 (corrugated board CNN).

## What this means for us

**Method to copy:** do both, in two stages.
- **Stage 1, anomaly detection** (PatchCore or an autoencoder) trained on good products only, like A1. It needs no defect images, which we don't have, and it gives heatmaps for localisation. A1 also shows the trap: 47% misses on a poorly lit camera, so **lighting decides recall**. That's a point for our ring light and sensor design.
- **Stage 2, YOLOv8n** once defect images exist, like A2. Its ≈10 ms/image on a mid-range GPU fits a line budget easily, and it gives boxes and classes for the operator.

**Benchmarks we can cite in the pitch** (with source on the slide):
- Recall 94.3%, precision 95.1%, 100 FPS for YOLOv8n on paper products [SOURCE: A2].
- False-positive rate 0.09%, miss rate 2.85% for unsupervised detection on a paper web [SOURCE: A1].
- Industry tissue lines run at >3,000 m/min [SOURCE: C1]. That's the machine, not the converting line, but it tells the jury why latency in ms matters.
- €500k/yr savings per paper machine (vendor claim) [SOURCE: C1], +27% yield on a tissue packing line [SOURCE: C4], and <6 months web inspection payback [SOURCE: C5]. Present these as industry claims, not as our numbers.

**Typical tissue defects** (from C1–C5 and A1): holes (large and pinholes), edge cracks and tears, spots, dirt and stains, slime and sticky deposits, repeating marks from worn blade/felt/wire, wrinkles and creases, and on the finished product, packaging holes in the plastic wrap, bad sealing and wrong count. Our demo classes should be **hole, tear/edge crack, stain/spot, wrinkle**, plus **packaging defect** if we film packs.

**Gap we fill (pitch angle):** commercial systems inspect the web on the tissue machine. Published work on the *finished, converted product* (rolls, packs) is almost nonexistent. A low-cost converting-line station is a real gap, and that's exactly FADERCO's ask.
