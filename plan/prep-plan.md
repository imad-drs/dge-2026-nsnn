# Prep plan: Friday 27 Nov → Thursday 3 Dec 2026

Goal: walk into DGE with (1) a workflow everyone has used twice, (2) roles that are clear, (3) domain primers on the likely themes, (4) tools and templates ready so nothing is built from zero on the day.

Budget: about 2 to 3 hours a day, plus one longer session for the full mock. Adjust to your class schedule.

Likely themes (from past editions and the 2026 teaser): **energy efficiency, decarbonization, water (desalination), hydrogen, solar, industrial monitoring and safety.** One real industrial case for all teams. Judged on innovation, engineering tools, business sense.

---

## Day 1, Fri 27 Nov: Setup (1.5 h)
- [ ] Everyone downloads the repo and reads `README.md`, `AGENTS.md`, `workflow/WORKFLOW.md` (20 min).
- [ ] Everyone sets up their AI tool (see `README.md` → "Set up your tool"). Pro users: create the shared Claude Project (`chat-apps/claude-project-setup.md`).
- [ ] Create a team group chat + a shared folder (Drive) with a `work/` subfolder.
- [ ] Decide provisional roles using `plan/roles.md`. Each role has a backup.
- [ ] Designer: start the slide master (`design/slide-template-brief.md`).

## Day 2, Sat 28 Nov: Domain primers (2.5 h)
- [ ] Split the cheat sheets: each person reads 2 and gives a **3-minute teach-back** to the others.
  - desalination + water treatment
  - solar PV + storage
  - hydrogen + fuel switching
  - carbon accounting + energy efficiency in industry
  - chemistry-for-engineers + sensors quick reference
- [ ] Everyone runs `calc/dge_calcs.py` once and changes one input (15 min). The point is to know the tool exists and works.
- [ ] Ask the `chemistry-process` agent 5 "dumb" questions each. Chemistry is the gap, close it now.

## Day 3, Sun 29 Nov: Practice drill (2 h, done)
- [x] Ran the "20% campus" drill (90 min, timed; file removed after use). Focus: **dividing tasks and merging work**, not the solution quality.
- [ ] 30 min retro: what was slow, where did people wait on each other, what template was missing. Fix the templates.

## Day 4, Mon 30 Nov: Tools and pitch skills (2 h)
- [ ] Analyst + Engineer: build a reusable model (Python or MATLAB) for one likely theme, e.g. PV + battery sizing or an energy balance of a plant.
- [ ] Pitcher: practise a 3-minute pitch of Challenge 1 result. Record it, watch it, cut 20%.
- [ ] Designer: finish slide master + icon set + 3 diagram templates (process flow, system architecture, timeline).
- [ ] Researcher: build a source list (`cheatsheets/sources.md`): Algerian ministries, Sonelgaz, IEA, IRENA, World Bank data, Google Scholar shortcuts.
- [ ] Red-teamer: read `practice/rubric.md` and write 15 hard jury questions for the likely themes.

## Day 5, Tue 1 Dec: FADERCO/WellTech mock (3 h 30 + retro, after the 18:00–20:00 coaching session)
- [ ] Run `practice/mock-faderco-welltech.md`: client interview with Claude as the WellTech contact, strict timer, real roles, 10-minute pitch at the end.
- [ ] Jury score from the mock file (/100, weighted on client understanding and ROI), plus `practice/rubric.md`. Use the `devils-advocate-judge` agent too.
- [ ] Retro: update `plan/first-60-minutes.md` with what you learned.

## Day 6, Wed 2 Dec: Polish and rest (1.5 h max)
- [ ] Fix the 3 biggest problems found in the mock. Nothing new.
- [ ] Pack using `plan/event-day-checklist.md`. Charge everything.
- [ ] Download offline copies: cheat sheets as PDF, repo zip, calc script.
- [ ] Sleep. A tired team is a slow team, and speed is a judging theme.

## Day 7, Thu 3 Dec: DGE
- [ ] Follow `plan/first-60-minutes.md` the moment the problem is revealed.
- [ ] Timebox every phase (see `workflow/WORKFLOW.md`). The Lead calls the time.
- [ ] Freeze the solution at 60% of the total time. After that, only proof and pitch.

---

## Rules for the week
1. Every practice is timed. No timer, no practice.
2. Every session ends with a 10-minute retro and one change to a template or file.
3. Rotate roles in Challenge 1, fix them for Challenge 2.
4. Anything you look up twice goes into a cheat sheet.
