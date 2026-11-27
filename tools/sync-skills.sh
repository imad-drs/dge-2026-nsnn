#!/usr/bin/env bash
# Same as sync-skills.ps1, for macOS/Linux/Git Bash.
cd "$(dirname "$0")/.." && mkdir -p .agent/skills && cp -r .claude/skills/* .agent/skills/ && echo "Skills copied to .agent/skills"
