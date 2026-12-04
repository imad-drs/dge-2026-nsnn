"""ROI tab of the Smart QC dashboard. Same formulas as roi/roi_model.xlsx (via roi/roi_calc.py).

Left: the inputs (5 sliders, lines, where recall comes from, every other assumption folded away).
Right: payback (the one hero number), 4 tiles, one verdict sentence, 2 charts.
Below: details folded away (scenarios, money breakdown, payback vs model threshold, sources).
"""
import sys
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "roi"))
import roi_calc as rc  # noqa: E402

# One accent (dataviz reference palette, slot 1) + the reserved "critical" status red. Text stays in text colours.
ACCENT, CRIT, MUTED = "#257de0", "#d03b3b", "#8c8c8c"
OFFICIAL_FX = (138.0255, 150.0683)  # Bank of Algeria, 3 Dec 2026 (imad's "FADERCO data and sources" sheet)
CAP = 48  # months shown on the charts
# SolVision v2 batch test, 4 Dec 2026 (1,200 photos): TP 691, FN 51, FP 20, TN 438. Per photo, not per roll.
V2_TEST = (691 / 742, 20 / 458)
# Target spec for the industrial system [ESTIMATE]: recall from Dini et al. VISAPP 2024 (FNR 2.85%, ~11k training images,
# paper web) rounded down to 97%; false rejects budgeted at 0.5% per roll (paper reports 0.09% per image; we keep a margin).
TARGET = (0.97, 0.005)
TARGET_LAT_MS = 50

CSS = """
<style>
.roi-hero {border:1px solid rgba(128,128,128,.28); border-radius:10px; padding:18px 22px; height:100%;}
.roi-hero .lab {font-size:.9rem; opacity:.72; margin:0;}
.roi-hero .val {font-size:3.4rem; font-weight:650; line-height:1.05; margin:.15rem 0 .1rem 0;}
.roi-hero .sub {font-size:.85rem; opacity:.72; margin:0;}
.roi-tile {border:1px solid rgba(128,128,128,.28); border-radius:10px; padding:12px 16px; margin-bottom:10px;}
.roi-tile .lab {font-size:.82rem; opacity:.72; margin:0;}
.roi-tile .val {font-size:1.6rem; font-weight:600; line-height:1.15; margin:.1rem 0 0 0;}
.roi-tile .sub {font-size:.75rem; opacity:.65; margin:0;}
.roi-bad {border-left:4px solid #d03b3b;}
.roi-verdict {font-size:1.05rem; margin:.4rem 0 .2rem 0;}
</style>
"""


@st.cache_data
def _wb():
    return rc.load_workbook_inputs()


def M(v):
    """DA -> 'x.x M DA'."""
    return f"{v / 1e6:,.1f} M DA"


def pb_txt(m):
    return "never" if not np.isfinite(m) else f"{m:,.1f} months"


def tile(label, value, sub="", bad=False):
    return (f'<div class="roi-tile{" roi-bad" if bad else ""}"><p class="lab">{label}</p>'
            f'<p class="val">{value}</p><p class="sub">{sub}</p></div>')


def render(y, sc, thr, scores_src):
    inputs, meta, bom0, sources = _wb()
    st.markdown(CSS, unsafe_allow_html=True)
    left, right = st.columns([1, 2.4], gap="large")

    # ================================================================ inputs (left)
    with left:
        st.markdown("**Inputs**")
        base = st.selectbox("Start from scenario", list(rc.SCEN), index=1,
                            help="Inputs you don't touch come from this column of roi_model.xlsx.")
        x = dict(inputs[base])
        kpi_src = st.radio("Recall and false rejects from", ["Target spec", "Prototype test", "Model (tab 3)"], horizontal=True,
                           help="Target spec = what the industrial system must reach: recall 97%, false rejects 0.5% per roll "
                                "[ESTIMATE from Dini et al. 2024, ~11k training images: FNR 2.85%, FPR 0.09%]. "
                                "Prototype test = our batch test of 4 Dec 2026, 1,200 photos: 691/742 defects caught, 20/458 good "
                                "photos rejected, 34 ms avg / 44 ms p95 on CPU (OpenVINO). "
                                "Model = the threshold set in tab 3, on " + scores_src + ". Sliders stay editable except for tab 3.")
        pred = sc >= thr
        t3 = (float((pred & (y == 1)).sum() / max((y == 1).sum(), 1)), float((pred & (y == 0)).sum() / max((y == 0).sum(), 1)))
        r0, f0 = {"Model (tab 3)": t3, "Prototype test": V2_TEST}.get(kpi_src, TARGET)
        dis = kpi_src == "Model (tab 3)"
        rec = st.slider("AI recall (%)", 50.0, 100.0, round(r0 * 100 * 20) / 20, 0.05, disabled=dis,
                        key=f"rec_{kpi_src}_{base}_{r0:.4f}", help=f"[{meta['r_ai']['tag']}] {meta['r_ai']['note']}") / 100
        fpr = st.slider("False-reject rate (%)", 0.0, 5.0, round(f0 * 100, 2), 0.01, disabled=dis,
                        key=f"fpr_{kpi_src}_{base}_{f0:.5f}", help=f"[{meta['fpr_ai']['tag']}] {meta['fpr_ai']['note']}") / 100
        x["logs_min"] = st.slider("Line speed (logs/min)", 5, 40, int(x["logs_min"]),
                                  help=f"[{meta['logs_min']['tag']}] {meta['logs_min']['note']}")
        x["p_def"] = st.slider("Logs with a defect (%)", 0.05, 2.0, round(x["p_def"] * 100, 2), 0.05,
                               help=f"[{meta['p_def']['tag']}] {meta['p_def']['note']}") / 100
        avg_c = (1 - x["export_share"]) * x["cost_dom"] + x["export_share"] * x["cost_exp"]
        cost_c = st.slider("Cost of one complaint (DA)", 1_000, 300_000, int(round(avg_c, -2)), 500,
                           help=f"[ASSUMPTION] {1 - x['export_share']:.0%} domestic at {x['cost_dom']:,.0f} DA + "
                                f"{x['export_share']:.0%} export claims at {x['cost_exp']:,.0f} DA.")
        n_lines = st.slider("Lines equipped", 1, 10, 1, help="Pilot = 1 line. FADERCO runs 65+ production lines [S15].")

        with st.expander("More assumptions and the BOM"):
            fx_off = st.checkbox(f"Official FX 3 Dec 2026 ({OFFICIAL_FX[0]:.2f} DA/$) instead of 135 DA/$",
                                 help="Bank of Algeria daily rate.")
            skip = {"logs_min", "p_def", "r_ai", "fpr_ai", "fx_usd", "fx_eur", "n_lines", "faderco_t"}
            rows = [dict(key=k, Input=meta[k]["label"], Value=v, Tag=meta[k]["tag"])
                    for k, v in x.items() if k not in skip]
            df = st.data_editor(pd.DataFrame(rows).set_index("key"), disabled=["Input", "Tag"], key=f"inp_{base}",
                                hide_index=True, width="stretch")
            for k, v in zip([r["key"] for r in rows], df["Value"]):
                x[k] = float(v)
            bdf = pd.DataFrame(bom0)[["item", "qty", "unit_price", "currency"]]
            bdf.loc[bdf["currency"] == "DA", "unit_price"] = None
            bdf = st.data_editor(bdf, disabled=["item", "currency"], key="bom", hide_index=True, width="stretch",
                                 column_config={"unit_price": st.column_config.NumberColumn("$ each"),
                                                "qty": st.column_config.NumberColumn("qty / days")})
            st.caption("Line already has a log-reject gate [S5]? Set 'Reject actuator' to 0.")
    if fx_off:
        x["fx_usd"], x["fx_eur"] = OFFICIAL_FX
    bom = [dict(b, qty=float(q or 0), unit_price=(float(u) if u is not None and not pd.isna(u) else None))
           for b, q, u in zip(bom0, bdf["qty"], bdf["unit_price"])]
    tot = rc.bom_totals(bom, x)
    o = rc.compute(x, tot["total"], tot["hw"], r_ai=rec, fpr_ai=fpr, cost_compl=cost_c)
    o = {k: (float(v) if v is not None and np.ndim(v) == 0 else v) for k, v in o.items()}

    # payback across false-reject rates (the trap chart), same other inputs
    f_grid = np.round(np.linspace(0, 0.06, 241), 5)
    og = rc.compute(x, tot["total"], tot["hw"], r_ai=rec, fpr_ai=f_grid, cost_compl=cost_c)
    # net savings fall linearly with the false-reject rate: solve net = 0 for the limit
    n0, n1 = (float(rc.compute(x, tot["total"], tot["hw"], r_ai=rec, fpr_ai=f, cost_compl=cost_c)["net"]) for f in (0.0, 0.01))
    f_max = n0 / (n0 - n1) * 0.01 if n0 > 0 and n0 > n1 else 0.0  # highest false-reject rate that still pays back
    pays = np.array([n0 > 0])
    f_max_txt = f"{f_max:.2%}"
    capex_1 = tot["total"] * x["capex_mult"]
    f_12 = (n0 - capex_1) / (n0 - n1) * 0.01 if n0 > capex_1 and n0 > n1 else 0.0  # false-reject rate for a 12-month payback

    # ================================================================ results (right)
    with right:
        never = not np.isfinite(o["payback_m"])
        h, t = st.columns([1.15, 1])
        hero_val = "Never" if never else f"{o['payback_m']:.1f} months"
        with h:
            st.markdown(
                f'<div class="roi-hero"><p class="lab">Payback</p>'
                f'<p class="val">{hero_val}</p>'
                f'<p class="sub">CAPEX {M(o["capex"] * n_lines)} for {n_lines} line{"s" * (n_lines > 1)}, '
                f'recovered from net savings</p></div>', unsafe_allow_html=True)
        with t:
            a, b = st.columns(2)
            a.markdown(tile("Net savings per year", M(o["net"] * n_lines), "after OPEX", bad=o["net"] <= 0), unsafe_allow_html=True)
            b.markdown(tile("Net after 3 years", M(o["net3"] * n_lines), "cash, after CAPEX", bad=o["net3"] <= 0), unsafe_allow_html=True)
            a.markdown(tile("Recall", f"{rec:.1%}", "defects caught"), unsafe_allow_html=True)
            b.markdown(tile("False-reject rate", f"{fpr:.2%}", f"limit {f_max_txt}", bad=fpr >= f_max), unsafe_allow_html=True)

        if never and not pays.any():
            verdict = (f"Never pays back, even with zero false rejects: savings of {M(o['A'] + o['B'] + o['D'])} a year "
                       f"do not cover OPEX and the {x['rej_rolls']:.0f} rolls thrown away per detection.")
        elif never:
            verdict = (f"Never pays back: false rejects cost {M(-o['C'])} a year. "
                       f"Bring the false-reject rate under {f_max_txt}.")
        elif o["payback_m"] > 12 and f_12 > 0 and fpr > f_12:
            verdict = (f"Pays back in {o['payback_m']:.1f} months. False rejects are the problem: at {fpr:.2%} they cost "
                       f"{M(n0 - o['net'])} a year in scrap and re-checks. Bring them under {f_12:.1%} and it pays back within a year.")
        else:
            verdict = (f"Pays back in {o['payback_m']:.1f} months, as long as false rejects stay under {f_max_txt} "
                       f"(today {fpr:.2%}). Escaped defects fall from {o['ppm_today']:,.0f} to {o['ppm_ai']:,.0f} ppm.")
        st.markdown(f'<p class="roi-verdict">{verdict}</p>', unsafe_allow_html=True)
        if kpi_src == "Prototype test":
            st.caption("Prototype numbers, measured per photo on the 4 Dec batch test (1,200 photos). They prove the method "
                       "works; the ROI of the industrial system uses the target spec.")

        # Current vs prototype vs target, same inputs except recall and false rejects
        def _pb(rf):
            v = float(rc.compute(x, tot["total"], tot["hw"], rf[0], rf[1], cost_c)["payback_m"])
            return f"{v:.1f} months" if np.isfinite(v) else "never"
        def _ppm(rf):
            return f"{float(rc.compute(x, tot['total'], tot['hw'], rf[0], rf[1], cost_c)['ppm_ai']):,.0f}"
        st.markdown("**Specs: today, our prototype, the target**")
        st.dataframe(pd.DataFrame({
            "": ["Defects caught (recall)", "Good rolls rejected", "Defective logs shipped (ppm)", "Decision time",
                 "Coverage", "Payback"],
            "Today (manual) [ESTIMATE]": [f"{x['r_manual']:.0%}", "not measured", f"{float(o['ppm_today']):,.0f}",
                                          f"~{x['t_manual']:.0f} min (periodic checks)", "samples", "–"],
            "Prototype (4 Dec test)": [f"{V2_TEST[0]:.1%}", f"{V2_TEST[1]:.2%} per photo", _ppm(V2_TEST),
                                       "44 ms p95 (CPU)", "every sheet", _pb(V2_TEST)],
            "Target (industrial)": [f"≥ {TARGET[0]:.0%}", f"≤ {TARGET[1]:.1%} per roll", _ppm(TARGET),
                                    f"≤ {TARGET_LAT_MS} ms", "whole web, top face + see-through", _pb(TARGET)],
        }).set_index(""), width="stretch")
        st.caption("Today: human inspectors catch 70 to 85% of defects [S7, S8, S9]; FADERCO's own rate is not public. "
                   "Target: Dini et al. 2024 (Tampere + Procemex, ~11k training images) reached 97.15% recall and 0.09% "
                   "false positives on a running paper web.")

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Cumulative cash** (M DA)")
            m, cum = rc.monthly_cumulative(o["capex"] * n_lines, o["net"] * n_lines, CAP)
            cd = pd.DataFrame({"month": m, "M DA": cum / 1e6})
            line = alt.Chart(cd).mark_line(color=ACCENT, strokeWidth=2).encode(
                x=alt.X("month:Q", title="months after install", scale=alt.Scale(domain=[0, CAP], nice=False)),
                y=alt.Y("M DA:Q", title=None),
                tooltip=[alt.Tooltip("month:Q"), alt.Tooltip("M DA:Q", format=",.2f")])
            hover = alt.selection_point(fields=["month"], nearest=True, on="pointerover", empty=False)
            pts = alt.Chart(cd).mark_point(size=80, filled=True, color=ACCENT).encode(
                x="month:Q", y="M DA:Q", opacity=alt.condition(hover, alt.value(1), alt.value(0)),
                tooltip=[alt.Tooltip("month:Q"), alt.Tooltip("M DA:Q", format=",.2f")]).add_params(hover)
            zero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color=MUTED, strokeWidth=1).encode(y="y:Q")
            layers = [zero, line, pts]
            if not never and o["payback_m"] <= CAP:
                pb = pd.DataFrame({"month": [o["payback_m"]], "M DA": [0.0], "t": [f"payback {o['payback_m']:.1f} mo"]})
                layers += [alt.Chart(pb).mark_point(size=110, filled=True, color=ACCENT, stroke="white", strokeWidth=2).encode(x="month:Q", y="M DA:Q"),
                           alt.Chart(pb).mark_text(align="left", dx=10, dy=16, fontSize=13, color=MUTED).encode(x="month:Q", y="M DA:Q", text="t:N")]
            st.altair_chart(alt.layer(*layers).properties(height=280), width="stretch")
        with c2:
            st.markdown("**Payback vs false-reject rate** (the trap)")
            pd_ = pd.DataFrame({"false rejects %": f_grid * 100, "payback": np.asarray(og["payback_m"], float)})
            pd_ = pd_[np.isfinite(pd_["payback"]) & (pd_["payback"] <= CAP * 3)]
            xmax = max(6.0, min(f_max * 100 + 1.0, 10.0))
            band = alt.Chart(pd.DataFrame({"a": [f_max * 100], "b": [xmax]})).mark_rect(color=CRIT, opacity=0.10, clip=True).encode(
                x=alt.X("a:Q", scale=alt.Scale(domain=[0, xmax], nice=False)), x2="b:Q")
            band_t = alt.Chart(pd.DataFrame({"a": [xmax], "y": [CAP * 0.95], "t": ["never pays back →"]})).mark_text(
                align="right", dx=-4, fontSize=12, color=CRIT).encode(x="a:Q", y="y:Q", text="t:N")
            pl = alt.Chart(pd_).mark_line(color=ACCENT, strokeWidth=2, clip=True).encode(
                x=alt.X("false rejects %:Q", title="false-reject rate (%)", scale=alt.Scale(domain=[0, xmax], nice=False)),
                y=alt.Y("payback:Q", title="payback (months)", scale=alt.Scale(domain=[0, CAP], nice=False)),
                tooltip=[alt.Tooltip("false rejects %:Q", format=".2f"), alt.Tooltip("payback:Q", format=".1f", title="months")])
            hov2 = alt.selection_point(fields=["false rejects %"], nearest=True, on="pointerover", empty=False)
            pts2 = alt.Chart(pd_[pd_["payback"] <= CAP]).mark_point(size=80, filled=True, color=ACCENT).encode(
                x="false rejects %:Q", y="payback:Q", opacity=alt.condition(hov2, alt.value(1), alt.value(0)),
                tooltip=[alt.Tooltip("false rejects %:Q", format=".2f"), alt.Tooltip("payback:Q", format=".1f", title="months")]).add_params(hov2)
            layers = [band, band_t, pl, pts2]
            if not never and o["payback_m"] <= CAP:
                cur = pd.DataFrame({"false rejects %": [fpr * 100], "payback": [o["payback_m"]], "t": ["you are here"]})
                layers += [alt.Chart(cur).mark_point(size=110, filled=True, color=ACCENT, stroke="white", strokeWidth=2).encode(x="false rejects %:Q", y="payback:Q"),
                           alt.Chart(cur).mark_text(align="left", dx=10, dy=16, fontSize=13, color=MUTED).encode(x="false rejects %:Q", y="payback:Q", text="t:N")]
            st.altair_chart(alt.layer(*layers).properties(height=280), width="stretch")

        st.caption("Per converting line. Camera on the sheet at the rewinder; only the defective roll is ejected. "
                   "Numbers and sources: roi/roi_model.xlsx. Tags: [SOURCE Sx], [ASSUMPTION], [ESTIMATE].")

    # ================================================================ details (folded)
    with st.expander("Scenarios: pessimistic, expected, optimistic"):
        t0 = rc.bom_totals(bom0, inputs["Expected"])
        rows = []
        for name in rc.SCEN:
            r = rc.compute(inputs[name], t0["total"], t0["hw"])
            rows.append((name, r))
        rows.append(("Your settings", o))
        st.dataframe(pd.DataFrame([{
            "Case": n, "Recall": f"{float(r['r_ai']):.1%}", "False rejects": f"{float(r['fpr']):.2%}",
            "Rolls ejected per detection": f"{inputs[n]['rej_rolls'] if n in inputs else x['rej_rolls']:.0f}",
            "CAPEX": M(float(r["capex"])), "Net/yr": M(float(r["net"])), "Payback": pb_txt(float(r["payback_m"])),
            "3-yr net": M(float(r["net3"]))} for n, r in rows]).set_index("Case"), width="stretch")
        st.caption("Pessimistic rejects the whole log (24 rolls) and runs at 1% false rejects, so it never pays back. "
                   "Ejecting only the defective roll is what makes the business case.")

    with st.expander("Where the money comes from"):
        parts = pd.DataFrame({"item": ["A. Complaints avoided", "B. Drift waste cut early", "C. False rejects", "D. Labour", "OPEX", "Net"],
                              "v": [o["A"], o["B"], o["C"], o["D"], -o["opex"], o["net"]]})
        parts = parts[(parts["v"] != 0) | (parts["item"] == "Net")]
        parts["M DA/yr"] = parts["v"] * n_lines / 1e6
        parts["sign"] = np.where(parts["v"] >= 0, "gain", "cost")
        st.altair_chart(alt.Chart(parts).mark_bar(cornerRadiusEnd=4, height=18).encode(
            y=alt.Y("item:N", sort=None, title=None, axis=alt.Axis(labelLimit=240)),
            x=alt.X("M DA/yr:Q", title="M DA per year"),
            color=alt.Color("sign:N", scale=alt.Scale(domain=["gain", "cost"], range=[ACCENT, CRIT]), legend=None),
            tooltip=["item", alt.Tooltip("M DA/yr:Q", format=",.2f")]).properties(height=200), width="stretch")
        be = o["be_compl_strict"]
        st.markdown(f"Complaints alone would need **{be:,.0f} avoided a year** to pay back in 12 months; one line gets about "
                    f"**{o['compl_base']:,.0f}** [Essity 2.6/kt, S3]. The drift-waste saving carries the rest.")

    with st.expander("Payback vs the model's detection threshold"):
        ts = np.unique(np.quantile(sc, np.linspace(0, 1, 300)))
        P = sc[None, :] >= ts[:, None]
        r_arr = (P & (y == 1)).sum(1) / max((y == 1).sum(), 1)
        f_arr = (P & (y == 0)).sum(1) / max((y == 0).sum(), 1)
        ot = rc.compute(x, tot["total"], tot["hw"], r_ai=r_arr, fpr_ai=f_arr, cost_compl=cost_c)
        pbt = np.asarray(ot["payback_m"], float)
        best = int(np.argmax(ot["net"]))
        td = pd.DataFrame({"threshold": ts, "payback": pbt, "recall": r_arr * 100, "fr": f_arr * 100})
        td = td[np.isfinite(td["payback"]) & (td["payback"] <= CAP)]
        if len(td):
            ch = alt.Chart(td).mark_line(color=ACCENT, strokeWidth=2).encode(
                x=alt.X("threshold:Q", scale=alt.Scale(zero=False)), y=alt.Y("payback:Q", title="payback (months)"),
                tooltip=[alt.Tooltip("threshold:Q", format=".3f"), alt.Tooltip("payback:Q", format=".1f"),
                         alt.Tooltip("recall:Q", format=".1f", title="recall %"), alt.Tooltip("fr:Q", format=".2f", title="false rejects %")])
            rule = alt.Chart(pd.DataFrame({"t": [thr]})).mark_rule(color=MUTED, strokeDash=[4, 3]).encode(x="t:Q")
            st.altair_chart((ch + rule).properties(height=240), width="stretch")
        st.markdown(f"Best threshold **{ts[best]:.3f}**: recall {r_arr[best]:.1%}, false rejects {f_arr[best]:.2%}, "
                    f"payback {pb_txt(pbt[best])}. Dashed line = the tab 3 threshold. Scores: {scores_src}.")
        if "stand-in" in scores_src:
            st.caption("These are stand-in scores, not a real model. Upload scores.csv in tab 3 for the real curve.")

    with st.expander("Sources"):
        st.markdown("\n".join(f"- **{k}** [{n}]({u})" for k, (n, u) in sources.items()))
        st.markdown("- Official FX 3 Dec 2026: [Bank of Algeria](https://www.bank-of-algeria.dz/taux-de-change-journalier/)")
