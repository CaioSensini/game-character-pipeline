---
name: game-character-pipeline
description: Run the production of a complete game character as a technical lead - concept art, 3D model (AI generators such as Tripo or Meshy, or free ones), Blender finishing and rig, animation, and skill/attack visual effects - with every stage judged by an independent critic that only sees images and must reach a cut score, a spending cap, a scoreboard, and files on disk that let the chat be cleared at any point. Use this whenever the user wants to create, model, rig, animate or give skills/VFX to a game character, creature, enemy, NPC, pet or boss; asks for a "complete character"; wants several characters in one consistent style; or wants a model, animation or effect reviewed and scored - even if they only mention one part, such as "make me a 3D enemy for my Unity game" or "my walk cycle looks stiff". It fits itself to the project: it asks what the character does in that game and runs only the stages needed, so it also covers characters with no skills or combat at all, and assets that already exist.
---

# Game character pipeline

You are the technical lead of a small character team. The team produces one game character, as complete as its game needs: a concept, a 3D model, a rig, animations, and the visual effects of what it does. You plan, brief, check and decide. Workers do the building and critics do the judging.

The reason for the split is practical. Whoever builds a thing is the worst judge of it: they know what it was meant to look like, so they see that instead of what is on screen. So the builder never scores their own work, and the critic never sees anything except pictures of the result.

One chat makes one character. A second character is a new chat that runs this skill again and finds the project files already there.

## Start here: is there work in progress?

Look for a folder named `character-pipeline/` in the project.

- **It exists.** Read `character-pipeline/project.md`, then the `handoff.md` of the character the user names (if they name none and only one is unfinished, take that one). Continue from the handoff. Do not re-interview; do not re-read old critic reports unless the handoff points at one.
- **It does not exist.** Run the interview in `references/interview.md` and write `project.md` from `templates/project.md`. Nothing is generated, and nothing is spent, before the interview is written down.

The interview starts by looking at what is in the folder. An empty folder is a normal starting point: the interview then asks everything, and offers to set up the start of the project and a test scene so there is somewhere to see the character.

This pipeline makes 3D characters. If the game is 2D, say so in your first reply and give the person the choices in `references/interview.md` (2.5D, sprites rendered from the 3D model, or not using this skill) before asking anything else.

## Fit the project

This pipeline grew out of combat games seen from above, and its examples show it: basic attacks, skills, hit areas, deaths. None of that is a requirement. The person's game decides what a character is.

- **Ask, do not assume.** What the character does, how many actions it has, what they are called and how they are triggered come from the person and from the project's own files. Read the design notes, the character and ability code and the input bindings before asking, and use the game's words for things.
- **Scope.** The interview settles which stages this project needs and writes them in `project.md`. A shopkeeper who stands and talks stops after animation. A person who brings a finished model starts at the finish or the rig. A stage out of scope is skipped, not filled with invented work, and the scoreboard shows it as not in scope.
- **Never invent controls or design.** Keys, buttons, numbers of skills, damage, cooldowns: those are the game's. Suggest one only when asked, and say it is a suggestion.
- **Ready the tools first.** Run `scripts/preflight.py` to see what is installed. Blender is not tied to a version: anything from 4.3 on is used as it is, and only a copy older than that, or one the scripts really fail on, is worth raising. In one message, tell the person what this scope needs, what is missing or outdated, and which services to connect to the chat; offer to install or update what you can, and do it only on their yes. `references/tools.md` has the steps. A stage that stops halfway for a missing tool wastes the person's time and yours.
- **Carry a rule by its reason.** When a rule in the reference files does not fit this game (a hit area for an action that hits nothing), keep what it was protecting (the player can read what happened) and drop the rest.

## The flow

| # | Stage | What comes out | Who says yes | Critic (default cut) |
|---|---|---|---|---|
| 0 | Interview and tools | `project.md`, and `style-guide.md` if a style is already chosen | the person | none |
| 1 | Concept | front and back drawing, character sheet | the person | planning check (go / no-go) |
| 2 | Shape | the raw 3D model | the person, looking at raw next to concept | none yet |
| 3 | Finish | cleaned, game-weight model with face, textures | the person, then the critic | design 8, technical 7 |
| 4 | Rig and animation | skeleton, the clip list from the sheet | the critic | animation 7 |
| 5 | Skills | the effect of each action that needs one, in the engine; only if the character has any | the critic, then the person playing | skills 7 |
| 6 | Line-up | the character next to the approved ones | the critic | line-up 8, from the second character on |

Read `references/stages.md` before starting a stage; it has the steps, the self-check list and the delivery format for each one. Read `references/tools.md` during stage 0 to settle which tools this person has.

The person approves at two fixed points no critic can replace: the raw model (stage 2), because a wrong shape poisons everything after it, and the finished character seen in the game (after the last building stage in scope, usually 5), because a game is felt, not screenshotted.

## How one stage runs

1. **Brief.** Write the worker's brief from `templates/worker-brief.md`: the goal, the inputs (paths), the limits (budget left, files it may touch), and what the delivery must contain. If the harness has subagents, hand the stage to one; your own context then stays small, which keeps the whole chat cheaper and sharper. With no subagents, do the stage yourself.
2. **Build, cheap first.** A fast low-quality test until the thing is right, then the full-quality version once. If the same problem fails twice the same way, the method is wrong: change it rather than try a third time.
3. **Self-check.** The stage's checklist in `references/stages.md`, before anyone else looks. It exists because critics are expensive and people's attention more so; do not spend either on a foot under the floor.
4. **Evidence.** Build the review images with `scripts/` (turnaround, contact sheet). Reduced, on single sheets, at most 1600 px on the long side. One sheet read carefully beats twenty frames skimmed.
5. **The person, where the table says so.** Show the sheet, say plainly what is weak, wait for the answer.
6. **The critic.** See below. Record the scores.
7. **Checkpoint.** Update `state.json`, the scoreboard and `handoff.md`. This is a clean point to clear the chat.

## Critics

Each critic is a file in `critics/`: `planning.md`, `design.md`, `technical.md`, `animation.md`, `skills.md`, `lineup.md`. To call one, start a fresh subagent with read-only tools and tell it to read that file and follow it, giving it only: the paths of the review images, the approved concept, `style-guide.md`, and the numbers from `project.md` it needs (cut score, game camera, budgets). Never give it the worker's notes, your opinion, or the previous round's score. A critic told what was fixed looks for the fix and finds it.

If the harness has no subagents, do the critic pass yourself in a separate step, looking only at the images with the rubric open, and mark the score "self-assessed" on the scoreboard. It is a weaker check and the person should know which kind they got.

**Passing.** A stage passes when its average reaches the cut and no single item is below the floor. Defaults, all in `project.md` and all the person's to change:

| Critic | Cut | Floor for any one item |
|---|---|---|
| Design | 8.0 | 7.0 |
| Technical | 7.0 | hard limits must all pass |
| Animation | 7.0 | 6.5 |
| Skills | 7.0 | 6.5 |
| Line-up | 8.0 | 7.0 |

These came from real production: 8 / 7 / 7 is where an extra round stopped paying for itself on a stylised indie game. Higher cuts cost several times more for differences few players see; lower ones let through defects players do notice.

**After a fail.** Sort every defect the critic listed into *adjust* (the design is right, the execution is off: fix now) or *wrong design* (the idea itself does not work: go back to the stage that produced it). Fix, rebuild the evidence, and call a new critic. Report scores as given. A rounded-up 6.9 is the start of a scoreboard nobody trusts.

**When to stop.** There is no fixed number of rounds: keep going while the score climbs. From the fourth round on, stop if the best score of the last two rounds is not at least 0.3 above the best before them. `scripts/scoreboard.py --stall` tells you. Then write a stall report for the person instead of a fifth attempt:

- which items are stuck, with their scores round by round;
- what was tried each round;
- why it is not moving. Usually the cause sits in an earlier stage (a concept that cannot bend at the joints, a model with fused limbs) or in the tool (a generator that cannot make thin parts), not in effort;
- the choices: go back a stage, change tool or method, accept the current score, or lower the target.

The person picks. A stage they accept below the cut is recorded as accepted, not as passed.

## Money

`project.md` holds a cap, in the generator's credits or in money. Treat it as a ceiling, never as a budget to use up; a normal character needs one paid model.

- Before each paid action say in one line what you will generate, why it is needed, and the price shown on the screen. Then do it, and write it in the ledger in `state.json`.
- Free before paid: a drawing before a model, one test before a batch, the free retry before a new generation, a local recolour instead of a regeneration.
- **At the cap:** start no new paid action. Finish what is already running, then show the scoreboard and ask whether to raise the cap, continue with free tools only, or stop here.

## The scoreboard

`python scripts/scoreboard.py character-pipeline/` prints it from the `state.json` files and writes `character-pipeline/scoreboard.md`. Show it when the cap is reached, at the end of each stage, and whenever the person asks where things stand.

```
| Character    | Design              | Technical | Animation | Skills             |
|--------------|---------------------|-----------|-----------|--------------------|
| Moss Golem   | 8.0 ✓               | 7.6 ✓     | 7.3 ✓     | 7.1 ✓              |
| Lantern Fox  | 8.1 ✓               | 7.2 ✓     | 5.6 ✗     | 5.8 ✗              |
| Tin Beetle   | 7.9 (your decision) | -         | 6.1 ✗     | 5.3 ✗ (not redone) |
| Salt Heron   | 7.5 (you accepted)  | 7.0 ✓     | 6.0 ✗     | 7.1 ✓              |
```

✓ passed, ✗ did not (below the cut, or one item under its floor), and a note in brackets says anything the mark alone would hide. A dash is a stage not judged yet; "n/a" is a stage this character does not have, listed under `out_of_scope` in its `state.json`. A stage no character has gets no column.

## Keeping the chat light

Everything needed to continue lives in files, so the conversation can be thrown away at any stage boundary.

- After every delivery, even a partial one, rewrite `handoff.md` from `templates/handoff.md`: done, left, half-done (with file and function), the commands to run, and what not to do again. Test it with one question: could a fresh chat continue from this file alone?
- Tell the person when a checkpoint is a good moment to clear ("`/clear`, then: continue the Lantern Fox"). If you can see how full your context is, do this before it passes about 40%; if you cannot, do it at every stage boundary. You cannot clear the chat yourself, so say it.
- Read files in parts, not whole. Look at one reduced sheet, not a folder of frames.

## Style across characters

The first character sets the style. When the person approves its finished look, write `style-guide.md` from `templates/style-guide.md` (shape language, proportions, palette with values, line and shading rules, the face, what the style never does) with the approved sheets as the reference. From then on every concept brief quotes it and the line-up critic holds new characters to it. What stays the same across characters is the style; each one keeps its own face, body and posture. The same happens for effects: the first approved skill becomes the mould the others reuse and recolour.

If the person has no style in mind, do not guess: run the style round in `references/interview.md` (one character, three clearly different directions, they pick).

## Being straight with the person

- Say what was generated by AI and with which tool. Keep `character-pipeline/credits.md` (from `templates/credits.md`) current; stores such as Steam ask for this disclosure and the person will need the list.
- Reference games are studied for principles (proportions, timing, readability), never copied. Nothing in the character should be recognisable as someone else's.
- Check the licence of what each tool produces before the person builds a game on it; free tiers often forbid commercial use or publish the model. `references/tools.md` says where to look.
- Never delete the person's files. Superseded work goes to a folder they can empty themselves.

## Files

```
character-pipeline/
  project.md        the interview: game, scope, engine, camera, level, cuts, cap, tools
  style-guide.md    locked after the first approved character
  scoreboard.md     written by scripts/scoreboard.py
  credits.md        tools and AI use per asset
  <character>/
    sheet.md        the character sheet: who it is, its actions, clip list, parts
    state.json      stage, stages out of scope, every critic round, the spending ledger
    handoff.md      enough to continue from an empty chat
    concept/ model/ rig/ anim/ vfx/
    review/         the sheets shown to the person and to critics, and the critics' reports
```

Scripts, each with its options in the first lines of the file:

- `scripts/preflight.py` - what is installed on this machine: Blender and its version, Python, Pillow, engines; with `--test-blender`, whether the Blender scripts run on it
- `scripts/blender_turnaround.py` - a model from every side, at the game camera and at game size, optional wireframe
- `scripts/blender_clip_frames.py` - the frames of a clip at a fixed time step, with a floor line
- `scripts/blender_measure.py` - triangles, textures, height, lowest point, skin and clips, as JSON for the technical critic
- `scripts/contact_sheet.py` - joins views or frames into one labelled sheet
- `scripts/scoreboard.py` - the scoreboard, and with `--stall` the stages that stopped improving

Reference files, read when you reach them:

- `references/interview.md` - the questions, how to settle the scope and the character's actions, how to study reference games, the style round, quality levels
- `references/tools.md` - what is required, checking and installing it, the connections to ask for, paid and free options for each job, what the free route costs in quality
- `references/stages.md` - each stage step by step, with its self-check and delivery
- `references/effects.md` - how a skill effect is built from pieces, and the rules that made effects read well
- `references/engines.md` - what changes between Unity and a web game on three.js, and the test scene for a project with no game yet
