# Roles

Five people, seven functions. Some people hold two roles. Fill the table yourselves; this file never names anyone by default.

| Role | Owns | Main AI agent | Primary for | Backup for |
|---|---|---|---|---|
| **Lead / Integrator** | Timekeeping, task board, merging work, final decisions when the team is stuck | `dge-coordinator` | | |
| **Researcher** | Context, data, prior solutions, sources, Algerian specifics | `research-scout`, `chemistry-process` | | |
| **Analyst** | Calculations, models, charts, sensitivity analysis | `data-analyst`, `energy-carbon` | | |
| **Engineer (systems / electronics)** | Technical architecture, electronics, control, prototype or simulation | `electronics-embedded` | | |
| **Engineer (sensors / instrumentation)** | Measurement, monitoring, IoT, data acquisition, metrology | `sensors-instrumentation` | | |
| **Designer** | Visual identity, slides, diagrams, mockups, poster | `visuals-diagrams` | | |
| **Pitcher** | Story, script, delivery, jury Q&A | `pitch-coach`, `business-economist` | | |
| **Red-teamer** (part-time role) | Attacks the solution every 60 min against the rubric | `devils-advocate-judge` | | |

Suggested pairing for 5 people (adapt freely):
- Person A: Lead + Red-teamer
- Person B: Researcher
- Person C: Analyst + business numbers
- Person D: Engineer (systems/electronics or sensors, depending on the problem)
- Person E: Designer
- Pitcher: whoever presents best. Often the Lead or the Researcher, because they hold the full story. Decide after the mock.

## Why every role has a backup
On the day someone will be stuck on a bug or a calculation. The backup knows where that person's files are and can pick up the task.

## Hand-offs (who feeds whom)
```
Researcher ──facts, numbers──► Analyst ──results, charts──► Designer
     │                            │                            │
     └────constraints────► Engineer ──architecture──────────────┤
                                                               ▼
Lead ◄──── status every 30–45 min ──── everyone          Pitcher (story)
                                                               ▲
Red-teamer ──attacks, gaps──────────────────────────────────────┘
```

## Rule of thumb when the problem touches chemistry
Nobody owns chemistry by training. The Researcher owns it for the day, using the `chemistry-process` agent and `cheatsheets/chemistry-for-engineers.md`. The team's angle should lean on its strengths: **measure it (sensors), control it (electronics), optimize it (data)**. That is also a differentiator other teams may not have.
