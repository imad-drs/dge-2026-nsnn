# The first 60 minutes after the problem is revealed

Most teams lose the first hour reading, arguing and Googling in parallel. This protocol makes the first hour produce a shared problem brief and a task board.

| Time | What | Who | Output |
|---|---|---|---|
| 0–10 min | **Everyone reads the brief silently.** Each person highlights: the goal, numbers given, constraints, deliverables, judging criteria. No talking. | All | Highlighted brief |
| 10–20 min | **Round table, 1 minute each:** "What I think the real problem is" + "the one number that matters". Lead writes on the board. | All, Lead writes | List of interpretations |
| 20–30 min | **Fill the problem brief** (`workflow/templates/problem-brief.md`): goal, KPI, constraints, stakeholders, what "winning" means. Paste the brief into the `problem-framer` agent to check for gaps. | Lead + Researcher | Problem brief v1 |
| 30–40 min | **List the unknowns** and turn each into a research question with a 20-min timebox. | All | Research questions |
| 40–50 min | **Split tasks** using `workflow/templates/task-board.md` (or the `task-splitter` skill). Each task: owner, deliverable, deadline, who consumes it. | Lead | Task board |
| 50–60 min | **First sync:** everyone repeats their task + deadline in one sentence. Designer starts the slide skeleton now (title, problem, KPI slide). | All | Everyone working |

## Rules
- Nobody opens a browser before minute 30, except to read the brief.
- The Lead keeps the problem brief visible all day (printed or pinned).
- If the brief is ambiguous, ask the organisers **in the first 30 minutes**. Write the question down so you ask once.
- If two interpretations remain, pick one, write the assumption on the slide, move on.

## Prompt for the first 10 minutes (paste the brief after it)
> You are helping an engineering team in a timed competition. Read this problem statement. Give me: (1) the real goal in one sentence, (2) the 3 numbers that matter most, (3) the constraints, explicit and implied, (4) what the jury probably wants to see, (5) 5 questions we should research first. Be brief.
