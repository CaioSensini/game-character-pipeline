# Building a skill effect

An effect that looks hand-made is assembled from a few kinds of piece, and each kind has a tool that is good at it. Using the wrong tool for a piece is the usual reason an effect looks cheap: a 3D generator asked for a thin slash returns a crumpled ribbon, and a particle system asked for a solid shard returns confetti.

## Which tool makes which piece

| Piece | Made with | Why | Cost |
|---|---|---|---|
| **Solid object** (shard, rock, ice block, pillar, thrown item) | the 3D generator, finished in Blender | it needs volume, and that is what generators do well | one model each; check the cap first |
| **Thin shape** (slash fan, dash ribbon, ring, cone, bolt) | Blender, by script | a clean mesh with tidy UVs, so the texture can run along it | none |
| **Mask** (brush stroke, crack, lightning, splash) | an image generator, then converted to grayscale | it is a drawing; this is where the hand-made look lives | usually none |
| **Material** (gradient, erosion, stepped colour) | shader or engine code | this is the paint; colour goes here, never into the mask or the mesh | none |
| **Timing** (appear, hold, vanish) | code, in frames at 60 per second | it is what the player feels | none |

Masks are white on black (or gray). Because they carry no colour, one mask serves every character: the material tints it. Say what they are when asked: brush-stroke masks generated with an image tool and processed by script. They are not hand-painted, and nothing in the project should claim they are.

Keep a small library of well-made pieces and recolour them per character. Look in it before making a new piece; make a new one only when no mould fits.

## The first effect is the mould

Build one effect all the way to approval before starting the others: usually the action the player uses most, because it is the one they see most. Record its numbers (sizes relative to the character's reach, frames to appear, hold and vanish, the three colours). The other effects of the character, and later of other characters, start as copies of it with a different palette, size and shards. That is what makes a character's effects look made by one hand.

For a new character, scale sizes by its reach compared with the mould's character.

## Rules that made effects read

These came out of effects that were rejected and then fixed, in a combat game seen from above. Each has its reason; keep the reason and adapt the rule when the game is different. An effect that deals no damage (a heal, a pickup, a jump puff) has no hit area to fit, but it still has to read, come from the gesture and leave quickly.

- **The effect fits the damage.** Measure range, cone and width on the sheet before drawing. The largest piece marks where it hurts. Players learn the hit area from the picture, so the picture must not lie.
- **It is born from the gesture.** It starts at the part of the body that strikes and lies in the real plane of the swing, taken from the animation at the moment of the hit. Two fans parked in the air next to a running character read as decoration, and the fault there is the choreography, not the effect.
- **Few pieces, and fat ones.** A thin, short streak reads as "missing design". Three ribbons of different thickness and a dark shell read as one confident stroke.
- **Dark line, saturated body, hot core.** A dark edge gives the shape its drawing; the core goes brighter than white so it blooms. A light piece next to a dark one reads at any background.
- **It shoots and brakes.** The tip covers most of its travel in the first frames and slows into place (an ease-out with a strong exponent). Linear motion looks mechanical.
- **It is eaten, not faded.** The shape erodes or breaks up from one end. Fading by transparency looks like a mistake being hidden. A plain cut is off the screen in about a third of a second.
- **Only the mark stays.** A scar on the ground or a crack may remain for a few seconds; it tells the story of the hit after the effect is gone.
- **A stronger action looks stronger.** When a game has a light action used all the time and heavier ones used now and then, the heavy one is the light one's drawing, somewhat larger and in a distinct power colour, while the light one takes the colour of the character's material. A special move that looks weaker than the ordinary one is the most common complaint. If the game's actions are all of one weight, tell them apart by shape and colour instead.
- **Straight strokes need a curve and a point.** A band narrowing in a straight line reads as a plank; a stroke flat under the body reads as skis.
- **No accidental symbols.** Two crossed cuts must never be equal, or they read as a cross. Check rings, runes and rays for the same problem.
- **The hit sells it.** A flash on the target, a few frozen frames (three to five), needles or debris at the point of contact. And sound, which is half the effect in the games people remember; it cannot be judged from frames, so the person must listen.

## Testing an effect

- Damage lands once per target, including when a dash and its finishing blow overlap.
- The effect's footprint is no larger than the range plus the target's radius.
- Film it from the game camera, cut into consecutive frames about 0.02 s apart, and judge the sheet, not the memory of how it felt while tuning it.
- Use it ten times in a row. Effects that look fine once often pile into a fog.
