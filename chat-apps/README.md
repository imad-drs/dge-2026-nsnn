# Using the agents without Claude Code

Every file in `chat-apps/agents/` is the same specialist as in `.claude/agents/`, ready to paste.

| Tool | How |
|---|---|
| **Claude.ai (Pro)** | Create a Project → paste the agent text in "Project instructions" → upload cheat sheets as project knowledge. See `claude-project-setup.md`. |
| **Claude.ai (free)** | Paste the agent text as your first message, then ask your question. |
| **ChatGPT** | Free: paste as first message. Plus: create a custom GPT or a Project and paste in Instructions; upload the cheat sheets. |
| **Gemini** | Create a Gem and paste the text in Instructions; add cheat sheets as files. Free: paste as first message. |
| **Antigravity** | Open the repo folder. `AGENTS.md`, `GEMINI.md` and `.agent/rules/` load automatically. Type `/dge-solve`, `/first-60-minutes`, `/red-team` or `/use-agent`. Run `tools/sync-skills.ps1` once to copy skills into `.agent/skills/`. |
| **Cursor / Copilot / Codex** | Open the repo; they read `AGENTS.md`. Mention an agent file with @ or paste it. |

Tip: one chat per agent. Keep a "research" chat, a "calc" chat and a "pitch" chat separate so contexts stay clean.

To regenerate both folders after editing an agent: edit `tools/build_agents.py`, then run `python tools/build_agents.py`.
