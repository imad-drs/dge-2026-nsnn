"""ROI model in Python, same formulas as roi/roi_model.xlsx (Savings, BOM, Finance sheets).

Inputs, tags and sources are READ from roi_model.xlsx, so the workbook stays the single source of truth.
Used by the Streamlit dashboard (vision/synth/dashboard.py, ROI tab). Self-test: python roi/roi_calc.py
"""
from pathlib import Path

import numpy as np

XLSX = Path(__file__).with_name("roi_model.xlsx")
SCEN = {"Pessimistic": "C", "Expected": "D", "Optimistic": "E"}
FTE_HOURS = 1800  # 1 FTE = 1,800 h/yr, as in the workbook


def load_workbook_inputs(path=XLSX):
    """Returns (inputs, meta, bom, sources).
    inputs: {scenario: {key: value}}; meta: {key: dict(label, unit, tag, note)};
    bom: list of dict(item, spec, qty, unit_price, currency, imported, tag, note); sources: {Sx: (name, url)}."""
    from openpyxl import load_workbook

    wb = load_workbook(path, data_only=True)
    ws = wb["Inputs"]
    inputs = {s: {} for s in SCEN}
    meta = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        key, label, p, e, o, unit, tag, note = (list(row) + [None] * 8)[:8]
        if key is None or label is None or not isinstance(e, (int, float)):
            continue
        for s, v in zip(SCEN, (p, e, o)):
            inputs[s][key] = float(v)
        meta[key] = dict(label=label, unit=unit, tag=tag, note=note or "")
    bom = []
    for row in wb["BOM"].iter_rows(min_row=2, values_only=True):
        item, spec, qty, up, cur, imp, _, _, tag, note = (list(row) + [None] * 10)[:10]
        if not item or qty is None or cur is None:
            continue
        bom.append(dict(item=item, spec=spec, qty=float(qty), unit_price=float(up) if up is not None else None,
                        currency=cur, imported=int(imp or 0), tag=tag, note=note or ""))
    sources = {}
    for row in wb["Sources"].iter_rows(min_row=2, values_only=True):
        if row[0]:
            sources[row[0]] = (row[1], row[3])
    return inputs, meta, bom, sources


def day_rate(x):
    """Engineer day rate (DA/day) = salary × load / working days."""
    return x["eng_salary"] * x["load"] / x["work_days"]


def bom_totals(bom, x):
    """Hardware (landed), labour, contingency, total CAPEX (before the scenario multiplier).
    Rows priced in DA (labour) cost qty (days) × engineer day rate, as in the workbook.
    Workbook uses Expected FX/landed/contingency for all scenarios, then a per-scenario multiplier."""
    hw = lab = 0.0
    for b in bom:
        if b["currency"] == "DA":
            lab += b["qty"] * day_rate(x)
            continue
        fx = x["fx_usd"] if b["currency"] == "USD" else x["fx_eur"]
        hw += b["qty"] * b["unit_price"] * fx * (x["landed"] if b["imported"] else 1.0)
    cont = (hw + lab) * x["contingency"]
    return dict(hw=hw, lab=lab, cont=cont, total=hw + lab + cont)


def compute(x, capex_base, hw_base, r_ai=None, fpr_ai=None, cost_compl=None):
    """One line, one year. x = inputs dict (one scenario). capex_base/hw_base = BOM totals before the multiplier.
    r_ai / fpr_ai may be numpy arrays (e.g. one value per threshold): every output then becomes an array.
    cost_compl overrides the domestic/export average cost of one complaint."""
    r_ai = x["r_ai"] if r_ai is None else np.asarray(r_ai, float)
    fpr = x["fpr_ai"] if fpr_ai is None else np.asarray(fpr_ai, float)
    o = {}
    o["logs"] = x["logs_min"] * 60 * x["run_hours"]
    o["tonnes"] = o["logs"] * x["rolls_log"] * x["kg_roll"] / 1000
    o["log_val"] = x["rolls_log"] * x["kg_roll"] / 1000 * x["jumbo_eur_t"] * x["fx_eur"] * x["uplift"]
    o["loss_log"] = o["log_val"] * (1 - x["fibre_recov"])
    o["defects"] = o["logs"] * x["p_def"]
    o["good"] = o["logs"] - o["defects"]
    o["r_ai"], o["fpr"] = r_ai, fpr
    o["tp"] = o["defects"] * r_ai
    o["fn"] = o["defects"] - o["tp"]
    o["fp"] = o["good"] * fpr
    o["fn_manual"] = o["defects"] * (1 - x["r_manual"])
    o["esc_avoided"] = o["fn_manual"] - o["fn"]
    o["esc_red"] = np.where(o["fn_manual"] > 0, o["esc_avoided"] / max(o["fn_manual"], 1e-12), 0.0)
    # A. complaints
    o["compl_base"] = o["tonnes"] / 1000 * x["compl_kt"]
    o["compl_avoid"] = o["compl_base"] * o["esc_red"]
    o["cost_compl"] = ((1 - x["export_share"]) * x["cost_dom"] + x["export_share"] * x["cost_exp"]) if cost_compl is None else cost_compl
    o["A"] = o["compl_avoid"] * o["cost_compl"]
    # B. drift waste
    o["logs_drift"] = x["drift_events"] * max(0.0, x["t_manual"] - x["t_ai"]) * x["logs_min"] * x["drift_share"]
    o["B"] = o["logs_drift"] * o["loss_log"]
    # C. false rejects (only the defect's roll lane is ejected)
    o["loss_rej"] = o["loss_log"] / x["rolls_log"] * x["rej_rolls"]
    o["C"] = -o["fp"] * (1 - x["fp_recheck"]) * o["loss_rej"]
    o["recheck_h"] = (o["tp"] + o["fp"]) * x["recheck_s"] / 3600
    # D. labour (off unless fte > 0)
    o["D"] = x["fte"] * x["salary"] * x["load"] * 12
    o["gross"] = o["A"] + o["B"] + o["C"] + o["D"]
    # Finance
    o["capex"] = capex_base * x["capex_mult"]
    o["opex"] = (hw_base * x["capex_mult"] * x["maint_pct"] + x["upkeep_days"] * day_rate(x)
                 + x["power_kw"] * x["run_hours"] * x["tariff"] + o["recheck_h"] / FTE_HOURS * x["salary"] * x["load"] * 12)
    o["net"] = o["gross"] - o["opex"]
    o["payback_m"] = np.where(o["net"] > 0, o["capex"] / np.where(o["net"] > 0, o["net"], 1) * 12, np.inf)
    d, n = x["disc"], x["years"]
    o["npv"] = -o["capex"] + o["net"] * (1 - (1 + d) ** (-n)) / d
    o["net3"] = -o["capex"] + 3 * o["net"]
    o["ppm_today"] = o["fn_manual"] / o["logs"] * 1e6
    o["ppm_ai"] = o["fn"] / o["logs"] * 1e6
    # Break-even (workbook: complaints alone repay CAPEX + OPEX in year 1, zero waste savings)
    o["be_compl"] = (o["capex"] + o["opex"]) / o["cost_compl"]
    # Stricter version used on the dashboard: also pays the false-reject cost
    o["be_compl_strict"] = (o["capex"] + o["opex"] - o["C"]) / o["cost_compl"]
    o["be_drift"] = (o["capex"] + o["opex"]) / (o["B"] / x["drift_events"]) if x["drift_events"] and o["B"] else np.inf
    per_fpr = o["good"] * ((1 - x["fp_recheck"]) * o["loss_rej"] + x["recheck_s"] / 3600 * x["salary"] * x["load"] * 12 / FTE_HOURS)
    o["be_fpr"] = max(0.0, float(np.max(o["A"] + o["B"] + o["D"] - o["opex"]))) / per_fpr if np.ndim(o["A"]) == 0 else None
    return o


def monthly_cumulative(capex, net, months=36):
    """Cumulative cash (DA) at month 0..months: −CAPEX then net/12 each month."""
    m = np.arange(months + 1)
    return m, -capex + net / 12 * m


if __name__ == "__main__":
    # Self-test against the cached values of roi_model.xlsx (Finance sheet)
    from openpyxl import load_workbook

    inputs, meta, bom, _ = load_workbook_inputs()
    t = bom_totals(bom, inputs["Expected"])
    fin = load_workbook(XLSX, data_only=True)["Finance"]
    want = {r[0]: r[1:4] for r in fin.iter_rows(min_row=2, values_only=True) if r[0]}
    ok = True
    for s, col in zip(SCEN, range(3)):
        o = compute(inputs[s], t["total"], t["hw"])
        for lab, k in [("CAPEX (deployment cost)", "capex"), ("OPEX (maintenance, upkeep, power)", "opex"),
                       ("Net savings per year", "net"), ("NPV over the horizon", "npv")]:
            w, g = want[lab][col], float(o[k])
            good = abs(g - w) <= 1 + 1e-6 * abs(w)
            ok &= good
            print(f"{s:12s} {k:6s} workbook {w:>16,.0f}  python {g:>16,.0f}  {'OK' if good else 'MISMATCH'}")
        pb = want["Payback"][col]
        print(f"{s:12s} payback  workbook {pb}  python {float(o['payback_m']):.2f} months")
    print("ALL MATCH" if ok else "SOME MISMATCH")
    raise SystemExit(0 if ok else 1)
