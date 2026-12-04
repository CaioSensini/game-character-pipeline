# The stages

Each stage has a goal, the steps, a self-check to run before showing anything, and a delivery. The delivery is a short file (25 lines is plenty) in the character's folder: the files produced, the measurements, what was spent, what is still weak, what was learned. It is written for a reader with an empty chat.

Contents: 1 Concept · 2 Shape · 3 Finish · 4 Rig and animation · 5 Skills · 6 Line-up

Run only the stages marked in scope in `project.md`, in this order. When the person brings a piece that already exists (a drawing, a model, a rig), put it in the character's folder, run that stage's self-check and its critic on it as it is, and continue from there. The examples below (attacks, deaths, hit areas) come from a combat game; a character that does not fight simply has none of those, and that is not a gap to fill.

---

## 1. Concept

**Goal:** a drawing of the character, front and back, that the person approves and that can actually be built, rigged and animated.

1. Write the character sheet from `templates/character-sheet.md`: who it is, role in the game, size, its actions exactly as the interview recorded them (the game's names, as many as the game has, or none), and the clip list the game needs for it.
2. Draw it with the image generator: front and back, neutral pose, limbs away from the body, plain background, no cast shadow. A neutral pose with separated limbs is what a 3D generator and a rig both need; a dramatic pose gives fused arms and a model that cannot bend.
3. Think now about what the character does. A part that is thrown, stretches, opens, glows or spins has to be a separate piece or have its own bone from the model onwards. Mark those parts on the sheet.
4. Run the **planning check** (`critics/planning.md`). It returns risks and a go / no-go, not a score. Fix what it finds in the drawing; it is the cheapest place to fix anything.
5. Show the person the drawing and the sheet. Their approval freezes the design: from here the model is made to match the image, and a doubt is a short question before building, not a quiet change.

**Self-check:** front and back agree with each other; every joint that must bend is in flesh, not under a rigid plate; the silhouette reads when filled black and shrunk to the size it has in the game; nothing reads as something unintended from any side (a face, a symbol, a logo).

**Delivery:** approved images in `concept/`, the sheet, the planning check's risk list with what was done about each.

---

## 2. Shape

**Goal:** a raw 3D model that matches the approved drawing closely enough to be worth finishing.

1. Generate from the approved front image, with the back image as a second view when the tool supports multi-view. Use the settings the tool recommends for characters; ask for texture with lighting removed (unlit albedo) so the game's own light is not fighting a baked one.
2. Check the price on the button before pressing it. Log it.
3. Render the turnaround: `blender -b -P scripts/blender_turnaround.py -- <model> <outdir>`.
4. If it came out soft, melted or wrong, use the tool's free retry before paying for another. If the same part fails twice (thin spikes, fingers, a tail), that part is beyond the generator: plan to build it in Blender in stage 3 instead of rolling again.
5. Show the person the raw model next to the drawing and wait for the yes. This is their first fixed approval.

**Self-check:** the main masses and proportions match; limbs are not fused to the body or to each other; nothing important is missing or invented; the mesh is one sensible object, not a shell around a void.

**Delivery:** raw model in `model/raw/`, the turnaround sheet, credits spent.

---

## 3. Finish

**Goal:** a clean, game-weight model with a working face, that looks like the drawing from every side, including the back.

1. Work in Blender by script, so every step can be re-run. Copy a previous character's script as the base when there is one.
2. Straight, hard pieces (blades, plates, tools) are rebuilt as exact geometry; organic parts keep the generated surface.
3. The face: eyes as their own mesh with a lid that closes, a mouth that opens with an inside (not a hole into the void), teeth with roots. A face that cannot move is the most common reason an otherwise good character scores as "a mask".
4. Parts the sheet marks as separate are separated now, with their hidden ends closed.
5. Reduce to the triangle budget in `project.md` and bake to the texture size there. Feet on the ground at height zero, facing the engine's forward axis, real-world scale.
6. Measure: `blender -b -P scripts/blender_measure.py -- <model>` writes the numbers the technical critic reads.

**Self-check (all of it, every time):**
- lowest point at or above the ground; triangle count within budget;
- mouth open, seen from the side, does not show through to the back; lids close without a dark frame;
- nothing loose or intersecting when limbs are posed 45 degrees each way;
- filled black, seen from front, side, back and top, shows no unintended face, symbol or shape;
- at game-camera angle and at game size the face still reads;
- lines are continuous, no stair-stepping; no smeared or camouflage-like patches; no seam that is not in the drawing;
- claws, fingers and other small ends are clean; the back is as cared for as the front.

**Delivery:** finished model in `model/`, one or two sheets (drawing next to model; front, side, back, face, game camera, game size), the measurements.

**Approval:** the person, then the **design** critic and the **technical** critic. If this is the first character, write `style-guide.md` once it passes.

---

## 4. Rig and animation

**Goal:** the clip list from the sheet, moving like a living thing with weight.

1. Build the skeleton for this body. Auto-rig services assume a human; check what they miss (jaw, lids, tail, extra limbs, loose parts) and add it. Rigid pieces are weighted fully to one bone.
2. Prove the rig first: pose it to the extremes each clip needs and render them. A rig that cannot hold the poses will not be saved by animation.
3. Make the clips by the route `project.md` chose (see `engines.md`): keyframed in Blender by script, presets or a motion library for humanoids, or procedural in engine code (walking, breathing, blinking and looking are often better procedural because they adapt to speed and never slide).
4. Record each clip as consecutive frames, about 0.05 s apart, from two angles, one of them close, and build sheets with `scripts/contact_sheet.py`. The time goes in the corner of every frame so a defect can be named by its time. Clips that live in the model file are rendered with `blender -b -P scripts/blender_clip_frames.py -- <model> <outdir> --clip <name>` (add `--view three-quarter --close` for the second angle); anything driven by engine code is captured in the engine at a fixed time step (see `engines.md`).

**Self-check** (the lines that apply to the clips on this character's list): a planted foot stays where it is while planted; each step covers the distance travelled; turning is done by stepping, not by spinning on the spot; the torso shifts and twists with the step instead of riding on the legs like a box; skin bends at every joint without gaps or rubber stretching; eyes blink and the mouth works; death reads as a body collapsing, with parts landing at different times, and ends in a plausible pose; nothing passes through the ground or itself.

**Delivery:** rig and clips in `rig/` and `anim/`, the contact sheets, the list of clips with duration and loop or not.

**Approval:** the **animation** critic. If stage 5 is not in scope, this is the last building stage: put the character in the game and let the person see it moving there before calling it done. That is their second fixed approval.

---

## 5. Skills

**Goal:** the visual effect of each action the sheet marks as needing one, in the engine, reading clearly at the game camera.

This stage exists only when the character has such actions. "Skills" is this file's name for the stage; in the chat use what the game calls them. The list is the sheet's: do not add an action the game does not have, or drop one because it does not fit a pattern.

Read `effects.md` first; it has the recipe (which tool makes which piece) and the rules that separate an effect that reads from a pile of particles.

1. For each action, write down from the sheet where it takes effect (its area and range, if it has them) before drawing anything. The effect has to fit where the game applies it.
2. Build the first effect fully and get it approved; it becomes the mould. The others reuse its pieces with different colour, size and shards, which is what keeps one character's effects looking like one hand made them.
3. The choreography matters as much as the effect: if the pose at the moment it takes effect is wrong, no effect fixes it.
4. Hook each effect to the action through the game's own code and input. Do not add or change a control to test it; if the game has no way to trigger the action yet, ask the person how they want to test, and remove anything temporary afterwards.
5. Record from the game camera as consecutive frames, about 0.02 to 0.03 s apart, and build the sheets. Include one frame or overlay showing the real area of effect when the action has one.
6. Up to three test rounds per action before the critic; past that the idea is probably wrong, not the tuning.

**Self-check:** the effect covers the area the game uses and no more; it starts from the body part that acts and follows the real plane of the gesture; few, large pieces; it is gone from the screen in about a third of a second, except a mark meant to stay; a hit lands once per target; actions of different weight look different, and a strong one never looks weaker than a light one.

**Delivery:** effect assets and code in `vfx/`, the sheets, the numbers (size, appear / hold / vanish in frames) for each effect.

**Approval:** the **skills** critic, then the person playing it. This is their second fixed approval, and the only real test of feel.

---

## 6. Line-up

**Goal:** the new character belongs with the ones already approved.

From the second character on. Render every approved character and the new one at the same scale, light and camera on one sheet, plus the game-size row. Call the **line-up** critic with the sheet and `style-guide.md`. A character can be excellent alone and still wrong for the set: half a head too realistic, a different line weight, a palette from another game.

Skip this stage for the first character; it is the one the guide is written from.
