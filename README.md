# game-character-pipeline

A Claude skill for producing a complete 3D game character: concept, model, rig, animation and the effects of its skills.

Claude works as the technical lead. It briefs each stage, checks the result and sends it to a critic that only sees pictures and has to give a score. A stage moves on when the score reaches the cut.

[Leia em português](README.pt-BR.md)

## Why I made this

I make games at [Sheep Arcade](https://sheeparcadegames.com). AI generators give me a character model in a minute, and I was still losing days on each one. The model looked fine until it had to bend. The walk slid on the floor. The attack effect was a cloud of particles nobody could read.

A better generator didn't solve that. Splitting the job did. Whoever builds something is a bad judge of it, so here the builder never scores their own work and the critic never hears what the builder meant to do. This skill is how I work now, written down so Claude can run it with you.

## How it works

It starts with a short interview: the game, the camera, what the character does, games you like the look of, how much you want to spend. It reads your project first, so it only asks what the files don't answer. If you haven't settled on a style, it draws the character in three different directions and you pick one.

Then it runs the stages your project needs:

| Stage | What comes out | Who approves |
|---|---|---|
| Concept | front and back drawing, character sheet | you |
| Shape | the raw 3D model | you |
| Finish | a clean, game-weight model with a working face | design and technical critics |
| Rig and animation | the skeleton and the clips your game plays | animation critic |
| Skills | the effect of each action, in the engine | skills critic, then you playing |
| Line-up | the character next to the ones already approved | line-up critic |

Some rules it keeps:

- It uses your game's own names, actions and controls. A character with no skills stops after animation, and a model you already have enters at its stage.
- Recommended cuts are 8 for design and 7 for animation and skills. In my projects that is where another round stopped paying for itself. You can change them.
- You set a spending cap. At the cap it finishes what is running, shows the scoreboard and asks what to do.
- If a score stops climbing after four rounds, it stops and explains why.
- Everything is saved in files, so you can clear the chat at any stage and pick up later. One chat per character.
- The first approved character becomes the style guide for the next ones.
- It keeps a credits file of what was AI-generated and with which tool. Steam asks for that on the store page.

The scoreboard looks like this:

```
| Character   | Design              | Technical | Animation | Skills              |
|-------------|---------------------|-----------|-----------|---------------------|
| Moss Golem  | 8.0 ✓               | 7.6 ✓     | 7.3 ✓     | 7.1 ✓               |
| Lantern Fox | 8.1 ✓               | 7.2 ✓     | -         | -                   |
| Salt Heron  | 7.5 (you accepted)  | 7.4 ✓     | 6.0 ✗     | 7.1 ✗ (timing 6.4)  |
| Tin Beetle  | 7.9 (your decision) | -         | 6.1 ✗     | 5.3 ✗ (not redone)  |

Tin Beetle: Spent 205 of 200 credits  CAP REACHED
Tin Beetle / Animation: stopped improving (5 rounds; best before 6.1, last two 6.1; stuck on: feet sliding)
```

## Requirements

- Blender 4.3 or later. It is free, and the finishing, the rig and the review pictures all run in it by script.
- Python 3.9 or later, with Pillow.
- Unity, or a web game on three.js. If there is no game yet, the skill sets up a small test scene to see the character in.
- An image generator for concept drawings and effect masks. I use Canva.
- A 3D generator. I use Tripo, and Meshy is at the same level. This is the one place where paying changes the result. There is a free route (free tiers, or open models such as Hunyuan3D and TRELLIS on your own graphics card), and the skill tells you what you give up on it.

To check your machine:

```
python scripts/preflight.py --test-blender
```

It takes about a minute. Tested on Windows with Blender 4.3 and 5.3.

The characters come out in 3D. If your game is 2D, the skill goes through the options with you before anything is built.

## Install

Claude Code, for every project:

```
git clone https://github.com/CaioSensini/game-character-pipeline ~/.claude/skills/game-character-pipeline
```

For one project only, clone it into `.claude/skills/` inside that project. In the Claude apps, zip the folder and upload it in the skills settings.

Then ask for what you want: "I want a complete enemy for my Unity game", or "my walk cycle looks stiff, can you review it". The skill starts with the interview, or picks up from the files if a character is already in progress.

## What is in the folder

| | |
|---|---|
| `SKILL.md` | the lead's instructions: the flow, the critics, the cuts, the cap, the scoreboard |
| `references/` | the interview, the stages step by step, tools (paid and free), how an effect is built, engines |
| `critics/` | one rubric per critic: planning, design, technical, animation, skills, line-up |
| `templates/` | project, character sheet, style guide, handoff, worker brief, state, credits |
| `scripts/` | the scoreboard, the review sheet, the machine check, and three Blender scripts |

## The scripts work on their own

You can use them without the skill.

```
blender -b -P scripts/blender_turnaround.py -- model.glb views/ --wire
python scripts/contact_sheet.py views/ --names --out turnaround.jpg
```

![A model seen from every side, at the game camera and at game size](docs/turnaround.jpg)

```
blender -b -P scripts/blender_clip_frames.py -- model.glb frames/ --clip walk --step 0.1
python scripts/contact_sheet.py frames/ --step 0.1 --out walk.jpg
```

![A walk clip, one frame every tenth of a second, with the floor line](docs/walk-side.jpg)

`blender_measure.py` writes the numbers a technical review needs: triangles, textures, height, lowest point, bones per vertex, clips. `scoreboard.py` prints the table above from the state files.

## Prices and licences

Generator prices, free quotas and licences change often. The skill reads them again with you before you pay for anything or ship a game on it.

## About

Made by Caio Sensini at [Sheep Arcade](https://sheeparcadegames.com), with Claude Code.

MIT licence. See [LICENSE](LICENSE).
