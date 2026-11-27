@AGENTS.md

# Claude Code notes

- Specialist subagents live in `.claude/agents/`. Call them by name, e.g. "use the chemistry-process agent to explain this".
- Skills live in `.claude/skills/`. The main one is `dge-solve`, which runs the full workflow.
- Run Python calcs from `calc/dge_calcs.py`.
