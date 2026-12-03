"""Smart QC: first-cut cost / ROI model per production line, in Algerian dinars (DA).

Run:  python roi/roi.py          -> prints the result + sensitivity, writes roi/roi_model.xlsx (live formulas)
Every input is tagged [SOURCE] / [ASSUMPTION] / [ESTIMATE]. Replace assumptions with FADERCO numbers
as soon as the coach gives them (line speed, defect rate, pack value, complaint cost).
"""
from pathlib import Path

# name: (value, unit, tag)
INPUTS = {
    # --- line ---
    "line_speed":        (120,     "products/min", "[ASSUMPTION] tissue pack line; diaper lines run 600-1200/min"),
    "hours_per_year":    (7920,    "h/yr",         "[ASSUMPTION] 3x8h shifts, 330 days"),
    "oee":               (0.80,    "-",            "[ASSUMPTION] typical converting-line OEE"),
    "defect_rate":       (0.004,   "-",            "[ASSUMPTION] 0.4% of products defective before inspection"),
    "product_value":     (200,     "DA/product",   "[ASSUMPTION] ex-factory value of one pack"),
    # --- today: manual inspection ---
    "manual_recall":     (0.75,    "-",            "[ASSUMPTION] human visual inspection catches 70-85% at speed"),
    "inspectors_saved":  (2,       "people",       "[ASSUMPTION] 3 shifts x 1 inspector -> keep 1 supervisor for several lines"),
    "inspector_cost":    (1_150_000, "DA/yr/person", "[ESTIMATE] 70k DA/month gross x 1.35 employer charges x 12"),
    # --- AI system performance (from the notebook KPIs) ---
    "ai_recall":         (0.98,    "-",            "[SOURCE: notebook held-out KPI] update after training"),
    "ai_false_reject":   (0.005,   "-",            "[SOURCE: notebook held-out KPI] update after training"),
    # --- cost of errors ---
    "escape_cost":       (400,     "DA/defect",    "[ASSUMPTION] blended: return/discount on most, complaint + retailer penalty on a few (2x pack value)"),
    "false_reject_cost": (30,      "DA/product",   "[ASSUMPTION] rejected packs go to a manual re-check lane (~15 s operator) not to scrap; scrap = product_value"),
    # --- CAPEX per line (EUR, imported) ---
    "eur_to_da":         (152,     "DA/EUR",       "[ASSUMPTION] official rate late 2026, check bank-of-algeria.dz"),
    "import_factor":     (1.35,    "-",            "[ASSUMPTION] customs + VAT + transport on imported electronics"),
    "camera_eur":        (700,     "EUR",          "[ESTIMATE] 5 MP GigE industrial camera (Basler/Hikrobot class) + lens"),
    "lighting_eur":      (350,     "EUR",          "[ESTIMATE] LED bar / dome light + controller (lighting makes or breaks vision)"),
    "edge_gpu_eur":      (500,     "EUR",          "[SOURCE: NVIDIA, Jetson Orin Nano Super launched at $249, prices raised up to 2x in Jul 2026] + case/SSD"),
    "ejector_eur":       (600,     "EUR",          "[ESTIMATE] air-jet solenoid valve + nozzle + photocell trigger + PLC I/O"),
    "mech_eur":          (400,     "EUR",          "[ESTIMATE] enclosure, mounts, cabling"),
    "integration_da":    (900_000, "DA",           "[ESTIMATE] 15 engineer-days install + 10 days data labelling/tuning per line"),
    "opex_rate":         (0.10,    "-/yr",         "[ASSUMPTION] maintenance + spares, % of hardware CAPEX"),
    "mlops_da":          (300_000, "DA/yr/line",   "[ASSUMPTION] share of one engineer for retraining + monitoring"),
    "years":             (5,       "yr",           "[ASSUMPTION] project life for NPV"),
    "discount_rate":     (0.12,    "-",            "[ASSUMPTION] Algerian industrial WACC order of magnitude"),
}


def compute(v: dict) -> dict:
    n = v["line_speed"] * 60 * v["hours_per_year"] * v["oee"]                      # products/yr
    defects = n * v["defect_rate"]
    goods = n - defects
    hw_eur = v["camera_eur"] + v["lighting_eur"] + v["edge_gpu_eur"] + v["ejector_eur"] + v["mech_eur"]
    capex = hw_eur * v["eur_to_da"] * v["import_factor"] + v["integration_da"]
    escapes_avoided = defects * (v["ai_recall"] - v["manual_recall"])
    gain_quality = escapes_avoided * v["escape_cost"]
    gain_labour = v["inspectors_saved"] * v["inspector_cost"]
    cost_fr = goods * v["ai_false_reject"] * v["false_reject_cost"]
    opex = hw_eur * v["eur_to_da"] * v["import_factor"] * v["opex_rate"] + v["mlops_da"]
    net = gain_quality + gain_labour - cost_fr - opex
    npv = -capex + sum(net / (1 + v["discount_rate"]) ** t for t in range(1, int(v["years"]) + 1))
    return {
        "products_per_year": n, "defects_per_year": defects, "escapes_avoided_per_year": escapes_avoided,
        "false_rejects_per_year": goods * v["ai_false_reject"],
        "capex_DA": capex, "gain_quality_DA": gain_quality, "gain_labour_DA": gain_labour,
        "cost_false_rejects_DA": cost_fr, "opex_DA": opex, "net_gain_DA_per_year": net,
        "payback_months": 12 * capex / net if net > 0 else float("inf"), "npv_DA": npv,
        "latency_budget_ms": 60_000 / v["line_speed"],
        "break_even_false_reject_%": 100 * (gain_quality + gain_labour - opex) / (goods * v["false_reject_cost"]),
    }


def sensitivity(base: dict, keys=("escape_cost", "defect_rate", "ai_false_reject", "false_reject_cost",
                                  "manual_recall", "line_speed")) -> list:
    rows = []
    for k in keys:
        out = []
        for f in (0.5, 2.0):
            v = dict(base); v[k] = base[k] * f
            if k == "manual_recall":
                v[k] = min(v[k], 0.97)
            out.append(compute(v)["payback_months"])
        rows.append((k, *out))
    return rows


def write_xlsx(path: Path):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    wb = Workbook(); ws = wb.active; ws.title = "Inputs"
    ws.append(["Input", "Value", "Unit", "Source / assumption"])
    ref = {}
    for i, (k, (val, unit, tag)) in enumerate(INPUTS.items(), start=2):
        ws.append([k, val, unit, tag]); ref[k] = f"Inputs!$B${i}"
        ws.cell(i, 2).fill = PatternFill("solid", fgColor="FFF2CC")
    for c in "ABCD":
        ws.column_dimensions[c].width = {"A": 20, "B": 14, "C": 16, "D": 95}[c]
    for c in ws[1]:
        c.font = Font(bold=True)

    r = lambda k: ref[k]  # noqa: E731
    calc = wb.create_sheet("ROI per line")
    hw = f"({r('camera_eur')}+{r('lighting_eur')}+{r('edge_gpu_eur')}+{r('ejector_eur')}+{r('mech_eur')})"
    rows = [
        ("Products per year", f"={r('line_speed')}*60*{r('hours_per_year')}*{r('oee')}", "products"),
        ("Defects per year", "=B2*" + r("defect_rate"), "products"),
        ("Latency budget per product", f"=60000/{r('line_speed')}", "ms"),
        ("Hardware CAPEX", f"={hw}*{r('eur_to_da')}*{r('import_factor')}", "DA"),
        ("Total CAPEX (incl. integration)", f"=B5+{r('integration_da')}", "DA"),
        ("Escaped defects avoided", f"=B3*({r('ai_recall')}-{r('manual_recall')})", "products/yr"),
        ("Gain: fewer escaped defects", f"=B7*{r('escape_cost')}", "DA/yr"),
        ("Gain: inspection labour", f"={r('inspectors_saved')}*{r('inspector_cost')}", "DA/yr"),
        ("Cost: false rejects", f"=(B2-B3)*{r('ai_false_reject')}*{r('false_reject_cost')}", "DA/yr"),
        ("Cost: OPEX", f"=B5*{r('opex_rate')}+{r('mlops_da')}", "DA/yr"),
        ("NET GAIN", "=B8+B9-B10-B11", "DA/yr"),
        ("PAYBACK", "=IF(B12>0,12*B6/B12,\"never\")", "months"),
        ("NPV", f"=-B6+B12*(1-(1+{r('discount_rate')})^-{r('years')})/{r('discount_rate')}", "DA"),
        ("Break-even false-reject rate", f"=100*(B8+B9-B11)/((B2-B3)*{r('false_reject_cost')})", "%"),
    ]
    calc.append(["Metric", "Value", "Unit"])
    for name, f, unit in rows:
        calc.append([name, f, unit])
    for i in range(2, len(rows) + 2):
        calc.cell(i, 2).number_format = "#,##0.0" if i in (4, 13, 15) else "#,##0"
    for i in (12, 13, 14):
        calc.cell(i, 1).font = Font(bold=True); calc.cell(i, 2).font = Font(bold=True)
    calc.column_dimensions["A"].width = 34; calc.column_dimensions["B"].width = 18
    for c in calc[1]:
        c.font = Font(bold=True)

    s = wb.create_sheet("Sensitivity")
    s.append(["Input (x0.5 / x2)", "Payback if x0.5 (months)", "Payback if x2 (months)"])
    for k, lo, hi in sensitivity({k: v[0] for k, v in INPUTS.items()}):
        s.append([k, round(lo, 1), round(hi, 1)])
    s.append([]); s.append(["Static table computed by roi.py; re-run the script after changing inputs."])
    s.column_dimensions["A"].width = 26; s.column_dimensions["B"].width = 24; s.column_dimensions["C"].width = 24
    wb.move_sheet("ROI per line", offset=-1)
    wb.save(path)


if __name__ == "__main__":
    base = {k: v[0] for k, v in INPUTS.items()}
    res = compute(base)
    w = max(map(len, res))
    for k, val in res.items():
        print(f"{k:<{w}}  {val:>16,.1f}")
    print("\nSensitivity (payback months when input x0.5 / x2):")
    for k, lo, hi in sensitivity(base):
        print(f"  {k:<20} {lo:8.1f} {hi:8.1f}")
    out = Path(__file__).with_name("roi_model.xlsx")
    write_xlsx(out); print("\nwrote", out)
