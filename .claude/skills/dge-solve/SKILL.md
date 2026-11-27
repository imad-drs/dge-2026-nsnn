---
name: dge-solve
description: Run the team's full 7-step workflow (Frame, Split, Research, Estimate, Decide, Proof, Pitch) on a new engineering challenge. Use when the user pastes a challenge brief or says "start the challenge", "solve this problem", or "run the workflow".
---

# DGE solve: full workflow orchestrator

Follow `workflow/WORKFLOW.md`. This skill keeps the order, the timeboxes and the files.

## Setup (first 2 minutes)
1. Ask for: the brief, total time available, deliverable format, pitch length. If unknown, assume 8 hours and say so.
2. Create `work/<short-problem-name>/` and copy the templates from `workflow/templates/` into it.
3. Compute the timebox schedule (step shares: 10/3/15/10/12/30/20 %). Print it with clock times if the user gives the start time.

## Run the steps
For each step, produce the output file, then print a 3-line summary and "Next: <step>".
1. **Frame** → `problem-brief.md` (use the `problem-framing` skill / `problem-framer` agent).
2. **Split** → `task-board.md` (use `task-splitter`). Roles only, no names unless given.
3. **Research** → `research-log.md` (use `research-sprint`; delegate to `research-scout` and `chemistry-process` agents in parallel when possible).
4. **Estimate** → `baseline.md` with Fermi numbers (use `fermi-estimate`, `co2-quick-estimate`, `calc/dge_calcs.py`).
5. **Decide** → `options-matrix.md` (use `options-matrix`). Announce the **freeze**.
6. **Proof** → `proof/` folder: calcs, code, charts, architecture, business case (use `feasibility-calcs`, engineering agents, `business-economist`).
7. **Pitch** → `pitch-outline.md` + script + Q&A (use `pitch-builder`, `pitch-coach`, `pptx` skill if slides are wanted).

After steps 1, 5 and 6, run the `devils-advocate-judge` agent and list the top 3 fixes.

## Rules
- Tag every number: [SOURCE] / [ASSUMPTION] / [ESTIMATE].
- If the user is behind schedule, cut scope in steps 3–6, never in step 7.
- Keep a running `decisions.md`: time, decision, why.
