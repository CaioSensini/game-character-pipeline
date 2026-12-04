# Engines

The stages are the same in any engine. What changes is the file format, where animation lives, and how the review frames are captured. Two routes have been used in real projects with this pipeline: Unity, and a web game on three.js. Anything else (Godot, Unreal) follows the same logic, but treat the details below as unverified there and check the engine's own documentation.

## Unity

- **Model in:** FBX from Blender, with the scale and axis conversion applied on export. Textures as separate files.
- **Where animation lives:** a mix. Attacks and skill choreographies are keyframed in Blender (by script, so they can be regenerated) and exported with the FBX. Walking, breathing, blinking, looking and reacting to hits are often better written as code that moves the bones each frame: procedural steps place each foot where the ground is and cannot slide, and they adapt to any speed. Use Blender first to prove the rig can hold every pose the code will ask for.
- **Effects:** meshes for thin shapes from Blender, masks as textures, a shader for the paint, a script for the timing.
- **Capturing frames:** play in the editor at a fixed time step and save a screenshot per step from the game camera and from a close camera. Fixed step matters: frames captured in real time are unevenly spaced and hide sliding.
- **Watch for:** only one process should write to the project at a time, so never edit assets from a script while the editor is importing; compile and run the edit-mode tests before filming.

## Web (three.js)

- **Model in:** GLB. Keep it light, because it is downloaded before anything shows: compressed textures (WebP or KTX2), quantised meshes, one file per character with its clips inside.
- **Where animation lives:** clips inside the GLB, played with an `AnimationMixer`. Presets from the 3D generator or a motion library work well for humanoids; for other bodies, keyframe in Blender. Small procedural layers (blink, look-at, lean into the turn) are added in code on top of the clip.
- **Performance is part of quality.** A character that drops the page to a slideshow fails, whatever it looks like. Measure on a machine with no graphics card (software rendering), which is the worst case and more common than expected in browsers. Real-time point lights and shadow maps are usually what makes a web scene heavy; baked ground lighting and a soft blob shadow under the character cost almost nothing.
- **Capturing frames:** a headless browser with a script that advances the mixer by a fixed step and takes a screenshot each time.
- **Budgets to start from** (adjust to the game): 10 to 25 thousand triangles and one 1K or 2K texture per character.

## When there is no game yet: the test scene

A project that is still an empty folder has nowhere to look at a character. With the person's yes (see the interview), set up the smallest thing that answers "how does it look and move in the game":

- **What it is:** one scene with a flat floor in a neutral mid-grey, one light close to what the game will use, the camera at the angle and distance from `project.md`, and the character standing at its game size. A second, close camera for review frames. Nothing else.
- **Web:** a single page with three.js that loads the GLB, plays a clip by name and can advance time by a fixed step for capture. No build step unless they already use one.
- **Unity:** a new project from the built-in 3D template, one scene, the model under `Assets/Characters/<name>/`. Creating a Unity project needs the editor installed and their licence accepted, which is theirs to do; tell them the two clicks and wait.
- **No engine chosen:** recommend the web scene for a first look, because it needs nothing installed beyond a browser. The model and its clips are engine-neutral files, so moving later costs an export, not a redo.
- **Where it lives:** in the project, in a folder named for what it is (`test-scene/`), with a three-line README saying how to open it. List everything you created in the handoff.
- **Keep it honest:** camera and size written in `project.md` are provisional until a real game exists. When it does, re-capture the review sheets there before trusting old scores.

For actions with effects, the test scene needs a way to trigger each one. Add the simplest possible trigger, say it is temporary and belongs to the test scene only, and do not present it as the game's controls.

## Budgets by platform, as starting points

| Platform | Triangles per character | Largest texture | Bones |
|---|---|---|---|
| Web, mobile | 10k to 25k | 1K to 2K | under about 60 |
| PC, console, stylised | 20k to 40k | 2K to 4K | under about 120 |
| PC, console, hero in close-up | 40k to 100k | 4K | as needed |

Many characters on screen at once pull every number down. Write the chosen budgets in `project.md`; the technical critic holds the model to those, not to this table.
