# The interview

The point of the interview is to find out which road to take before anything is generated or paid for. A character for a mobile idle game seen from above at 70 pixels and a hero for a third-person PC game are different jobs with different costs, and the person often has not said which one they mean.

Keep it short. Ask in rounds: everything that can be answered now in one round, each question with your recommended answer, worded so that "yes" accepts it. Wait for the answers, then ask only what those answers opened up. Two or three rounds is normal. A round the person has to scroll through is too long: say what you found in a few lines, keep to about six questions, and leave to the next round whatever does not block it. Find facts yourself (the engine version in the project, the camera in the code, the art already in the repo) instead of asking for them.

Speak the person's language. Write `project.md` in it too.

## The game decides, not this skill

Nothing about the character is assumed. Not every game has combat, skills, a basic attack, cooldowns or keys. A character may be a shopkeeper who only stands and talks, a pet that follows, a platformer hero whose only action is a jump, or a fighter with twelve moves. The examples in these files come from one kind of game (combat seen from above); treat them as examples of how to fill a field, never as what this person's character should have.

So, before asking, read what the project already says: the design document, the code that defines characters and abilities, the input bindings, the art already there. Then:

- **Use the game's own words.** If the project calls them spells, moves, powers or emotes, so do you, in the chat and in the files. "Action" is the neutral word in this skill for anything the character does that needs its own clip or effect.
- **Take the list of actions from the person or the project.** Their names, how many there are, what each does and how each is triggered are the game's design. Recommend an answer only where the person asks for one or leaves a gap, and say it is a suggestion.
- **Never invent controls.** How an action is triggered (a key, a button, a tap, automatically, by the enemy's own logic) comes from the game's input system. If a test needs a trigger the game does not have yet, ask, and label it temporary.
- **Run only the stages the project needs.** See question 4.

## Before the first question: what is in the folder

Look at the project folder and sort it into one of three cases. It changes what you ask.

- **A game is there.** Read it as described above and ask only what it does not answer.
- **Some files, no running game** (a design note, a few assets). Read them, then treat it as the next case.
- **Empty, or the game is only an idea.** That is fine; a character is a good first thing to build. Nothing can be read, so round 1 asks everything. Two things change:
  - The character still has to be judged at the camera and size it will have in the game, so ask for those as intentions ("seen from above, small, many on screen") and record them as provisional.
  - There is no game to test it in. Offer to set up the start of the project so there is one place to see the character: the engine project with a sensible folder layout, and one **test scene** with a floor, a light, the camera as they described it, and the character at its game size. Say exactly what you would create and where, and create it only on their yes. Recommend an engine if they have none (see `engines.md`); the choice is theirs.

  The test scene stands in for "the game" everywhere this skill says so: review frames are captured in it and the person's final approval happens in it. It is a place to look at a character, not a game: do not go on to design levels, menus or rules unless they ask for that separately. If they refuse any setup, the pipeline stops at what Blender can show (stages 1 to 4), and the scoreboard marks the rest as out of scope.

## This pipeline makes 3D characters

Say so in the first reply if there is any sign the game is 2D (sprites, pixel art, a tile map, a 2D engine or framework, or the person's own words). A 3D character can still serve a 2D game, but something has to give, and the person should choose with open eyes:

- **The game becomes 2.5D:** 3D characters drawn over 2D scenery, or the whole scene in 3D seen from a fixed camera. Looks and animation come from this pipeline as they are; the game's rendering has to accept 3D models.
- **The character is rendered into sprites:** the 3D model is animated here, then rendered frame by frame from the game's angle into sprite sheets the 2D game plays. `scripts/blender_clip_frames.py` produces such frames, but this route has not been used in a real project with this pipeline: say that, and test one clip in their game before doing the rest.
- **Neither fits:** hand-drawn sprites and pixel art are a different craft with different tools. Tell them this skill does not cover it, and stop there.

## Round 1: the game and the character

1. **The game.** What is it, in two lines? Genre, platform (PC, web, mobile, console), engine and version, and whether it is 2D or 3D.
2. **The camera.** How is the character seen while playing: from above, from the side, third person, first person? Roughly how tall is it on screen? This decides how much detail is worth paying for and what the critics judge by.
3. **The character.** Who or what is it, and what is its part in the game (player, enemy, boss, NPC, pet, scenery that moves)? What does it do there, in the person's words? Do not offer a list to pick from; the answer tells you whether this is a fighter, a talker or something else.
4. **What they want from you.** Which of these does the project need, and which already exist or are not wanted: the drawing, the 3D model, the rig and animations, the effects of its actions? Recommend from what you found: a character with no actions that show an effect has no stage 5; a person who arrives with a finished model starts at stage 3 or 4. This becomes the scope in `project.md`.
5. **How many.** One character, or the first of a set? A set makes the style guide matter from the start.
6. **References.** Two or three games (or films, toys, illustrators) whose look they like, and one thing they do not want it to look like.
7. **What exists.** Any concept art, model, rig or style already decided? An existing piece enters the flow at its stage: it gets that stage's self-check and critic like anything built here, so the person knows where it stands before more is built on top of it.

## Round 2: quality, money and tools

8. **Quality level** (table below). Recommend "Game" unless they said otherwise.
9. **Cut scores.** Recommend the level's defaults, for the stages in scope only; they can set any of them.
10. **Spending cap** for this character, in the generator's credits or in money, and whether you may spend up to it without asking each time.
11. **Tools and connections.** Run `python scripts/preflight.py --test-blender` first, so you ask about what is missing instead of everything, and know the Blender scripts run on this machine. Then tell the person in one list what this scope needs: what is installed, what has to be installed or updated, and which services should be connected to the chat before starting (the 3D generator, the image generator). Ask for the connections now; stopping in the middle of a stage to set one up costs more than doing it first. `tools.md` has the list, what to recommend when something is missing, and what to do when the person cannot or will not connect a service.
12. **Their time.** Do they want to approve only at the fixed points (raw model, final play test), or see every stage?

## Round 3: what the character does

Skip a question the project files already answered; say what you found and ask them to confirm it.

13. **Movement and states.** Which clips does the game need from this character? Start from what the game's code or design asks for (the states of its controller, the animation names it plays) and from the answer to question 3. Idle and walk are common, not required: a turret has no walk, a ghost has no footsteps, an NPC may never die.
14. **Actions.** Only if the character has any. For each one, in the game's words: its name, what it does, how it is triggered in the game, where it reaches (area and range, if it has them), how long it takes, and what it should feel like. Ask how many there are; do not assume a number or a pattern such as "one basic attack and two skills".
    - If the game has an ability system, read it and fill the list from it, then confirm.
    - If the person has not designed the actions yet and asks you to, propose them from the game's design and the reference games, mark them as a suggestion, and let the person edit before anything is built. If they would rather decide later, the actions leave the scope for now and can come back in a later chat.
15. **Which actions need a visual effect.** A sword swing may need a trail; opening a door or waving does not. Only the ones that do go to stage 5.
16. **Limits.** Anything the game forbids or avoids (gore, religious symbols, real brands), age rating, and whether the game is already announced. Unannounced work stays out of anything public.

## Studying the reference games

When they name games, look at them before proposing anything: screenshots, trailers, the store page. Write down principles, not appearances:

- proportions (head to body, hands and feet), how many head-heights tall;
- shape language (round, angular, mixed) and how silhouettes differ between characters;
- colour: how many tones per material, saturation, how light and shadow are done (painted, toon, realistic);
- line: outlines or none, where dark lines sit;
- level of detail at the game camera, and what disappears at that size;
- animation feel: snappy or weighty, how long an attack takes, how hits are sold;
- effects: few big shapes or many particles, how long they stay on screen.

Then say back in a few lines what you took from each and what you would not take. The aim is a character that would sit comfortably next to those games without being mistaken for one of theirs.

## The style round

If after the references the look is still open ("something cute", "like an RPG"), do not start production on a guess. Make the first character in **three clearly different directions**, as cheap drawings only: same character, same pose, same view, different style. Label each with one line (for example "chunky and toy-like, flat colour", "lean and painted, strong rim light", "low-poly, hard facets"). Three options that differ only in colour are one option.

They pick one, or mix ("the body of A with the face of C"). Draw the mix once to confirm. That drawing starts the style guide; the guide is locked when the first finished character is approved.

Do the same later for effects, when the scope has them: the first effect in two or three treatments, one chosen, and that becomes the mould.

## Quality levels

A level is a bundle of decisions the person would otherwise have to make one by one. It sets how hard the critics are, how heavy the model may be, and how much polishing is worth paying for.

| Level | It is for | Cuts: design / animation / skills | What you do |
|---|---|---|---|
| **Sketch** | testing whether the character is fun to have in the game, before caring how it looks | 6 / 5.5 / 5.5 | one generation, fix scale and feet only, auto-rig or preset animations, placeholder effects |
| **Game** (recommended) | what ships in an indie game and holds up at the game camera | 8 / 7 / 7 | the full flow in `stages.md` |
| **Showcase** | a hero for the trailer, key art, close-ups | 9 / 8 / 8 | the full flow, more rounds, hand work on face and hands; expect several times the cost of "Game" |

A character can move up a level later. Starting at Sketch and promoting the ones that prove fun is the cheapest way to make a large cast.

## What to write down

Fill `templates/project.md` and show it to the person as a summary: "this is what I understood, this is the road, this is what it will need from you". The road is the list of stages in scope, in order, with the ones left out and why. Start the first stage in scope when they agree.
