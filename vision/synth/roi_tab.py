"""ROI tab of the Smart QC dashboard. Same formulas as roi/roi_model.xlsx (via roi/roi_calc.py).

5 sliders -> 3 numbers (payback, net savings/yr, 3-year net) -> 4 views (cash flow, scenarios, payback vs threshold, break-even).
Every other input is editable in the "All assumptions" expander, with its tag and source from the workbook.
"""
import sys
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "roi"))
import roi_calc as rc  # noqa: E402

BLUE, GREY, RED, GREEN = "#2563eb", "#9ca3af", "#dc2626", "#16a34a"
SCEN_COL = {"Pessimistic": RED, "Expected": GREY, "Optimistic": GREEN, "Your settings": BLUE}
OFFICIAL_FX = (138.0255, 150.0683)  # Bank of Algeria, 3 Dec 2026 (imad's "FADERCO data and sources" sheet)


@st.cache_data
def _wb():
    return rc.load_workbook_inputs()


def M(v):
    """DA -> 'x.x M DA'."""
    return f"{v / 1e6:,.1f} M DA"


def pb_txt(m):
    return "never" if not np.isfinite(m) else f"{m:,.1f} months"


def render(y, sc, thr, scores_src):
    inputs, meta, bom0, sources = _wb()
    st.caption("Per converting line, per year. Defaults = roi/roi_model.xlsx (PR 9), every number tagged "
               "[SOURCE Sx] / [ASSUMPTION] / [ESTIMATE]. Camera on the sheet web at the rewinder, one log = one decision, "
               "only the defect's roll lane is ejected.")

    # ---------------------------------------------------------------- controls
    c0, c1, c2 = st.columns([1, 1, 2])
    base = c0.selectbox("Start from scenario", list(rc.SCEN), index=1,
                        help="All inputs you don't touch come from this column of the workbook.")
    n_lines = c1.slider("Lines equipped", 1, 10, 1, help="Pilot = 1 line. FADERCO has 65+ production lines group-wide [S15].")
    kpi_src = c2.radio("Recall and false rejects from", ["Workbook (literature)", "Model threshold (tab 3)", "Manual"],
                       horizontal=True, help="Tab 3 = the threshold you set there, on " + scores_src + ".")
    x = dict(inputs[base])

    # tab 3 KPIs at its threshold
    pred = sc >= thr
    t3_rec = float((pred & (y == 1)).sum() / max((y == 1).sum(), 1))
    t3_fpr = float((pred & (y == 0)).sum() / max((y == 0).sum(), 1))

    s = st.columns(5)
    x["logs_min"] = s[0].slider("Line speed (logs/min)", 5, 40, int(x["logs_min"]),
                                help=f"[{meta['logs_min']['tag']}] {meta['logs_min']['note']}")
    x["p_def"] = s[1].slider("Logs with a defect (%)", 0.05, 2.0, round(x["p_def"] * 100, 2), 0.05,
                             help=f"[{meta['p_def']['tag']}] {meta['p_def']['note']}") / 100
    avg_c = (1 - x["export_share"]) * x["cost_dom"] + x["export_share"] * x["cost_exp"]
    cost_c = s[2].slider("Avg cost of one complaint (DA)", 1_000, 300_000, int(round(avg_c, -2)), 500,
                         help=f"[ASSUMPTION] Default = {1 - x['export_share']:.0%} domestic × {x['cost_dom']:,.0f} DA + "
                              f"{x['export_share']:.0%} export claims × {x['cost_exp']:,.0f} DA. Ask the coach.")
    if kpi_src == "Model threshold (tab 3)":
        r0, f0, dis = t3_rec, t3_fpr, True
    else:
        r0, f0, dis = x["r_ai"], x["fpr_ai"], kpi_src != "Manual"
    rec = s[3].slider("AI recall (%)", 50.0, 100.0, round(r0 * 100, 1), 0.1, disabled=dis, key=f"rec_{kpi_src}_{base}_{r0:.4f}",
                      help=f"[{meta['r_ai']['tag']}] {meta['r_ai']['note']}") / 100
    fpr = s[4].slider("False-reject rate (%)", 0.0, 5.0, round(f0 * 100, 2), 0.01, disabled=dis, key=f"fpr_{kpi_src}_{base}_{f0:.5f}",
                      help=f"[{meta['fpr_ai']['tag']}] {meta['fpr_ai']['note']}") / 100

    # ---------------------------------------------------------------- all other assumptions + BOM
    with st.expander("All assumptions and the BOM (edit any value)"):
        fx_off = st.checkbox(f"Use the official rate of 3 Dec 2026: {OFFICIAL_FX[0]:.2f} DA/$, {OFFICIAL_FX[1]:.2f} DA/€ "
                             "[SOURCE: Bank of Algeria, via the 'FADERCO data and sources' sheet] instead of the team's 135 DA/$")
        skip = {"logs_min", "p_def", "r_ai", "fpr_ai", "fx_usd", "fx_eur", "n_lines", "faderco_t"}
        rows = [dict(key=k, Input=meta[k]["label"], Value=v, Unit=meta[k]["unit"], Tag=meta[k]["tag"], Note=meta[k]["note"])
                for k, v in x.items() if k not in skip]
        df = st.data_editor(pd.DataFrame(rows).set_index("key"), disabled=["Input", "Unit", "Tag", "Note"],
                            width="stretch", key=f"inp_{base}")
        for k, v in df["Value"].items():
            x[k] = float(v)
        st.markdown("**Bill of materials, one station** (qty × unit price × FX × landed factor; labour rows are engineer-days)")
        bdf = pd.DataFrame(bom0)[["item", "spec", "qty", "unit_price", "currency", "imported", "tag"]]
        bdf.loc[bdf["currency"] == "DA", "unit_price"] = None
        bdf = st.data_editor(bdf, disabled=["item", "spec", "currency", "tag"], width="stretch", key="bom",
                             column_config={"unit_price": st.column_config.NumberColumn("unit price ($)"),
                                            "qty": st.column_config.NumberColumn("qty (days for labour)"),
                                            "imported": st.column_config.CheckboxColumn("imported")})
        st.caption("Tip: if the line already has a log-reject gate [S5], set 'Reject actuator' qty to 0.")
    if fx_off:
        x["fx_usd"], x["fx_eur"] = OFFICIAL_FX
    bom = [dict(b, qty=float(q or 0), unit_price=(float(u) if u is not None and not pd.isna(u) else None), imported=int(bool(i)))
           for b, q, u, i in zip(bom0, bdf["qty"], bdf["unit_price"], bdf["imported"])]
    tot = rc.bom_totals(bom, x)

    o = rc.compute(x, tot["total"], tot["hw"], r_ai=rec, fpr_ai=fpr, cost_compl=cost_c)
    o = {k: (float(v) if np.ndim(v) == 0 and not isinstance(v, str) else v) for k, v in o.items()}

    # reference: workbook scenarios, untouched
    ref = {}
    for sname in rc.SCEN:
        xs = inputs[sname]
        ts = rc.bom_totals(bom0, inputs["Expected"])
        ref[sname] = rc.compute(xs, ts["total"], ts["hw"])

    # ---------------------------------------------------------------- 3 numbers
    st.markdown("---")
    exp = ref["Expected"]
    k = st.columns(3)
    dpb = o["payback_m"] - float(exp["payback_m"]) if np.isfinite(o["payback_m"]) else 0.0
    dnet = (o["net"] - float(exp["net"])) * n_lines / 1e6
    k[0].metric("Payback", pb_txt(o["payback_m"]),
                f"{dpb:+.1f} months vs workbook Expected" if abs(dpb) >= 0.05 else None, delta_color="inverse")
    k[1].metric(f"Net savings per year ({n_lines} line{'s' * (n_lines > 1)})", M(o["net"] * n_lines),
                f"{dnet:+.1f} M DA vs workbook Expected" if abs(dnet) >= 0.05 else None)
    k[2].metric("Net after 3 years (cash, after CAPEX)", M(o["net3"] * n_lines),
                f"CAPEX {M(o['capex'] * n_lines)}", delta_color="off")

    # break-even statement
    be = o["be_compl_strict"]
    base_c = o["compl_base"]
    if o["net"] <= 0:
        st.error(f"This setting never pays back: false rejects cost {M(-o['C'])}/yr and OPEX {M(o['opex'])}/yr "
                 f"against {M(o['A'] + o['B'] + o['D'])}/yr of savings. Lower the false-reject rate or eject only the roll lane.")
    else:
        msg = (f"**Break-even:** pays back in 12 months even if only **{be:,.0f} complaints a year** are avoided "
               f"(complaints only, zero waste savings, false-reject cost paid). ")
        if be > base_c:
            msg += (f"⚠ But one line only gets ~{base_c:,.0f} complaints a year [Essity 2.6/kt, S3], so complaints alone can't do it. "
                    f"The drift-waste saving ({M(o['B'])}/yr) carries the rest: drift alone would need "
                    f"{o['be_drift']:,.0f} caught drifts a year (we assume {x['drift_events']:.0f}). Ask the coach for both numbers.")
        else:
            msg += f"That is {be / base_c:.0%} of the ~{base_c:,.0f} complaints one line gets a year [Essity 2.6/kt, S3]."
        st.info(msg)

    # ---------------------------------------------------------------- charts row 1
    a, b = st.columns(2)
    with a:
        st.markdown("**Cumulative cash, 3 years** (DA, all lines)")
        cf = []
        for name, oo in [("Your settings", o)] + list(ref.items()):
            m, cum = rc.monthly_cumulative(float(oo["capex"]) * n_lines, float(oo["net"]) * n_lines)
            cf += [dict(month=int(i), cash=float(v) / 1e6, case=name) for i, v in zip(m, cum)]
        cfd = pd.DataFrame(cf)
        lo_y = max(cfd["cash"].min(), -2 * o["capex"] * n_lines / 1e6 - 1)
        hi_y = max(abs(o["net3"]) * n_lines / 1e6 * 1.6, o["capex"] * n_lines / 1e6, 1)
        line = alt.Chart(cfd).mark_line(strokeWidth=2.5, clip=True).encode(
            x=alt.X("month:Q", title="month"),
            y=alt.Y("cash:Q", title="M DA", scale=alt.Scale(domain=[lo_y, hi_y])),
            color=alt.Color("case:N", scale=alt.Scale(domain=list(SCEN_COL), range=list(SCEN_COL.values())), legend=alt.Legend(orient="bottom")),
            strokeDash=alt.condition(alt.datum.case == "Your settings", alt.value([1, 0]), alt.value([5, 4])),
            tooltip=["case", "month", alt.Tooltip("cash:Q", format=",.2f", title="M DA")])
        zero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color="#111", strokeWidth=1).encode(y="y:Q")
        st.altair_chart(line + zero, width="stretch")
        st.caption("Solid = your settings; dashed = workbook scenarios (optimistic runs off the top). Crossing 0 = payback month.")
    with b:
        st.markdown("**Where the money comes from** (your settings, DA/yr, all lines)")
        parts = pd.DataFrame({
            "item": ["A. Complaints avoided", "B. Drift waste cut", "C. False rejects", "D. Labour", "OPEX", "= Net"],
            "DA": [o["A"], o["B"], o["C"], o["D"], -o["opex"], o["net"]]})
        parts["M DA"] = parts["DA"] * n_lines / 1e6
        parts = parts[(parts["DA"] != 0) | (parts["item"] == "= Net")]
        bar = alt.Chart(parts).mark_bar().encode(
            y=alt.Y("item:N", sort=None, title=None, axis=alt.Axis(labelLimit=220)),
            x=alt.X("M DA:Q", title="M DA per year"),
            color=alt.condition(alt.datum["M DA"] >= 0, alt.value(BLUE), alt.value(RED)),
            tooltip=["item", alt.Tooltip("M DA:Q", format=",.2f")])
        st.altair_chart(bar, width="stretch")
        st.caption(f"Escaped defects: {o['ppm_today']:,.0f} ppm today → {o['ppm_ai']:,.0f} ppm with AI. "
                   f"False rejects: {o['fp']:,.0f} logs/yr, {x['fp_recheck']:.0%} put back after the operator's re-check.")

    # ---------------------------------------------------------------- scenarios table
    st.markdown("**Scenarios** (per line; workbook columns vs your settings)")
    tab = []
    for name, oo in list(ref.items()) + [("Your settings", o)]:
        tab.append({"Case": name, "Recall": f"{float(oo['r_ai']):.1%}", "False rejects": f"{float(oo['fpr']):.2%}",
                    "CAPEX": M(float(oo["capex"])), "Net savings/yr": M(float(oo["net"])),
                    "Payback": pb_txt(float(oo["payback_m"])), "3-year net": M(float(oo["net3"])), "NPV 5 yr": M(float(oo["npv"]))})
    st.dataframe(pd.DataFrame(tab).set_index("Case"), width="stretch")
    st.caption("Pessimistic = whole-log rejection (24 rolls per detection) + 1% false rejects: it never pays back. "
               "That is the trap our design (eject only the roll lane) avoids.")

    # ---------------------------------------------------------------- payback vs threshold
    st.markdown(f"**Payback vs detection threshold** (on {scores_src}, your other settings)")
    ts = np.unique(np.quantile(sc, np.linspace(0, 1, 300)))
    P = (sc[None, :] >= ts[:, None])
    r_arr = (P & (y == 1)).sum(1) / max((y == 1).sum(), 1)
    f_arr = (P & (y == 0)).sum(1) / max((y == 0).sum(), 1)
    oo = rc.compute(x, tot["total"], tot["hw"], r_ai=r_arr, fpr_ai=f_arr, cost_compl=cost_c)
    pb = np.asarray(oo["payback_m"], float)
    best = int(np.argmax(oo["net"]))
    cap = 36
    td = pd.DataFrame({"threshold": ts, "payback (months)": np.minimum(pb, cap), "recall %": r_arr * 100,
                       "false rejects %": f_arr * 100, "net M DA/yr": np.asarray(oo["net"]) / 1e6})
    ok = np.where(pb < cap)[0]
    if len(ok):  # zoom on the thresholds that pay back within the cap
        span = ts[ok[-1]] - ts[ok[0]] or (ts[-1] - ts[0]) / 10
        dom = [max(ts[0], ts[ok[0]] - span), min(ts[-1], ts[ok[-1]] + span)]
        td = td[(td["threshold"] >= dom[0]) & (td["threshold"] <= dom[1])]
    basech = alt.Chart(td).encode(x=alt.X("threshold:Q", title="threshold (score ≥ threshold → reject)", scale=alt.Scale(zero=False)))
    pbl = basech.mark_line(color=BLUE, strokeWidth=2.5).encode(
        y=alt.Y("payback (months):Q", scale=alt.Scale(domain=[0, cap]), title=f"payback, months (capped at {cap})"),
        tooltip=[alt.Tooltip("threshold:Q", format=".3f"), alt.Tooltip("payback (months):Q", format=".1f"),
                 alt.Tooltip("recall %:Q", format=".1f"), alt.Tooltip("false rejects %:Q", format=".2f"),
                 alt.Tooltip("net M DA/yr:Q", format=".2f")])
    rules = alt.Chart(pd.DataFrame({"t": [thr, ts[best]], "what": ["tab 3 threshold", "best threshold"]})).mark_rule(strokeDash=[4, 3]).encode(
        x="t:Q", color=alt.Color("what:N", scale=alt.Scale(domain=["tab 3 threshold", "best threshold"], range=["#111", GREEN]), legend=alt.Legend(orient="bottom", title=None)))
    left, right = st.columns([3, 1])
    left.altair_chart(pbl + rules, width="stretch")
    with right:
        st.metric("Best threshold", f"{ts[best]:.3f}", f"payback {pb_txt(pb[best])}", delta_color="off")
        st.metric("At that threshold", f"recall {r_arr[best]:.1%}", f"false rejects {f_arr[best]:.2%}", delta_color="off")
        st.caption("Too low: false rejects eat the savings. Too high: defects escape. "
                   "The sweet spot is where the curve is lowest. Move the slider in tab 3 to try it.")
    if "stand-in" in scores_src:
        st.warning("Threshold curve uses stand-in scores (not a real model). Upload the model's scores.csv in tab 3 for the real curve.")

    with st.expander("Sources (from roi_model.xlsx)"):
        st.markdown("\n".join(f"- **{k}** [{n}]({u})" for k, (n, u) in sources.items()))
        st.markdown("- **Official FX 3 Dec 2026**: [Bank of Algeria](https://www.bank-of-algeria.dz/taux-de-change-journalier/)")
