# Prompt library (copy, paste, fill the brackets)

Works in any chat AI. For better results, first paste `AGENTS.md` or one of the files in `chat-apps/agents/`.

## Frame
**Decode the brief**
> You are helping an engineering team in a timed competition judged on innovation, engineering tools and business sense. Here is the brief: [paste]. Give: (1) the real goal in one sentence with a number, (2) 3 KPIs with units, (3) baseline numbers we need, (4) explicit and implied constraints, (5) stakeholders and what they want, (6) scope in/out, (7) 5 research questions ranked by impact on the decision, (8) 3 questions to ask the organisers.

**Find the traps**
> What would a weak team misunderstand in this brief? What would the jury expect that is not written? [paste brief]

## Split
> We are 5 people with roles [Lead, Researcher, Analyst, Engineer, Designer]. We have [X hours]. Split this problem into parallel tasks. For each: task, role, output file, deadline, who uses it, dependency. Mark the critical path. Problem brief: [paste]

## Research
**One question, fast**
> Answer in under 200 words: [question]. Give the key numbers in a table with units, source type and confidence (H/M/L). Say what is specific to Algeria and what is global. Tell me the best source to verify each number.

**State of the art**
> What are the 5 main ways [problem] is solved today in industry? For each: principle, typical performance numbers, cost level, maturity, main limitation. Then one emerging approach.

**Chemistry for non-chemists**
> Explain [process/reaction] to an electronics engineer: intuition first, then balanced reaction, energy involved, typical industrial temperature/pressure, what we could measure with sensors, and safety risks.

## Estimate
**Fermi**
> Estimate [quantity] by Fermi reasoning. Break it into factors, give low/central/high for each with a tag (source/assumption), compute the range, and sanity-check against a known reference.

**Baseline footprint**
> Here is activity data: [gas Nm³, kWh, litres of diesel, production]. Compute energy in kWh and CO2 by source, scope 1/2, using stated emission factors, and tell me which source dominates.

## Generate and decide
**Ideas**
> Give 12 solution ideas for [problem]: 4 quick wins, 4 technology swaps, 4 systemic/business-model ideas. At least 3 must use sensors, electronics and data. One line each with expected impact.

**Decision matrix**
> Score these options 1–5 on impact, cost, feasibility in Algeria, innovation, time to deploy and risk, with weights [3,2,2,2,1,1]. One-line justification per score. Recommend a main solution + quick wins + roadmap. Options: [list]

## Proof
**Calculation**
> Size [system] for [requirement]. Show formula, inputs with units and tags, result. Then CAPEX, OPEX, annual savings, simple payback, NPV at 8% over [N] years, and a sensitivity at energy price ×1 and ×3.

**Python**
> Write a short Python script (numpy, matplotlib) that computes [X] from these inputs [..] and plots [Y] with the conclusion as the title, units on axes, values labelled, saved as PNG at 200 dpi.

**Architecture**
> Design the sensor + electronics architecture for [solution]: block diagram in mermaid, sensor table (quantity, principle, range, accuracy, example part, price), MCU and comms choice, power budget, risks.

## Pitch
**Storyline**
> Build a [N]-minute pitch from our work: [paste summary]. 7 beats: shocking number, why it matters, baseline, solution diagram, how it works, numbers, roadmap + ask. For each slide: title as a sentence, the one number, visual description, ≤20 words, speaker notes. Fit to ~130 words/min.

**Jury**
> Act as a tough jury (industry engineer, investor, professor). Score our solution 1–5 on: problem understanding, quantification, engineering tools, innovation, feasibility, business, impact, clarity. Then 10 hard questions and the fastest fixes. [paste]

**Shorten**
> Cut this script by 25% without losing any number or the main message: [paste]
