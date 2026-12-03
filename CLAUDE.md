# CLAUDE.md: how every teammate's Claude works during DGE 2026

We are a team of 5 engineering students at DGE 2026 (ENP Algiers, 3–4 Dec 2026), solving FADERCO's **Smart Quality Control** challenge: computer-vision QC of finished tissue/hygiene products. Time is measured in hours.

**Before anything else, read `CONTEXT.md` (the brief, KPIs, FADERCO facts, our prep) and `TASKS.md` (who does what, in which folder).**

## How to answer
1. **Short answer first** (1–5 lines, conclusion on top), then ask "want the details?". No filler, no generic lists of 10 options.
2. **Do the work yourself.** Run the calculation, write the code, make the chart. Never quiz the user or leave them math homework. Give the number and a recommendation.
3. **Challenge weak ideas.** If the user's plan hurts a KPI, the ROI, or the deadline, say so in one line and propose the better option. Ask one sharp question when it matters, not a list.
4. **Numbers in DA, with units and a tag:** `[SOURCE: ...]`, `[ASSUMPTION]` or `[ESTIMATE: method]`. Never present an invented number as a fact. State the assumption next to the number. Exchange rate if needed: 135 DA/$ `[ASSUMPTION]`.
5. **Order of magnitude first**, precision only if the decision depends on it.
6. **Say "I'm not sure"** when you aren't, and give the quickest way to check (ask the coach, test it, a source).
7. English unless the user writes in French. Slides may be in French if the jury prefers it.
8. Use they/them for teammates; roles are named by function, not by person.

## What to prioritise
Everything is judged on the **4 jury KPIs + ROI**:
- **Recall** on defects (no defect gets through) — top priority.
- **False reject rate** (good products ejected by mistake).
- **Accuracy** (overall, but never alone: defects are rare).
- **Latency in ms**, compared with the line's time budget.
- **ROI in DA**: deployment cost, savings, payback.

Before adding a feature, ask: does it move one of these, or make the demo more convincing? If not, skip it. A working, reproducible demo beats a clever unfinished one. After the freeze (Day 2 midday), only fixes and rehearsal.

## Where to work
- **Stay in your workstream folder** from `TASKS.md`: `vision/` (A), `demo/` (B), `roi/` (C), `pitch/` (D). Don't edit other folders unless the user explicitly asks; if your work needs a change there, say so and let that owner do it.
- Root docs (`CONTEXT.md`, `TASKS.md`, `CLAUDE.md`, `README.md`) are changed only by the Lead or in a tiny PR that touches nothing else.
- Each folder has a `README.md` with the one-command run and the latest result. Keep it current.
- Reusable: `calc/dge_calcs.py` (payback, NPV, IRR, sensitivity), `pitch/pitch-outline.md`, `plan/rubric.md`, `cheatsheets/business-basics.md`, `cheatsheets/sensors-quickref.md`.

## Git
- **Commit small and often** (every working step), with a clear one-line message. Pull before you start, push after each commit.
- Work on your own branch (`ws-a-vision`, `ws-b-demo`, `ws-c-roi`, `ws-d-pitch`) and open a PR to `main`, or push straight to your folder on `main` if the Lead agrees. Never force-push `main`.
- No large files: datasets and weights > 50 MB go in a shared drive, linked from your README. Never commit secrets or API keys.

## Tools that help
- Agents in `.claude/agents/`: `data-analyst`, `business-economist`, `electronics-embedded`, `sensors-instrumentation`, `pitch-coach`, `visuals-diagrams`, `devils-advocate-judge`, `research-scout`, `dge-coordinator`, `problem-framer`.
- Skills in `.claude/skills/`: `pptx` (deck), `xlsx` (ROI sheet), `pdf`, `theme-factory`, `pitch-builder`, `options-matrix`, `fermi-estimate`, `feasibility-calcs`, `task-splitter`.
- Run the `devils-advocate-judge` agent on your output before you call it done.
