# C. Line architecture + cost / ROI

**Owner:** _(name)_ · Read `../CONTEXT.md` §4 first.

**Task:** prove the system fits a high-speed FADERCO converting line and pays back.
1. Architecture: camera position (after the wrapper, before palletising), lighting, trigger sensor, edge PC, reject actuator, link to MES/SCADA.
2. Time budget: line speed → ms available per item → compare with the latency from `demo/`.
3. CAPEX per inspection point and per line, OPEX, savings (claims, broke, labour, data), payback and NPV with `../calc/dge_calcs.py`, sensitivity on the 2–3 shakiest assumptions. All in DA, every number tagged.

**Definition of done**
- [ ] This README has the architecture diagram and the cost table.
- [ ] A script, notebook or sheet that recomputes everything from one assumptions block.
- [ ] One line for the deck: "X M DA CAPEX, Y M DA/yr savings, payback Z months" + sensitivity chart.

**Latest result:** _(fill in)_
