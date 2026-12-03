# Real photo labels

Hand-checked YOLO labels for the team's real photos (photos themselves are in the project files, not in git).

**batch1** (3 Dec 2026, 21 photos of embossed kitchen towel on a dark backdrop): 1 good, 10 fold, 6 hole, 4 tear.
Classes: `0 hole` (opening inside the sheet, incl. slits), `1 tear` (opening that starts at an edge), `2 fold` (crease, folded flap, crumple, dent).
A photo can hold several classes: the folder is the main defect, the `.txt` has every box. `file_map.csv` maps `pNN.jpg` to the original file name.

To use: put the photos next to their `.txt` (same folder layout) and run
```bash
python vision/synth/synth.py --input <raw> --out data/synth --n 3000 --size 640 --rot --classes hole tear fold shape --clean
```
