# Tools

Settle this in stage 0, before anything is generated. Ask what the person already has and pays for, then pick one tool per job and write the choice in `project.md`.

Prices, quotas and licences below were read on the vendors' own pages on 4 December 2026. They change often, and some vendors' pages disagree with each other. Before the person pays for anything or ships a game on it, open the vendor's pricing and terms pages and read them again. Where this file says "not confirmed", it means exactly that: do not fill the gap with a guess.

Contents: What is needed · Checking the machine · Connections, asked for up front · 3D generators · The free route and what it costs · Rig and animation · Images and masks · Licences

## What is needed

| Job | Needed | Notes |
|---|---|---|
| Finish, rig, measure, render review sheets | **Blender** (free) | Required. Everything in stages 3 and 4 runs in it by script. Any version from 4.3 on; see "Blender versions" below. `scripts/preflight.py` finds every copy on the machine and names the newest. |
| The game itself | **Unity** or a web game on **three.js** | The two routes this pipeline has been used on (see `engines.md`). Unity Personal is free up to $200,000 a year in revenue and funding. |
| Concept drawings and effect masks | an image generator; **Canva** by default | Any generator that can hold a style across images works. |
| The 3D model | a 3D generator; **Tripo** by default | The stage that most decides the final quality, and the one worth paying for. |
| Review sheets | Python with Pillow | `pip install pillow` |

Say this to the person plainly: Blender, the engine and an image tool are needed whatever they choose; the 3D generator is where money buys quality. Leave out what the scope does not use: a project that stops at the model needs no engine.

## Checking the machine

`python scripts/preflight.py` reports what is installed: Blender and its version, Python, Pillow, and the engines it can find. Run it before the tools question, and again after anything is installed. With `--test-blender` it also proves the Blender scripts run on that copy.

When something is missing or too old:

1. Tell the person what it is, why this scope needs it, that it is free (or what it costs), and roughly how big the download is.
2. Offer to install or update it for them, and name the command you would run (the system's package manager where there is one: `winget` on Windows, `brew` on macOS, the distribution's own on Linux; `pip install pillow` for Pillow). Do it only on their yes. Installing software changes their machine, and some installers show a licence or ask for an administrator password: those are theirs to accept or type.
3. Ask whether anything of theirs depends on the version already installed, and tell them what the update does to it before running it. Blender versions can live side by side, but a package manager may not leave them so: `winget install` on Windows removed an installed 4.3 when it put in 5.3. To keep the old one, use the installer or the zip from blender.org instead.
4. Run the preflight again and show the result.

If they prefer to install it themselves, give them the official download page and wait.

### Blender versions

The scripts are not tied to one release. They need 4.3 or later, and whatever the person has from there on is used as it is, with no request to change it. Blender will keep releasing versions after this file was written; assume a new one works until it shows otherwise.

- **4.3 or later:** go ahead. `python scripts/preflight.py --test-blender` runs the three Blender scripts on a tiny model built on the spot, in under a minute. Run it once in stage 0 when the scope has Blender work, so a problem shows before the first stage and not in the middle of one.
- **A Blender script fails during the work:** run `--test-blender` to tell a version problem from a problem with this model. If the test passes, the fault is in the model or the call. If it fails, the release changed something the script uses. Such changes are usually a renamed property or a moved setting: read the error, and fix the script if it is that small. If it is not, tell the person plainly that the scripts do not run on their version, name the versions the report lists as known to work, and let them choose between installing one of those next to theirs and waiting for a fix.
- **Older than 4.3:** recommend updating to the current release, whatever it is on that day, and not to 4.3 or any other particular number. Then run the test on it.

## Connections, asked for up front

The lead works best when it can reach the generators itself: it starts a generation, waits for it and saves the file, and the person only approves. So settle connections in stage 0, in one message, before any stage starts:

1. Look at which tools this chat already has (a connected 3D generator, an image generator, the engine's editor bridge if there is one).
2. Tell the person which connections this scope needs and which are missing, in a short list: what each is for, and that connecting is done on their side, in their Claude settings or on the vendor's page.
3. Point them to the vendor's own setup page instead of improvising an install command. Tripo, Meshy and Hyper3D each publish a connector (an MCP server): developers.tripo3d.ai, meshy.ai/mcp, hyper3d.ai/features/mcp. Canva is in the connector list of the Claude apps. Never ask them to paste an API key or a password into the chat.
4. Wait for them to say it is connected, then check that the tools are really there before going on.

If they cannot or do not want to connect a service, the pipeline still works by hand: write the exact prompt and settings for them, they generate on the site and save the file into the folder you name (`concept/` for drawings, `model/raw/` for models). Ask them to read you the price on the button before they press it, and log it. Say once that this way is slower, then do it without complaint.

## 3D generators

| | Tripo | Meshy | Rodin (Hyper3D) |
|---|---|---|---|
| Paid entry | Pro, $20 a month, 3,000 credits (about 200 models) | Starter $10 a month (250 credits, 20 downloads); Pro $20 a month (1,000 credits, unlimited downloads) | Creator $30 a month (about 60 models) |
| Free tier | 200 credits a month (about 13 models), older model only for export, 15 exports, outputs public | 100 credits a month; 10 downloads a month, and only untextured models from the light model | a $0 plan with no monthly credits stated; not confirmed what can be downloaded |
| Paid outputs | private, commercial use | private, owned by the customer | "any use" from Creator up |
| Auto-rig | yes, 20 credits; bodies listed in the API: biped, quadruped, six and eight legs, bird, snake, fish, other | yes, 5 credits, plus 3 per animation; biped and quadruped; input must be a textured GLB under 380k triangles | none found |
| Reach from the chat | MCP on every plan; pay-as-you-go API | remote MCP on every plan; API from Pro | MCP billed to the plan; API on Business only |

**Recommend, in this order:**

1. **Tripo, paid plan.** It is what this pipeline was built and tuned on: multi-view input (front and back drawings), unlit texture, a free retry on a bad result, and rig types beyond the human body. One character usually needs one model generation.
2. **Meshy, Pro.** Same level, same price. Use it if the person already pays for it or has no Tripo credits left. Its rig covers bipeds and quadrupeds only, so anything else is rigged in Blender.
3. **Rodin**, if they already have it. Plan to rig in Blender or elsewhere.

No other generator at this level was verified. If the person names one, read its pricing and terms pages with them before using it.

## The free route and what it costs

If the person does not want to pay, say what they are giving up, then help them do it well anyway.

| Free option | What you get | What it costs |
|---|---|---|
| **Tripo free tier** | about 13 models a month from the previous model | lower detail than the paid model; outputs are public; the right to use them commercially is unclear (see Licences) |
| **Meshy free tier** | 10 downloads a month | downloads have no texture, so the whole paint job is done in Blender or by projecting the concept; licence is CC BY 4.0 (credit Meshy) |
| **Hunyuan3D 2.1**, run on their own machine or the public demo on Hugging Face | unlimited on your own GPU | needs a strong graphics card (10 GB for shape, 21 GB for texture, 29 GB for both); no rig; the licence does not apply in the EU, the UK or South Korea |
| **TRELLIS / TRELLIS.2** (Microsoft), own machine or public demo | unlimited on your own GPU; MIT licence | 16 GB of video memory for TRELLIS, 24 GB for TRELLIS.2; no rig; the public demos queue and have limits |

What changes in the pipeline on the free route:

- Expect more work in stage 3. Softer shapes, weaker faces and missing backs get rebuilt in Blender instead of regenerated.
- Budget the texture step on its own. With an untextured download the paint is done by projecting the approved front and back drawings onto the model and fixing the seams.
- The cuts in `project.md` stay the person's choice, but be honest: reaching design 8 from a free model usually takes several more rounds than from a paid one. Offer the Sketch level first, and paying for the one or two characters that prove worth it.
- The rig is done in Blender (see below).

## Rig and animation

| Tool | Cost | Good for | Limits |
|---|---|---|---|
| The generator's auto-rig (Tripo, Meshy) | credits | a first skeleton in a minute | misses jaw, eyelids, tails, loose parts; check every joint by posing it |
| **Blender**, by script | free | any body; the only route for odd creatures; rigs that can be regenerated | takes the most work |
| **Rigify** (Blender add-on) | free | starting skeletons for a human, cat, wolf, horse, shark | it builds bones and controls; binding the mesh to them is a separate step |
| **Mixamo** | free with an Adobe account; royalty-free for commercial projects | humanoid rig and a large motion library | two-legged humanoids only |
| **AccuRIG** | free | humanoid auto-rig with fingers; exports FBX | humanoid bodies |
| **Cascadeur** | free version cannot export FBX and is non-commercial; Indie $19 a month | physics-assisted keyframing of attacks and jumps | the free version is for learning, not for shipping |

Rule of thumb: humanoid at Sketch or Game level, use an auto-rig and a motion library and spend the effort on the attacks. Anything that is not a human (four legs, a blob, a thing with a shell), build the skeleton in Blender and animate by script or in engine code; the libraries will not fit and forcing them shows.

## Images and masks

| Tool | Free | Notes |
|---|---|---|
| **Canva** | a shared monthly AI allowance on the free plan, no number published; Pro has ten times more | The default here. Works for concept drawings and for the white-on-black brush masks of effects. |
| **Leonardo** | 150 tokens a day, creations public | |
| **Gemini app** | image generation without a paid plan, limits not published | |
| **FLUX.1 schnell with ComfyUI**, own machine | no limit; Apache 2.0, commercial use allowed | needs a graphics card and setup |

For concepts, the tool matters less than the brief: front and back, neutral pose, plain background, and the style guide quoted every time.

## Licences

The person is going to build a game on these files, so check before stage 2, not after.

- **Paid plans** of Tripo, Meshy and Rodin state private outputs and commercial use.
- **Tripo free tier:** on 4 December 2026 Tripo's own pages disagreed. The pricing page said non-commercial; a product page said commercial with attribution, with the IP belonging to Tripo; the terms said free outputs are public and anyone may use them commercially. Until those agree, treat a free Tripo model as public and not exclusively the person's, and use a paid plan for a commercial game.
- **Meshy free tier:** CC BY 4.0. Commercial use is allowed with credit to Meshy.
- **Hunyuan3D:** its community licence excludes the EU, the UK and South Korea, and needs a separate licence above one million monthly users.
- **TRELLIS:** MIT.
- **Mixamo:** royalty-free for personal and commercial projects.
- **Stores:** Steam asks developers to disclose AI-generated content. Keep `credits.md` current so the list exists when it is needed.

Write the plan and licence of each tool in `project.md` when it is chosen, with the date it was read.
