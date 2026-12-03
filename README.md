# DGE 2026: FADERCO Smart Quality Control

Team repo for DGE 2026 (ENP Algiers, 3–4 Dec 2026). Challenge: automated quality control of FADERCO's finished tissue/hygiene products by computer vision.

## Start here (5 minutes)
1. `CONTEXT.md`: the brief, the 4 KPIs, what the jury rewards, FADERCO facts, our prep résumé.
2. `TASKS.md`: the 4 workstreams, owners, folders, definition of done.
3. `CLAUDE.md`: how every Claude in the team works (loaded automatically by Claude Code).
4. Open Claude Code in the repo root: `claude`. Tell it your workstream letter.

## Layout
```
CONTEXT.md   TASKS.md   CLAUDE.md   root docs (Lead only)
vision/      A: model, training notebook, KPI evaluation
demo/        B: live demo + ESP32 ejection signal
roi/         C: line architecture, cost, ROI
pitch/       D: deck, script, jury Q&A, slide style brief, pitch outline
calc/        kept for C: payback, NPV, IRR, sensitivity (dge_calcs.py)
plan/        kept for the Lead: roles, scoring rubric, event-day checklist
cheatsheets/ kept for C and B: business basics (CAPEX/OPEX/NPV), sensors quick ref, sources
.claude/     agents and skills for Claude Code
```

Earlier prep (mock challenges, FADERCO problem guide, predictive maintenance, other domains) is in git history at commit `23b15cd`.
