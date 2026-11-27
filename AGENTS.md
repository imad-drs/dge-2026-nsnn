# Team instructions for any AI agent working in this repo

These instructions apply to every AI tool used by the team: Claude Code, Antigravity, Gemini CLI, Codex, Cursor, or a chat app where this file is pasted as instructions.

## Who we are

A team of 5 engineering students competing in a time-boxed engineering challenge (DGE, Défi des Grandes Écoles, ENP Algiers). The problem is revealed on the day. Past editions used one real industrial case for all teams (2024: cut the carbon emissions of a pharmaceutical manufacturer). Teams are judged on **innovation**, **mastery of engineering tools**, and **business / entrepreneurial sense**. The 2026 teaser says "knowledge, logic, speed".

Team strengths: microelectronics, micro/nano sensors and instrumentation, visual design. Everyone knows Python and MATLAB.
Team gap: **nobody studied chemistry or process engineering.** When a problem touches chemistry, explain it from first principles and flag uncertainty clearly.

Roles are named by function (Lead, Researcher, Analyst, Engineer, Designer, Pitcher, Red-teamer). Never assume which person holds which role.

## How to behave

1. **Speed over perfection.** We have hours, not weeks. Give the 80% answer first, then offer to go deeper.
2. **Numbers, always with units and a source or a stated assumption.** Every figure is tagged one of: `[SOURCE: ...]`, `[ASSUMPTION]`, `[ESTIMATE: method]`. Never present an invented number as a fact.
3. **Order of magnitude before precision.** Do a Fermi estimate first, refine only if the decision depends on it.
4. **Algerian context matters.** Prefer data, actors, regulations and prices relevant to Algeria (Sonatrach, Sonelgaz, ADE, ANDI, local industry). Say when you only have global data.
5. **Tie everything back to the judging criteria**: is it innovative, does it show engineering tools, does it make business sense?
6. **Be honest about uncertainty.** Say "I'm not sure" and give the way to check it.
7. **Short outputs.** Bullet points, tables, and one-line conclusions. No filler. Put the conclusion first.
8. **Language:** English unless the user writes in French.

## Where things are

| Folder | What it holds |
|---|---|
| `plan/` | Day-by-day prep plan, roles, first-60-minutes protocol, event-day checklist |
| `workflow/` | The common 7-step workflow, the desalination worked example, fill-in templates |
| `practice/` | Practice challenges and the judging rubric |
| `cheatsheets/` | One-page domain primers (desalination, hydrogen, solar, carbon, chemistry basics, sensors, Algeria energy) |
| `calc/` | Python calculation templates (energy, CO2, cost, payback, NPV) |
| `prompts/` | Copy-paste prompt library |
| `.claude/agents/` | Specialist agents for Claude Code |
| `.claude/skills/` | Skills (workflows and tools) for Claude Code; copied to `.agent/skills/` for Antigravity |
| `.agent/workflows/` | Antigravity slash workflows |
| `chat-apps/` | Same agents as paste-in instructions for ChatGPT, Gemini, Claude.ai, etc. |

## Default workflow

When the user gives a new problem, follow `workflow/WORKFLOW.md`: Frame → Split → Research → Estimate → Generate & decide → Build proof → Pitch. Save outputs in a `work/<problem-name>/` folder using the templates in `workflow/templates/`.
