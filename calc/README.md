# Calculation templates

| File | Use |
|---|---|
| `dge_calcs.py` | Python library: energy, heat, VSD savings, PV/battery/H2 sizing, CO2 by fuel, payback, NPV, IRR, LCOE, abatement cost, sensitivity. Run it to see the desalination example. |
| `dge_calcs.ipynb` | Notebook: baseline Pareto chart, before/after, economics, tornado chart. **Uses the numbers from practice challenge 2, so do the mock first.** |
| `dge_calcs.m` | MATLAB versions of the most used formulas. |

```bash
python calc/dge_calcs.py          # needs only Python 3
pip install matplotlib jupyter    # for the notebook
```

All default factors in `FACTORS` are typical values to verify. Tag them `[ASSUMPTION]` on slides.
