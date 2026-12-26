# Feasibility study brief: improving the lahn skill

Prepared by Claude · 26 December 2026 · For the agent that supervises and maintains the skill

## Your task

Write a **feasibility study** of the items below, based on the source code and the repository, so the project owner can decide which path to take. **Do not change the skill yet.** You may write small experimental scripts outside its paths if you need a measurement.

The owner has no musical training. Write the summary and recommendation in plain language, and put the technical detail after them.

## Goal

- **Long term:** generate synthetic data to train language models to write ABC scores for song lyrics.
- **Short term:** the agent writes from the bank instead of from scratch, because its from-scratch melodies came out monotonous. Free composition remains allowed.
- **Smart copying:** like a lazy but clever programmer, the agent borrows and then adapts. The agent decides; scripts search and check.
- **No repeats:** two sessions with the same inputs produce different scores, because of reasoned decisions rather than a dice roll.
- **Target maqams:** Nahawand, Ajam, Kurd, Hijaz. The 177 references are the preferred model for how a song is built.

## Initial observations for you to verify

These come from a zipped copy of the project, so the repository may differ.

- A rhythm template is a single bar, and `phrase` excerpts are no longer than three bars.
- Rhythm template choice did not change with syllable count: 5, 11, 14 and 22 all returned `rt:00889` and `rt:00965`. The query does not accept a long/short syllable pattern.
- `plan_compile.py` does not automatically carry over a card’s rests or entry position.
- An explicit list overrides a card’s content, yet `verify_provenance.py` reported 100% of lines as `full_bank` when a plan cited card IDs but supplied its own unrelated rhythm.
- In 5526 of 5626 tier C excerpts, the syllable count equals the word count. These excerpts are retrieved by default.
- Running the same query twice gave identical output.

## Items to study

### 1. A shelf of whole lines

Extract every sung line from the references (rhythm, notes and rests together) without lyrics. How many usable lines result? How are their boundaries set? How do they fit with the current card types? What is the risk that the agent copies them unchanged?

### 2. Search that knows the poetry

Describe cards by syllable count and long/short order. Is the alignment in the references accurate enough? How can the search offer five genuinely different candidates without ranking scores?

### 3. A plan before cutting and a review after

A short plan for mood, climax and recurring motif, then a read-through of the whole score to adjust the joins. How much of this already exists in `blueprints`, and what does it cost in tokens?

### 4. Removing what decides or damages behind the agent’s back

Carry over rests and entry position, measure the real change from each card, exclude or repair tier C excerpts, and write standard rests. Also review what can be cut from `SKILL.md`.

### 5. Checking the dataset as a whole

A usage counter for each card and reference with a cap, rejection of lines identical to a reference, and variety in poems, meters, mood and tempo. How would these work across separate sessions? What does one score cost, and a thousand?

### 6. Maqam conversion

All the references are in a minor key. Can the skill’s code convert Nahawand to Kurd, Hijaz and Ajam, with the agent then repairing phrase endings? What maqam guidance does the skill already hold, and is it enough? Listening is the final judge.

## What to deliver for each item

1. The current state, with file and line number as evidence.
2. At least two options, one of them “do nothing”.
3. Effort, affected files and what could break.
4. The cheapest experiment that would prove or disprove the benefit, with a success sign and a failure sign.
5. A recommendation: build, experiment first, or drop.

## How to end the study

- One table comparing the items by expected benefit, effort, risk and confidence.
- A proposed order of work, with points where the owner stops to listen and decide.
- Where you disagree with this brief, and what you could not verify.

## Constraints

- Passing the checker does not show that a melody is good. Any claim of better quality needs sample scores that the owner can listen to and judge.
- Do not propose a bigger bank or new checker metrics without evidence that they solve a specific problem.
- Clearly separate what you measured from what you expect.
