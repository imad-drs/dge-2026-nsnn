# DGE 2026 team kit

A prep kit and AI toolbox for a 5-person engineering team competing in **DGE (Défi des Grandes Écoles)** at ENP Algiers, 3 December 2026. It works with Claude Code, Antigravity, and any chat AI (Claude.ai, ChatGPT, Gemini), on free or paid plans.

## Start here (15 minutes)
1. Read `AGENTS.md` (team rules for every AI).
2. Read `workflow/WORKFLOW.md` (the 7-step method we use for every problem).
3. Read `plan/prep-plan.md` (what we do each day until the event).
4. Set up your tool (below) and try one agent on one question.

## What is inside
```
plan/          prep-plan (day by day), roles, first-60-minutes, event-day checklist
workflow/      WORKFLOW.md, desalination worked example, templates/
practice/      FADERCO/WellTech mock challenge (hybrid: brief + client interview), rubric, retro log
cheatsheets/   energy numbers, carbon, efficiency, desalination, solar, hydrogen,
               chemistry for engineers, sensors, Algeria context, business, sources
calc/          dge_calcs.py, dge_calcs.ipynb, dge_calcs.m
prompts/       prompt-library.md (copy-paste prompts for every step)
design/        slide master brief for the Designer
chat-apps/     agents as paste-in instructions + Claude Project setup
.claude/       agents/ and skills/ for Claude Code
.agent/        rules/ and workflows/ for Antigravity
tools/         build_agents.py, sync-skills scripts
AGENTS.md      shared instructions (read by Claude Code via CLAUDE.md, Antigravity, Codex, Cursor)
IDEAS.md       further suggestions not built yet
```

## The 12 agents
| Agent | Use it for |
|---|---|
| `dge-coordinator` | Task board, timeboxes, stand-ups, freeze point |
| `problem-framer` | Turning the brief into a measurable problem |
| `research-scout` | Fast, source-tagged research |
| `chemistry-process` | Chemistry and process engineering, explained for non-chemists |
| `electronics-embedded` | Architecture, MCU/IoT, power electronics, control, simulation |
| `sensors-instrumentation` | Sensor choice, measurement chains, monitoring and MRV |
| `energy-carbon` | Energy balances, renewables sizing, CO2 footprint, abatement |
| `data-analyst` | Python/MATLAB models, charts, sensitivity |
| `business-economist` | CAPEX/OPEX, payback, NPV, business model, funding |
| `pitch-coach` | Storyline, script, Q&A, rehearsal |
| `visuals-diagrams` | Diagram specs and drafts for the Designer |
| `devils-advocate-judge` | Scores your work against the rubric and attacks it |

## Skills
Custom: `dge-solve` (runs the full workflow), `problem-framing`, `task-splitter`, `research-sprint`, `fermi-estimate`, `co2-quick-estimate`, `feasibility-calcs`, `options-matrix`, `pitch-builder`.
From Anthropic's open skills (Apache 2.0, licence files included): `skill-creator` (make new skills), `pptx`, `xlsx`, `pdf`, `theme-factory`.

## Set up your tool

**Claude Code** (Pro users)
```powershell
cd dge-2026-kit
claude
```
Agents and skills load automatically. Try: `use the chemistry-process agent to explain reverse osmosis` or `/dge-solve`.

**Antigravity**
Open the folder as a workspace. Run once: `powershell -ExecutionPolicy Bypass -File tools\sync-skills.ps1`. Then use `/dge-solve`, `/first-60-minutes`, `/red-team`, `/use-agent`.

**Any chat AI (free plans included)**
Open `chat-apps/README.md`. Paste an agent file from `chat-apps/agents/` as instructions or as your first message. Use `prompts/prompt-library.md` for each step.

**Claude.ai Pro**
Follow `chat-apps/claude-project-setup.md` to make a shared-knowledge Project.

**Python**
```powershell
python calc\dge_calcs.py
pip install matplotlib jupyter   # for the notebook
```

## Roles
Roles are functions, not people: Lead, Researcher, Analyst, Engineer (systems/electronics), Engineer (sensors/instrumentation), Designer, Pitcher, Red-teamer. Fill the table in `plan/roles.md`.

## Editing the kit
- Change an agent: edit `tools/build_agents.py`, run `python tools/build_agents.py`. It regenerates `.claude/agents/` and `chat-apps/agents/`.
- New skill: ask Claude Code "use skill-creator to make a skill for ...", then run `tools/sync-skills` for Antigravity.
- After each practice, write a line in `practice/retro-log.md` and improve one file.

## Disclaimer
Numbers in cheat sheets and examples are typical orders of magnitude for training. Verify before using them in a real pitch and tag them `[SOURCE]`, `[ASSUMPTION]` or `[ESTIMATE]`.
