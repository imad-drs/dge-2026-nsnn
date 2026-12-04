"""Builds roi/roi_model.xlsx (live formulas). Run: python roi/build_roi_model.py
Then recalc (LibreOffice) so cached values exist: see roi/README.md.
Edit numbers in the workbook (blue cells), or here and rebuild.
"""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = Path(__file__).with_name("roi_model.xlsx")
F = "Arial"
BLUE = Font(name=F, color="0000FF")
BLK = Font(name=F)
BOLD = Font(name=F, bold=True)
H1 = Font(name=F, bold=True, size=14)
HDR_FILL = PatternFill("solid", fgColor="DDEBF7")
INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")
KEY_FILL = PatternFill("solid", fgColor="E2EFDA")
thin = Side(style="thin", color="BFBFBF")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")

wb = Workbook()

# ---------------------------------------------------------------- sources
SRC = {
    "S1": ("Dini, Rahtu, Mettänen (Tampere/Procemex), Anomaly detection on running paper web, VISAPP 2024",
           "https://scitepress.org/publishedPapers/2024/124062/pdf/index.html",
           "Back camera: FPR 0.09%, FNR 2.85% (recall 97.15%); front camera FNR 47% (bad lighting)"),
    "S2": ("Zhang et al., Improved YOLOv8n for printing defects on paper products, Forests 16(12):1818, 2025",
           "https://www.mdpi.com/1999-4907/16/12/1818",
           "Recall 94.3%, precision 95.1%, 100 FPS on RTX 4070"),
    "S3": ("Essity Annual & Sustainability Report 2018, note H2 Customers and consumers",
           "https://reports.essity.com/2018/annual-and-sustainability-report/financial-statements-and-notes/non-financial-notes/h2-customers-and-consumers.html",
           "Tissue complaints: 2.6 per thousand tons; Personal Care < 1 per million products"),
    "S4": ("Umbrex, Tissue converting & hygiene products industry primer (2025)",
           "https://umbrex.com/resources/industry-primers/forest-products-pulp-paper-packaging-industry-primers/tissue-converting-hygiene-products-industry-primer/",
           "Converting waste <3-5% on stable SKUs; waste & scrap 2-8% of material cost; case defects <200-500 ppm; line OEE target 70-85%"),
    "S5": ("TAPPI Tissue360, Why converting line tissue waste is desperate for a kaizen event (2021)",
           "https://tissue360.tappi.org/2021/10/19/why-converting-line-tissue-waste-is-desperate-for-a-kaizen-event/",
           "Converting efficiency 40-70%; 3-4 logs rejected at each mother-roll change, about every 45 min"),
    "S6": ("Pulmac, Improving tissue converting OEE (2024, vendor blog)",
           "https://pulmac.com/improving-tissue-converting-oee-percentage/",
           "Most converting line OEEs are 45% to low 50%; world class 80%+"),
    "S7": ("Kulkarni, A study of the quality inspection task, IJIERT 2(6), 2015 (citing Juran 1974)",
           "https://media.neliti.com/media/publications/416211-a-study-of-the-quality-inspection-task-9ec59704.pdf",
           "Human inspectors typically find about 80% of defects (Juran 1974)"),
    "S8": ("Torbeck, Statistical solutions: visual inspection, Pharmaceutical Technology, 2010",
           "https://www.pharmtech.com/view/statistical-solutions-visual-inspection-goes-viral",
           "100% visual inspection is only about 80-85% effective"),
    "S9": ("See et al., Visual Inspection Reliability Study, Sandia SAND2014-2785C (summarising SAND2012-8590 review)",
           "https://www.osti.gov/servlets/purl/1142011",
           "Error rates of 20% to 30% are common; omissions more frequent than false alarms"),
    "S10": ("Crandall & Julien, Measuring the cost of quality, IISE",
            "https://iise.org/details.aspx?id=22118",
            "Cost of poor quality in manufacturing averages ~15% of sales, range 5-35%"),
    "S11": ("Fastmarkets, European tissue jumbo roll prices flat in October (30 Oct 2026)",
            "https://www.fastmarkets.com/insights/european-tissue-jumbo-roll-prices-flat-in-october-pressure-on-prices-continues/",
            "Wood-pulp jumbo rolls for toilet tissue, ex-works Europe: EUR 1,135-1,200 per tonne"),
    "S12": ("Valmet, Perini X6 Pro converting line",
            "https://valmet.com/tissue/tissue-converting/converting-lines-for-tissue-rolls/start-up-lines-xseries/perini-x6-pro",
            "Up to 500 m/min, production capacity up to 35 logs/min"),
    "S13": ("Tissue World Magazine, Faderco increases converting capacity (Gambini)",
            "https://www.tissueworldmagazine.com/world-news/faderco-increases-converting-capacity-with-investment/",
            "Two Gambini lines at Sétif (consumer Flex 600, AfH ProFlex 600), start-up spring 2026"),
    "S14": ("TSA Algérie, Faderco veut tripler ses exportations",
            "https://www.tsa-algerie.com/faderco-le-geant-algerien-de-lhygiene-veut-tripler-ses-exportations-trois-marches-vises/",
            "Exports to reach 25% of revenue by 2028; 2,500+ containers to 20+ destinations in 2026; ~$180M revenue (2020)"),
    "S15": ("Algérie Eco, Faderco 3rd Valmet tissue line (15 Jan 2026)",
            "https://algerie-eco.com/2026/01/15/faderco-investit-dans-une-troisieme-ligne-de-production-de-papier-hygienique-avec-valmet/",
            "+65,000 t/yr, 2,200 m/min, Mostaganem; 6 production sites, 65+ production lines"),
    "S16": ("Observ'Algérie, official exchange rate (16 Nov 2026)",
            "https://observalgerie.com/2026/11/16/economie/taux-de-change-en-algerie-leuro-baisse-face-au-dinar-voici-les-cours-officiel-et-parallele/",
            "Official EUR/DZD sell 151.035"),
    "S17": ("Tunisie Numérique, Banque d'Algérie policy rate (29 Aug 2025)",
            "https://www.tunisienumerique.com/la-banque-dalgerie-abaisse-son-taux-directeur-de-25-points-de-base-pour-le-fixer-a-275/",
            "Policy rate cut to 2.75%"),
    "S18": ("Les Afriques, Salaries in Algeria 2026",
            "https://lesafriques.com/en/2026/06/smic-algeria-2026-15-all-salaries-by-sector/",
            "SNMG 24,000 DA/month; process engineer (5 yrs) 90-150k DA/month; specialist technician 50-90k DA/month"),
    "S19": ("Robotics Center store, Hikrobot MV-CS050-10GC",
            "https://www.roboticscenter.ai/store/product/hikrobot-mv-cs050-10gc/",
            "USD 990 (reference price, 5 MP GigE colour)"),
    "S20": ("Tameson, Festo VUVG 5/2 solenoid valve G1/8 (574371)",
            "https://tameson.com/products/festo-5-2-monostable-air-solenoid-valve-g1-8-700-780l-min-574371",
            "USD 91.90 excl. VAT"),
    "S21": ("NVIDIA blog, Jetson Orin Nano Super (Dec 2024)",
            "https://blogs.nvidia.com/blog/jetson-generative-ai-supercomputer",
            "USD 249, 67 INT8 TOPS (low-cost alternative to the edge PC)"),
    "S22": ("Elementary, Premium tissue brand case study",
            "https://elementaryml.com/success-stories/case-study-automated-inspection-packaging",
            "AI inspection on tissue rolls/packs 'increased yield by 27%' (vendor claim)"),
    "S23": ("Hilden (Papertech), web inspection cameras, TAPPI PaperCon 2011",
            "https://www.tappi.org/content/events/11papercon/documents/249.599.pdf",
            "Web inspection paybacks < 6 months (vendor examples)"),
    "S24": ("Fabrico, OEE for tissue converting (illustrative example)",
            "https://www.fabrico.io/blog/oee-for-tissue-converting/",
            "Illustrative line: 2,940 rejected of 147,000 rolls (2.0%), quality rate 98%"),
    "S25": ("Basler, racer 2 r2L4096-29gm line-scan camera (net list price, Dec 2026)",
            "https://www.baslerweb.com/en-us/shop/r2l4096-29gm",
            "USD 857 net list, 4k, 29 kHz line rate, GigE"),
}

# ---------------------------------------------------------------- README sheet
ws = wb.active
ws.title = "README"
lines = [
    ("Smart QC (FADERCO) — ROI model, DGE 2026", H1),
    ("", BLK),
    ("What it does: line output × defect rate × (AI recall − manual recall) → escapes, waste and false rejects avoided → DA/yr → payback, NPV, break-even.", BLK),
    ("Camera on the sheet web at the rewinder; decision per LOG; only the roll lane holding the defect is ejected after the log saw (lines already reject logs at roll changes [S5]).", BLK),
    ("", BLK),
    ("HOW TO USE", BOLD),
    ("1. Blue numbers on a yellow background are inputs. Everything in black is a formula: don't type over it.", BLK),
    ("2. Inputs has three scenario columns: Pessimistic / Expected / Optimistic. Every row has a tag and a source ID (see Sources).", BLK),
    ("3. When the vision team has test-set results: open Model_KPIs, type TP, FN, FP, TN and the latency, and set 'Use model results' to 1. The Expected column then uses OUR recall and false-reject rate.", BLK),
    ("4. Read the answer on Dashboard. Finance has the cash flows, NPV, IRR and break-even lines.", BLK),
    ("", BLK),
    ("TAGS", BOLD),
    ("[SOURCE Sx] = public figure, link in Sources.  [ASSUMPTION] = our input, change it when the coach or FADERCO gives a number.  [ESTIMATE] = calculated from sourced numbers.", BLK),
    ("FX: 135 DA/USD [ASSUMPTION, team rate]; EUR uses the official 151.0 DA/EUR [S16].", BLK),
    ("", BLK),
    ("SHAKIEST INPUTS (ask the coach first): logs/min, defect rate, how often a process drift happens and how long it runs before someone notices, cost of a customer complaint / export claim.", BOLD),
]
for i, (t, f) in enumerate(lines, 1):
    c = ws.cell(row=i, column=1, value=t)
    c.font = f
ws.column_dimensions["A"].width = 150

# ---------------------------------------------------------------- Inputs sheet
inp = wb.create_sheet("Inputs")
hdr = ["Key", "Input", "Pessimistic", "Expected", "Optimistic", "Unit", "Tag", "Source / note"]
for j, h in enumerate(hdr, 1):
    c = inp.cell(row=1, column=j, value=h); c.font = BOLD; c.fill = HDR_FILL; c.border = BOX
widths = [16, 46, 14, 14, 14, 14, 16, 90]
for j, w in enumerate(widths, 1):
    inp.column_dimensions[get_column_letter(j)].width = w

ROWS = {}  # key -> row number in Inputs
INPUTS = [
    ("# Exchange rates", None),
    ("fx_usd", "DA per USD", 135, 135, 135, "DA/$", "ASSUMPTION", "Team rate from CLAUDE.md. Official EUR rate below implies ~135 at EUR/USD 1.12."),
    ("fx_eur", "DA per EUR (official)", 151.0, 151.0, 151.0, "DA/€", "SOURCE S16", "Official sell rate 151.035, 16 Nov 2026."),
    ("# Line (one converting line, camera at rewinder / log-saw infeed)", None),
    ("logs_min", "Logs per minute", 15, 20, 30, "logs/min", "ASSUMPTION", "Perini X6 Pro max is 35 logs/min [S12]; we take less so one line ≈ 20% of FADERCO output. FADERCO runs Gambini lines [S13]; ask coach for the real speed."),
    ("rolls_log", "Rolls per log", 24, 24, 24, "rolls", "ASSUMPTION", "~2.6 m log cut into ~100 mm rolls, minus trims."),
    ("kg_roll", "Mass per roll", 0.10, 0.10, 0.10, "kg", "ASSUMPTION", "2-ply, ~200 sheets."),
    ("run_hours", "Running hours per year", 4000, 4500, 5000, "h/yr", "ESTIMATE", "8,000 h available × OEE 50-63%. Converting OEE: 45-50% typical [S6], 70-85% target [S4]."),
    ("# Product value", None),
    ("jumbo_eur_t", "Jumbo (parent) roll price", 1135, 1170, 1200, "€/t", "SOURCE S11", "Wood-pulp jumbo rolls for toilet tissue, Europe, Oct 2026: €1,135-1,200/t."),
    ("uplift", "Finished-product value / jumbo value", 1.3, 1.5, 1.8, "×", "ASSUMPTION", "Converting adds core, embossing, wrap, labour, margin."),
    ("fibre_recov", "Value recovered when a log is repulped", 0.40, 0.30, 0.20, "share", "ASSUMPTION", "Broke goes back to the pulper; the fibre is reused, conversion work is lost."),
    ("# Defects and detection (the confusion-matrix rates)", None),
    ("p_def", "Share of logs with a visible defect", 0.002, 0.003, 0.01, "share", "ASSUMPTION", "Anchors: converting waste 3-5% [S4]; illustrative line rejects 2.0% of rolls [S24]; outgoing case defects 200-500 ppm [S4]."),
    ("r_manual", "Recall of TODAY's manual inspection", 0.80, 0.70, 0.50, "share", "SOURCE S7/S8/S9", "100% human inspection finds ~80% [S7], 80-85% [S8]; error rates 20-30% [S9]. Sampling at 30 logs/min catches less, hence 50% optimistic."),
    ("r_ai", "Recall of the AI system", 0.90, 0.943, 0.9715, "share", "SOURCE S2/S1", "Expected = YOLOv8n on paper products 94.3% [S2]; optimistic = 97.15% (FNR 2.85%) [S1]; pessimistic = ASSUMPTION. Replaced by Model_KPIs when switched on."),
    ("fpr_ai", "False-reject rate of the AI (good logs rejected)", 0.01, 0.005, 0.0009, "share", "SOURCE S1 / ASSUMPTION", "Optimistic = 0.09% [S1]; expected and pessimistic = ASSUMPTION. Replaced by Model_KPIs when switched on."),
    ("fp_recheck", "Share of false rejects saved by operator re-check", 0.50, 0.80, 0.90, "share", "ASSUMPTION", "Rejected rolls go to a bin; an operator checks the heatmap and puts good ones back."),
    ("rej_rolls", "Rolls rejected per detection", 24, 2, 1, "rolls", "ASSUMPTION", "Sheet camera knows the cross-direction position of the defect, so after the log saw we reject only that roll lane (+1 neighbour). Pessimistic = whole log."),
    ("recheck_s", "Operator re-check time per rejected item", 30, 30, 20, "s", "ASSUMPTION", "Look at the heatmap, keep or scrap."),
    ("# Process drift (a repeating defect from a worn blade, wrinkle, glue fault...)", None),
    ("drift_events", "Drift events per year", 15, 25, 50, "events/yr", "ASSUMPTION", "Ask the coach. 25 = about one every two weeks."),
    ("t_manual", "Minutes until manual sampling notices", 10, 15, 30, "min", "ASSUMPTION", "Half the sampling interval (e.g. a check every 30 min → 15 min on average)."),
    ("t_ai", "Minutes until the AI alarm stops it", 2, 1, 0.5, "min", "ASSUMPTION", "Alarm is immediate; time is the operator's reaction."),
    ("drift_share", "Share of logs defective during a drift", 0.5, 0.8, 1.0, "share", "ASSUMPTION", ""),
    ("# Complaints and claims", None),
    ("compl_kt", "Customer complaints per 1,000 t", 2.6, 2.6, 2.6, "per kt", "SOURCE S3", "Essity tissue, 2018. A world leader's rate; FADERCO's is unknown."),
    ("export_share", "Share of complaints from export customers", 0.05, 0.10, 0.25, "share", "ASSUMPTION", "Today below the 25%-of-revenue export target for 2028 [S14]; optimistic = that target."),
    ("cost_dom", "Cost of one domestic complaint", 3000, 5000, 10000, "DA", "ASSUMPTION", "Replacement product, transport, quality investigation time."),
    ("cost_exp", "Cost of one export claim", 200000, 500000, 1000000, "DA", "ASSUMPTION", "Credit note on a pallet/lot, return freight, admin. Ask the coach."),
    ("# Labour (optional, off in pessimistic/expected)", None),
    ("fte", "Inspectors moved to other work (per line)", 0, 0, 2, "FTE", "ASSUMPTION", "We pitch redeployment, not job cuts."),
    ("salary", "Inspector / technician salary", 70000, 70000, 70000, "DA/month", "SOURCE S18", "Specialist technician 50-90k DA/month [S18]."),
    ("load", "Employer load factor", 1.3, 1.3, 1.3, "×", "ASSUMPTION", "Social charges, bonuses."),
    ("# Deployment cost and finance", None),
    ("capex_mult", "CAPEX multiplier on the BOM total", 1.3, 1.0, 0.85, "×", "ASSUMPTION", "Price risk on imports and integration."),
    ("landed", "Landed-cost factor for imported hardware", 1.35, 1.35, 1.35, "×", "ASSUMPTION", "Customs duty + VAT 19% + freight. Verify with FADERCO purchasing."),
    ("contingency", "Contingency on CAPEX", 0.15, 0.15, 0.15, "share", "ASSUMPTION", ""),
    ("eng_salary", "Engineer salary (integration)", 120000, 120000, 120000, "DA/month", "SOURCE S18", "Process engineer, 5 yrs: 90-150k DA/month [S18]."),
    ("work_days", "Working days per month", 22, 22, 22, "days", "ASSUMPTION", ""),
    ("maint_pct", "Maintenance + spares per year", 0.10, 0.10, 0.10, "% of hardware", "ASSUMPTION", ""),
    ("upkeep_days", "Model upkeep (re-labelling, retraining)", 15, 12, 8, "engineer-days/yr", "ASSUMPTION", ""),
    ("power_kw", "Power draw of the station", 0.6, 0.6, 0.6, "kW", "ASSUMPTION", "PC + lights + cameras."),
    ("tariff", "Electricity price", 5, 5, 5, "DA/kWh", "ASSUMPTION", "Industrial tariff; small item either way."),
    ("years", "Analysis horizon", 5, 5, 5, "years", "ASSUMPTION", "Typical life of an edge PC/camera."),
    ("disc", "Discount rate", 0.12, 0.10, 0.08, "per yr", "ASSUMPTION", "Bank of Algeria policy rate 2.75% [S17] + project risk premium."),
    ("n_lines", "Lines for the scale-up view", 3, 3, 3, "lines", "ASSUMPTION", "Pilot = 1 line. FADERCO has 65+ production lines group-wide [S15]."),
    ("faderco_t", "FADERCO tissue output (reference)", 60000, 60000, 60000, "t/yr", "ASSUMPTION", "Sétif 30 kt + 30 kt extension (CONTEXT.md); used only as a cross-check."),
]
r = 2
for item in INPUTS:
    if item[1] is None:
        c = inp.cell(row=r, column=1, value=item[0][2:]); c.font = BOLD
        inp.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
        r += 1
        continue
    key, label, p, e, o, unit, tag, note = item
    ROWS[key] = r
    vals = [key, label, p, e, o, unit, tag, note]
    for j, v in enumerate(vals, 1):
        c = inp.cell(row=r, column=j, value=v)
        c.border = BOX
        c.font = BLK
        if j in (3, 4, 5):
            c.font = BLUE; c.fill = INPUT_FILL
            if unit in ("share", "per yr", "% of hardware"):
                c.number_format = "0.00%"
            elif isinstance(v, float) and v < 10:
                c.number_format = "0.00"
            else:
                c.number_format = "#,##0"
        if j == 8:
            c.alignment = WRAP
    r += 1
inp.freeze_panes = "C2"


def I(key, col):
    """Absolute ref to an input for scenario column letter col (C/D/E)."""
    return f"Inputs!${col}${ROWS[key]}"


# ---------------------------------------------------------------- Model_KPIs sheet
mk = wb.create_sheet("Model_KPIs")
mk.column_dimensions["A"].width = 52
mk.column_dimensions["B"].width = 16
mk.column_dimensions["C"].width = 80
mk["A1"] = "Paste the vision team's test-set results here"; mk["A1"].font = H1
mk["A2"] = "The numbers below are an EXAMPLE (not our results). Replace them, then set the switch to 1."; mk["A2"].font = Font(name=F, italic=True, color="C00000")
rows_mk = [
    ("Use model results in the Expected scenario? (1 = yes, 0 = no)", 0, "Switch", "use"),
    ("TP: defective items flagged defective", 47, "count, test set", "tp"),
    ("FN: defective items passed as good (escapes!)", 3, "count, test set", "fn"),
    ("FP: good items rejected (false rejects)", 2, "count, test set", "fp"),
    ("TN: good items passed", 448, "count, test set", "tn"),
    ("Latency per image, measured on the demo laptop", 10, "ms. Example = 100 FPS YOLOv8n [S2]", "lat"),
    ("Images per log (cameras per station)", 2, "images", "img"),
]
MK = {}
for i, (lab, val, note, k) in enumerate(rows_mk, 4):
    mk.cell(row=i, column=1, value=lab).font = BLK
    c = mk.cell(row=i, column=2, value=val); c.font = BLUE; c.fill = INPUT_FILL; c.border = BOX
    mk.cell(row=i, column=3, value=note).font = BLK
    MK[k] = f"Model_KPIs!$B${i}"
calc_mk = [
    ("Recall = TP / (TP + FN)", f"=IFERROR({MK['tp']}/({MK['tp']}+{MK['fn']}),0)", "0.0%", "recall", "Top jury KPI. Share of real defects we catch."),
    ("False-reject rate = FP / (FP + TN)", f"=IFERROR({MK['fp']}/({MK['fp']}+{MK['tn']}),0)", "0.00%", "fpr", "Share of good products we throw away."),
    ("Precision = TP / (TP + FP)", f"=IFERROR({MK['tp']}/({MK['tp']}+{MK['fp']}),0)", "0.0%", "prec", "When we reject, how often we're right."),
    ("Accuracy = (TP + TN) / all", f"=IFERROR(({MK['tp']}+{MK['tn']})/({MK['tp']}+{MK['fn']}+{MK['fp']}+{MK['tn']}),0)", "0.0%", "acc", "Misleading alone: defects are rare."),
    ("F1 score", f"=IFERROR(2*B14*B13/(B14+B13),0)", "0.000", "f1", ""),
    ("Latency per log (ms)", f"={MK['lat']}*{MK['img']}", "0", "latlog", "Images processed one after the other on one PC (worst case)."),
    ("Time budget per log at Expected speed (ms)", f"=60000/{I('logs_min','D')}", "0", "budget", "60,000 ms / logs per minute."),
    ("Latency uses this share of the budget", "=IFERROR(B17/B18,0)", "0.0%", "lat_share", "Must stay well under 100%."),
]
for i, (lab, f, fmt, k, note) in enumerate(calc_mk, 12):
    mk.cell(row=i, column=1, value=lab).font = BOLD
    c = mk.cell(row=i, column=2, value=f); c.number_format = fmt; c.border = BOX; c.font = BLK
    mk.cell(row=i, column=3, value=note).font = BLK
    MK[k] = f"Model_KPIs!$B${i}"
assert mk["A13"].value.startswith("False") and mk["A14"].value.startswith("Precision")
# fix F1 refs: precision B14, recall B12
mk["B16"] = "=IFERROR(2*B14*B12/(B14+B12),0)"


def RAI(col):
    if col == "D":
        return f"IF({MK['use']}=1,{MK['recall']},{I('r_ai','D')})"
    return I("r_ai", col)


def FAI(col):
    if col == "D":
        return f"IF({MK['use']}=1,{MK['fpr']},{I('fpr_ai','D')})"
    return I("fpr_ai", col)


# ---------------------------------------------------------------- Calc sheet (savings)
cs = wb.create_sheet("Savings")
for j, w in enumerate([8, 58, 18, 18, 18, 14, 70], 1):
    cs.column_dimensions[get_column_letter(j)].width = w
for j, h in enumerate(["#", "Line item (per line, per year)", "Pessimistic", "Expected", "Optimistic", "Unit", "How it's computed"], 1):
    c = cs.cell(row=1, column=j, value=h); c.font = BOLD; c.fill = HDR_FILL; c.border = BOX

CR = {}
calc_rows = [
    ("# Volume", None),
    ("logs", "Logs produced", lambda c: f"={I('logs_min',c)}*60*{I('run_hours',c)}", "#,##0", "logs/yr", "logs/min × 60 × running hours"),
    ("rolls", "Rolls produced", lambda c: f"={c}{{logs}}*{I('rolls_log',c)}", "#,##0", "rolls/yr", ""),
    ("tonnes", "Tonnes produced", lambda c: f"={c}{{rolls}}*{I('kg_roll',c)}/1000", "#,##0", "t/yr", "Cross-check against FADERCO total below"),
    ("share_fad", "Share of FADERCO's 60 kt", lambda c: f"={c}{{tonnes}}/{I('faderco_t',c)}", "0%", "share", "One line should be a fraction of the total"),
    ("log_val", "Value of one log (finished product)", lambda c: f"={I('rolls_log',c)}*{I('kg_roll',c)}/1000*{I('jumbo_eur_t',c)}*{I('fx_eur',c)}*{I('uplift',c)}", "#,##0", "DA/log", "mass × jumbo €/t × DA/€ × uplift"),
    ("loss_log", "Loss when a log is scrapped", lambda c: f"={c}{{log_val}}*(1-{I('fibre_recov',c)})", "#,##0", "DA/log", "value × (1 − fibre recovered)"),
    ("# Confusion matrix on one year of production", None),
    ("defects", "Defective logs produced", lambda c: f"={c}{{logs}}*{I('p_def',c)}", "#,##0", "logs/yr", "logs × defect rate"),
    ("good", "Good logs produced", lambda c: f"={c}{{logs}}-{c}{{defects}}", "#,##0", "logs/yr", ""),
    ("r_ai_used", "AI recall used", lambda c: f"={RAI(c)}", "0.0%", "share", "Expected switches to Model_KPIs when its switch = 1"),
    ("fpr_used", "AI false-reject rate used", lambda c: f"={FAI(c)}", "0.00%", "share", "Same"),
    ("tp", "TP: defects caught by AI", lambda c: f"={c}{{defects}}*{c}{{r_ai_used}}", "#,##0", "logs/yr", "defects × recall"),
    ("fn", "FN: defects escaping AI", lambda c: f"={c}{{defects}}-{c}{{tp}}", "#,##0", "logs/yr", "defects × (1 − recall)"),
    ("fp", "FP: good logs rejected by AI", lambda c: f"={c}{{good}}*{c}{{fpr_used}}", "#,##0", "logs/yr", "good × false-reject rate"),
    ("tn", "TN: good logs passed", lambda c: f"={c}{{good}}-{c}{{fp}}", "#,##0", "logs/yr", ""),
    ("fn_manual", "Escapes TODAY (manual inspection)", lambda c: f"={c}{{defects}}*(1-{I('r_manual',c)})", "#,##0", "logs/yr", "defects × (1 − manual recall)"),
    ("esc_avoided", "Escapes avoided by the AI", lambda c: f"={c}{{fn_manual}}-{c}{{fn}}", "#,##0", "logs/yr", "escapes today − escapes with AI"),
    ("esc_red", "Escape reduction", lambda c: f"=IFERROR({c}{{esc_avoided}}/{c}{{fn_manual}},0)", "0%", "share", "1 − (1 − AI recall)/(1 − manual recall)"),
    ("# A. Complaints and export claims avoided", None),
    ("compl_base", "Complaints per year today", lambda c: f"={c}{{tonnes}}/1000*{I('compl_kt',c)}", "#,##0.0", "per yr", "tonnes × Essity rate [S3]"),
    ("compl_avoid", "Complaints avoided", lambda c: f"={c}{{compl_base}}*{c}{{esc_red}}", "#,##0.0", "per yr", "assumes complaints scale with escapes"),
    ("cost_compl", "Average cost of one complaint", lambda c: f"=(1-{I('export_share',c)})*{I('cost_dom',c)}+{I('export_share',c)}*{I('cost_exp',c)}", "#,##0", "DA", "domestic/export mix"),
    ("A", "A. Savings from complaints and claims", lambda c: f"={c}{{compl_avoid}}*{c}{{cost_compl}}", "#,##0", "DA/yr", ""),
    ("# B. Waste cut by catching drifts early", None),
    ("logs_drift", "Defective logs no longer produced", lambda c: f"={I('drift_events',c)}*MAX(0,{I('t_manual',c)}-{I('t_ai',c)})*{I('logs_min',c)}*{I('drift_share',c)}", "#,##0", "logs/yr", "events × minutes saved × logs/min × share defective"),
    ("t_drift", "Same, in tonnes", lambda c: f"={c}{{logs_drift}}*{I('rolls_log',c)}*{I('kg_roll',c)}/1000", "#,##0.0", "t/yr", ""),
    ("waste_cut", "Same, as share of line output", lambda c: f"={c}{{t_drift}}/{c}{{tonnes}}", "0.00%", "share", "compare: converting waste 3-5% [S4]"),
    ("B", "B. Savings from waste cut", lambda c: f"={c}{{logs_drift}}*{c}{{loss_log}}", "#,##0", "DA/yr", ""),
    ("# C. Cost of false rejects (negative)", None),
    ("loss_rej", "Loss per false reject (rolls rejected × loss per roll)", lambda c: f"={c}{{loss_log}}/{I('rolls_log',c)}*{I('rej_rolls',c)}", "#,##0", "DA", "only the defect's roll lane is ejected"),
    ("fp_lost", "False rejects actually scrapped", lambda c: f"={c}{{fp}}*(1-{I('fp_recheck',c)})", "#,##0", "per yr", "FP × (1 − re-check)"),
    ("C", "C. Cost of false rejects", lambda c: f"=-{c}{{fp_lost}}*{c}{{loss_rej}}", "#,##0", "DA/yr", ""),
    ("recheck_h", "Operator re-check hours (all rejects TP + FP)", lambda c: f"=({c}{{tp}}+{c}{{fp}})*{I('recheck_s',c)}/3600", "#,##0", "h/yr", "goes into OPEX on Finance"),
    ("# D. Labour redeployed (optional)", None),
    ("D", "D. Inspector time freed", lambda c: f"={I('fte',c)}*{I('salary',c)}*{I('load',c)}*12", "#,##0", "DA/yr", "FTE × salary × load × 12"),
    ("# Total", None),
    ("gross", "Gross savings A + B + C + D", lambda c: f"={c}{{A}}+{c}{{B}}+{c}{{C}}+{c}{{D}}", "#,##0", "DA/yr", ""),
    ("fp_cost_01", "Cost of each +0.1 pt of false-reject rate", lambda c: f"={c}{{good}}*0.001*(1-{I('fp_recheck',c)})*{c}{{loss_rej}}+{c}{{good}}*0.001*{I('recheck_s',c)}/3600*{I('salary',c)}*{I('load',c)}*12/1800", "#,##0", "DA/yr", "scrap + re-check time; why the false-reject KPI matters"),
    ("ppm_today", "Escaped defects today (ppm of logs)", lambda c: f"={c}{{fn_manual}}/{c}{{logs}}*1e6", "#,##0", "ppm", "benchmark: case defects < 200-500 ppm [S4]"),
    ("ppm_ai", "Escaped defects with AI (ppm of logs)", lambda c: f"={c}{{fn}}/{c}{{logs}}*1e6", "#,##0", "ppm", ""),
]
r = 2
pending = []
for item in calc_rows:
    if item[1] is None:
        c = cs.cell(row=r, column=1, value=item[0][2:]); c.font = BOLD; c.fill = KEY_FILL
        cs.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
        r += 1
        continue
    key, label, fn, fmt, unit, how = item
    CR[key] = r
    cs.cell(row=r, column=1, value=key).font = Font(name=F, color="808080", size=8)
    cs.cell(row=r, column=2, value=label).font = BOLD if key in ("A", "B", "C", "D", "gross") else BLK
    for col in "CDE":
        pending.append((r, col, fn(col), fmt))
    cs.cell(row=r, column=6, value=unit).font = BLK
    cs.cell(row=r, column=7, value=how).font = BLK
    r += 1
for rr, col, f, fmt in pending:
    for k, v in CR.items():
        f = f.replace("{" + k + "}", str(v))
    c = cs[f"{col}{rr}"]
    c.value = f; c.number_format = fmt; c.font = BLK; c.border = BOX
    if f.count("{"):
        raise ValueError(f)
for k in ("A", "B", "C", "D", "gross"):
    for col in "CDE":
        cs[f"{col}{CR[k]}"].font = BOLD
cs.freeze_panes = "C2"


def S(key, col):
    return f"Savings!${col}${CR[key]}"


# ---------------------------------------------------------------- BOM sheet
bm = wb.create_sheet("BOM")
bh = ["Item", "Spec / example", "Qty", "Unit price", "Currency", "Imported? (1/0)", "Unit price DA (landed)", "Total DA", "Tag", "Source / note"]
for j, h in enumerate(bh, 1):
    c = bm.cell(row=1, column=j, value=h); c.font = BOLD; c.fill = HDR_FILL; c.border = BOX
for j, w in enumerate([34, 44, 7, 12, 10, 10, 18, 16, 14, 70], 1):
    bm.column_dimensions[get_column_letter(j)].width = w
day_rate = f"{I('eng_salary','D')}*{I('load','D')}/{I('work_days','D')}"
BOM = [
    ("Line-scan camera", "Basler racer 2 r2L4096-29gm, 4k, 29 kHz, GigE (one camera, top face)", 1, 857, "USD", 1, "SOURCE S25", "4,096 px over a 2.6 m web = 0.63 mm/px; 500 m/min needs 13.1 kHz, camera does 29 kHz. Holes and tears also show in transmitted light."),
    ("Line-scan lens", "Lens for a 4k line-scan sensor", 1, 400, "USD", 1, "ASSUMPTION", "Verify on a distributor quote."),
    ("Reflected line light", "2.6 m LED line light + strobe controller", 1, 2500, "USD", 1, "ASSUMPTION", "Lighting decides recall [S1]. Get a quote (Smart Vision Lights, Basler distributor)."),
    ("Transmitted backlight", "2.6 m LED line backlight under the free span", 1, 2500, "USD", 1, "ASSUMPTION", "Shows holes, tears and thin spots through the sheet. Get a quote."),
    ("Edge AI computer", "Fanless industrial PC + RTX-class GPU", 1, 2500, "USD", 1, "ASSUMPTION", "Low-cost option: Jetson Orin Nano Super USD 249 [S21] + industrial carrier."),
    ("Reject timing controller", "STM32 Nucleo-F446RE + 24 V opto-isolated I/O board", 1, 50, "USD", 1, "ASSUMPTION", "We already own the Nucleo. In production: one digital output to the line PLC."),
    ("Trigger sensor", "Photoelectric sensor or encoder for log position", 1, 150, "USD", 1, "ASSUMPTION", ""),
    ("Solenoid valve", "Festo VUVG 5/2, G1/8, 24 V DC", 1, 91.90, "USD", 1, "SOURCE S20", ""),
    ("Reject actuator", "Pneumatic flap/pusher or air nozzle + fittings + FRL", 1, 350, "USD", 1, "ASSUMPTION", "Lines already reject logs at roll changes [S5]: reuse the existing reject gate if present (saves this line)."),
    ("Enclosure and install kit", "IP65 enclosure, mounts, cables, PoE switch, small UPS", 1, 900, "USD", 1, "ASSUMPTION", ""),
    ("Data store (NAS)", "4 TB NAS for flagged images and retraining", 1, 400, "USD", 1, "ASSUMPTION", "Feeds the monthly retraining loop."),
    ("Spares kit", "1 spare camera + lens + PC SSD image", 1, 1300, "USD", 1, "ASSUMPTION", "Keeps the line running if a part fails."),
    ("Integration labour", "2 engineers × 15 days, done during a planned line stop", 30, None, "DA", 0, "ESTIMATE", "Day rate = engineer salary [S18] × load / working days. No lost production: install in a planned stop."),
    ("Data collection + model tuning on site", "Labelling real FADERCO defects, threshold tuning", 10, None, "DA", 0, "ESTIMATE", ""),
    ("Operator training", "Shift teams, reject-bin re-check routine", 2, None, "DA", 0, "ESTIMATE", ""),
]
r = 2
first = r
for item, spec, q, up, cur, imp, tag, note in BOM:
    vals = [item, spec, q, up if up is not None else f"={day_rate}", cur, imp]
    for j, v in enumerate(vals, 1):
        c = bm.cell(row=r, column=j, value=v); c.border = BOX
        c.font = BLUE if j in (3, 4, 6) and not (j == 4 and up is None) else BLK
        if j in (3, 4, 6) and not (j == 4 and up is None):
            c.fill = INPUT_FILL
        if j == 4:
            c.number_format = "#,##0.00" if cur == "USD" else "#,##0"
    fx = f"IF(E{r}=\"USD\",{I('fx_usd','D')},IF(E{r}=\"EUR\",{I('fx_eur','D')},1))"
    bm.cell(row=r, column=7, value=f"=D{r}*{fx}*IF(F{r}=1,{I('landed','D')},1)").number_format = "#,##0"
    bm.cell(row=r, column=8, value=f"=C{r}*G{r}").number_format = "#,##0"
    bm.cell(row=r, column=9, value=tag)
    c = bm.cell(row=r, column=10, value=note); c.alignment = WRAP
    for j in (7, 8, 9):
        bm.cell(row=r, column=j).border = BOX; bm.cell(row=r, column=j).font = BLK
    r += 1
last = r - 1
hw_last = first + sum(1 for b in BOM if b[4] != "DA") - 1  # hardware rows come first
BMR = {}
summary = [
    ("hw", "Hardware (landed)", f"=SUM(H{first}:H{hw_last})"),
    ("lab", "Labour", f"=SUM(H{hw_last+1}:H{last})"),
    ("cont", "Contingency", f"=(H{r+1}+H{r+2})*{I('contingency','D')}"),
    ("tot", "CAPEX per inspection station (1 line), Expected", f"=H{r+1}+H{r+2}+H{r+3}"),
]
r += 1
for k, lab, f in summary:
    bm.cell(row=r, column=7, value=lab).font = BOLD
    c = bm.cell(row=r, column=8, value=f); c.number_format = "#,##0"; c.font = BOLD; c.border = BOX
    BMR[k] = f"BOM!$H${r}"
    r += 1
bm.cell(row=r + 1, column=1, value="Blue = input. Prices in USD are converted at Inputs fx_usd and multiplied by the landed-cost factor. The CAPEX multiplier on Inputs scales this total per scenario.").font = Font(name=F, italic=True)

# ---------------------------------------------------------------- Finance sheet
fn_ = wb.create_sheet("Finance")
for j, w in enumerate([58, 18, 18, 18, 14, 60], 1):
    fn_.column_dimensions[get_column_letter(j)].width = w
for j, h in enumerate(["Per line", "Pessimistic", "Expected", "Optimistic", "Unit", "Note"], 1):
    c = fn_.cell(row=1, column=j, value=h); c.font = BOLD; c.fill = HDR_FILL; c.border = BOX
# map Finance cols B,C,D -> scenario cols C,D,E
SC = {"B": "C", "C": "D", "D": "E"}
FR = {}
fin_rows = [
    ("capex", "CAPEX (deployment cost)", lambda b, s: f"={BMR['tot']}*{I('capex_mult',s)}", "#,##0", "DA", "BOM total × scenario multiplier"),
    ("opex", "OPEX (maintenance, upkeep, power)", lambda b, s: f"={BMR['hw']}*{I('capex_mult',s)}*{I('maint_pct',s)}+{I('upkeep_days',s)}*{I('eng_salary',s)}*{I('load',s)}/{I('work_days',s)}+{I('power_kw',s)}*{I('run_hours',s)}*{I('tariff',s)}+{S('recheck_h',s)}/1800*{I('salary',s)}*{I('load',s)}*12", "#,##0", "DA/yr", "incl. operator re-check of the reject bin (1,800 h = 1 FTE)"),
    ("gross", "Gross savings (from Savings)", lambda b, s: f"={S('gross',s)}", "#,##0", "DA/yr", ""),
    ("net", "Net savings per year", lambda b, s: f"={b}{{gross}}-{b}{{opex}}", "#,##0", "DA/yr", ""),
    ("payback", "Payback", lambda b, s: f"=IF({b}{{net}}>0,{b}{{capex}}/{b}{{net}}*12,\"never\")", "0.0", "months", ""),
    ("npv", "NPV over the horizon", lambda b, s: f"=-{b}{{capex}}+{b}{{net}}*(1-(1+{I('disc',s)})^(-{I('years',s)}))/{I('disc',s)}", "#,##0", "DA", "constant net savings, end-of-year"),
    ("roi", "5-year ROI = (net × years − CAPEX) / CAPEX", lambda b, s: f"=({b}{{net}}*{I('years',s)}-{b}{{capex}})/{b}{{capex}}", "0%", "×", ""),
    ("be_compl", "Break-even: complaints to avoid in year 1 to repay CAPEX + OPEX", lambda b, s: f"=({b}{{capex}}+{b}{{opex}})/{S('cost_compl',s)}", "#,##0.0", "complaints", "with zero waste savings"),
    ("be_drift", "Break-even: drift events to catch in year 1", lambda b, s: f"=IFERROR(({b}{{capex}}+{b}{{opex}})/({S('B',s)}/{I('drift_events',s)}),0)", "#,##0.0", "events", "with zero complaint savings"),
    ("be_fpr", "Max false-reject rate before net savings hit zero", lambda b, s: f"=IFERROR(MAX(0,{S('A',s)}+{S('B',s)}+{S('D',s)}-{b}{{opex}})/({S('good',s)}*((1-{I('fp_recheck',s)})*{S('loss_rej',s)}+{I('recheck_s',s)}/3600*{I('salary',s)}*{I('load',s)}*12/1800)),0)", "0.00%", "share", "model must stay below this (0 = loses money even with no false rejects)"),
    ("capex_n", "Scale-up: CAPEX for N lines", lambda b, s: f"={b}{{capex}}*{I('n_lines',s)}", "#,##0", "DA", ""),
    ("net_n", "Scale-up: net savings for N lines", lambda b, s: f"={b}{{net}}*{I('n_lines',s)}", "#,##0", "DA/yr", ""),
    ("# Cash flows (for IRR)", None, None, None, None, None),
    ("cf0", "Year 0", lambda b, s: f"=-{b}{{capex}}", "#,##0", "DA", ""),
] + [
    (f"cf{y}", f"Year {y}", (lambda yy: (lambda b, s: f"=IF({yy}<={I('years',s)},{b}{{net}},0)"))(y), "#,##0", "DA", "")
    for y in range(1, 6)
] + [
    ("irr", "IRR", lambda b, s: f"=IFERROR(IRR({b}{{cf0}}:{b}{{cf5}}),\"n/a\")", "0%", "per yr", ""),
]
r = 2
pend = []
for key, lab, fnc, fmt, unit, note in fin_rows:
    if lab is None:
        c = fn_.cell(row=r, column=1, value=key[2:]); c.font = BOLD; c.fill = KEY_FILL
        r += 1
        continue
    FR[key] = r
    fn_.cell(row=r, column=1, value=lab).font = BOLD if key in ("capex", "net", "payback", "npv") else BLK
    for b, s in SC.items():
        pend.append((r, b, fnc(b, s), fmt))
    fn_.cell(row=r, column=5, value=unit)
    fn_.cell(row=r, column=6, value=note)
    r += 1
for rr, b, f, fmt in pend:
    for k, v in FR.items():
        f = f.replace("{" + k + "}", str(v))
    c = fn_[f"{b}{rr}"]; c.value = f; c.number_format = fmt; c.border = BOX
    c.font = BOLD if rr in (FR["capex"], FR["net"], FR["payback"], FR["npv"]) else BLK
    assert "{" not in f, f

# ---------------------------------------------------------------- Dashboard
db = wb.create_sheet("Dashboard", 1)
db.column_dimensions["A"].width = 54
for col in "BCD":
    db.column_dimensions[col].width = 18
db["A1"] = "Smart QC — one converting line, per year"; db["A1"].font = H1
for j, h in enumerate(["", "Pessimistic", "Expected", "Optimistic"], 1):
    c = db.cell(row=3, column=j, value=h); c.font = BOLD; c.fill = HDR_FILL; c.border = BOX
dash = [
    ("AI recall used", lambda s, b: f"={S('r_ai_used',s)}", "0.0%"),
    ("AI false-reject rate used", lambda s, b: f"={S('fpr_used',s)}", "0.00%"),
    ("Escaped defects today → with AI (ppm)", lambda s, b: f"=TEXT({S('ppm_today',s)},\"#,##0\")&\" → \"&TEXT({S('ppm_ai',s)},\"#,##0\")", "@"),
    ("Escape reduction", lambda s, b: f"={S('esc_red',s)}", "0%"),
    ("A. Complaints/claims saved (DA/yr)", lambda s, b: f"={S('A',s)}", "#,##0"),
    ("B. Waste cut (DA/yr)", lambda s, b: f"={S('B',s)}", "#,##0"),
    ("C. False-reject cost (DA/yr)", lambda s, b: f"={S('C',s)}", "#,##0"),
    ("D. Labour freed (DA/yr)", lambda s, b: f"={S('D',s)}", "#,##0"),
    ("CAPEX (DA)", lambda s, b: f"=Finance!{b}{FR['capex']}", "#,##0"),
    ("Net savings (DA/yr)", lambda s, b: f"=Finance!{b}{FR['net']}", "#,##0"),
    ("Payback (months)", lambda s, b: f"=Finance!{b}{FR['payback']}", "0.0"),
    ("NPV 5 yrs (DA)", lambda s, b: f"=Finance!{b}{FR['npv']}", "#,##0"),
    ("Break-even: complaints avoided in year 1", lambda s, b: f"=Finance!{b}{FR['be_compl']}", "#,##0.0"),
    ("Max false-reject rate before ROI = 0", lambda s, b: f"=Finance!{b}{FR['be_fpr']}", "0.00%"),
    ("Each +0.1 pt of false rejects costs (DA/yr)", lambda s, b: f"={S('fp_cost_01',s)}", "#,##0"),
    ("Latency used / budget per log (Model_KPIs)", lambda s, b: f"={MK['lat_share']}", "0.0%"),
]
for i, (lab, f, fmt) in enumerate(dash, 4):
    db.cell(row=i, column=1, value=lab).font = BOLD if "Payback" in lab or "CAPEX" in lab or "Net" in lab else BLK
    for b, s in zip("BCD", "CDE"):
        c = db.cell(row=i, column=ord(b) - 64, value=f(s, b)); c.number_format = fmt; c.border = BOX; c.font = BLK
r = 4 + len(dash) + 1
db.cell(row=r, column=1, value="One line for the deck (Expected):").font = BOLD
db.cell(row=r + 1, column=1, value=(
    f"=\"CAPEX \"&TEXT(Finance!C{FR['capex']}/1e6,\"0.0\")&\" M DA per line, net savings \"&TEXT(Finance!C{FR['net']}/1e6,\"0.0\")"
    f"&\" M DA/yr, payback \"&TEXT(Finance!C{FR['payback']},\"0.0\")&\" months; pays back even if only \"&TEXT(Finance!C{FR['be_compl']},\"0\")&\" complaints are avoided.\""
)).font = Font(name=F, bold=True, color="006100")
db.cell(row=r + 3, column=1, value="Model_KPIs switch is OFF: Expected uses literature recall/FPR. Turn it on when the vision team's test results arrive.").font = Font(name=F, italic=True, color="C00000")

# ---------------------------------------------------------------- Sources
so = wb.create_sheet("Sources")
for j, h in enumerate(["ID", "Source", "What we use from it", "Link"], 1):
    c = so.cell(row=1, column=j, value=h); c.font = BOLD; c.fill = HDR_FILL; c.border = BOX
for j, w in enumerate([6, 70, 70, 80], 1):
    so.column_dimensions[get_column_letter(j)].width = w
for i, (k, (name, url, what)) in enumerate(SRC.items(), 2):
    so.cell(row=i, column=1, value=k)
    so.cell(row=i, column=2, value=name).alignment = WRAP
    so.cell(row=i, column=3, value=what).alignment = WRAP
    c = so.cell(row=i, column=4, value=url); c.hyperlink = url; c.font = Font(name=F, color="0563C1", underline="single")

for sh in wb.worksheets:
    for row in sh.iter_rows():
        for c in row:
            if c.font and c.font.name != F:
                c.font = Font(name=F, bold=c.font.bold, italic=c.font.italic, color=c.font.color, size=c.font.size)

wb.save(OUT)
print("saved", OUT)
