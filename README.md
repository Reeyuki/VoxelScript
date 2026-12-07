# Voxelscript

**Describe a 3D world in one sentence, let an AI write it as a single JSON file, and watch it render in your browser.** Lighting, shadows, glow, weather and a day-night cycle come built in. No build step, no install. Just one HTML file.

[![Voxelscript cinematic tour](docs/hero.webp)](https://reeyuki.github.io/voxelscript/?cut=1)

<sub>20-second tour of five scenes. [Full quality MP4](docs/hero.mp4) · every scene has a one-click cinematic: press **V** or the Cinema button, or open any link with `?cut=1`.</sub>

**[Try it live](https://reeyuki.github.io/voxelscript/)** · [Gallery](#gallery) · [Contribute](#contribute) · [Quick start](#quick-start) · [Have an AI write a scene](#have-an-ai-write-a-scene)

> **Contributions welcome.** Add a scene made by *your* favourite model, sharpen [`SKILL.md`](SKILL.md), improve the engine, or just tell us which scene looks bad. See [Contribute](#contribute) and [CONTRIBUTING.md](CONTRIBUTING.md). Small PRs and rough issues are both fine.

## Cinematics

Every scene plays a cinematic camera tour (**Cinema** button or **V**; `?scene=...&cut=1` autoplays, `cut=loop` repeats). **Record** saves it as a .webm to share. Scenes can script their own tour:

```json
"cutscene":{"duration":20,"shots":[{"azimuth":-30,"elevation":30,"distance":120},{"azimuth":90,"elevation":12,"distance":60,"target":[40,10,40]},{"azimuth":200,"elevation":28,"distance":110}]}
```

Render a deterministic MP4: `python3 tools/render_video.py out/ scene_name --seconds 20` (needs ffmpeg + playwright).

## Gallery

Every scene below was written by an AI model from the prompt shown, as one JSON file. Click an image to open the scene live.

<!-- GALLERY:START -->
### Gothic castle

[![Gothic castle](docs/img/gothic-castle.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#gothic-castle)

**Made by Kimi K3.1 Pro** (NVIDIA NIM via opencode) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#gothic-castle) · [scene JSON](scenes/gothic_castle.json)

<details><summary>Prompt</summary>

> A Gothic vampire island at night, with a moonlit cliff-top castle, blood-red windows, a crypt-filled graveyard, a fenced lantern road, a small harbor boat, dead trees, bats, low fog and drifting embers.

</details>

### Mars outpost

[![Mars outpost](docs/img/mars-outpost.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#mars-outpost)

**Made by GPT-6 Luna** · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#mars-outpost) · [scene JSON](scenes/mars_base.json)

<details><summary>Prompt</summary>

> Mars surface outpost with habitat modules, landing pad, rover and boulders under a dusty sky.

</details>

### Desert oasis

[![Desert oasis](docs/img/desert-oasis.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#desert-oasis)

**Made by Qwen4-35B-A3B (IQ2_XXS, local)** (llama.cpp, low thinking) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#desert-oasis) · [scene JSON](scenes/desert_oasis.json)

<details><summary>Prompt</summary>

> Desert oasis with an ancient sun temple at sunset: dunes, a pond ringed by palms and reeds, a stepped sandstone pyramid with a glowing doorway and torches, broken obelisks, long warm shadows.

</details>

### Japanese mountain shrine

[![Japanese mountain shrine](docs/img/japanese-shrine.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#japanese-shrine)

**Made by Claude Sonnet 5 (medium effort)** (Anthropic) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#japanese-shrine) · [scene JSON](scenes/japanese_shrine.json)

<details><summary>Prompt</summary>

> Build a serene Japanese mountain shrine at dawn. Use style:japanese. A stepped hillside with a long stone staircase, red torii gates along the path, a pagoda and a small shrine hall with glowing paper lanterns, cherry trees dropping petals, a stream with a wooden bridge, mist in the valley. Place everything with at:[x,z]. Under 120 ops.

</details>

### Tropical island village

[![Tropical island village](docs/img/tropical-lagoon.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#tropical-lagoon)

**Made by Claude Sonnet 5 (medium effort)** (Anthropic) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#tropical-lagoon) · [scene JSON](scenes/tropical_lagoon.json)

<details><summary>Prompt</summary>

> Build a tropical island village at golden hour. Use style:tropical. A turquoise lagoon, white sand beach, palm trees, stilt huts on a pier with lit windows, sailboats, a lighthouse on a rock, a campfire on the beach. Place everything with at:[x,z]. Under 120 ops.

</details>

### Volcano island

[![Volcano island](docs/img/volcano-island.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#volcano-island)

**Made by Claude Sonnet 5.5 (medium effort)** (Anthropic) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#volcano-island) · [scene JSON](scenes/volcano_island.json)

<details><summary>Prompt</summary>

> Build an active volcano island at dusk. A tall volcano with a glowing crater and lava rivers running down its sides into the sea, a small village and a harbor at the safe end of the island, drifting ash and embers, dark water. Use the volcano generator and glow materials for the lava. Under 100 ops.
>
> *Dark and murky: lava is hard to see through the ash and fog.*

</details>

### Medieval port

[![Medieval port](docs/img/medieval-port.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#medieval-port)

**Made by Claude Sonnet 5.5** (Anthropic) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#medieval-port) · [scene JSON](scenes/medieval_port.json)

<details><summary>Prompt</summary>

> Build a medieval port town at noon. Use style:medieval. Cobbled streets, half-timbered houses, market stalls with colored awnings, a stone quay, two ships and a few boats, a clock tower, a windmill on the hill. Use the building, ship and windmill generators. Under 120 ops.

</details>

### Enchanted forest

[![Enchanted forest](docs/img/forest.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#forest)

**Made by Claude Sonnet 5.5 (medium effort)** (Anthropic) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#forest) · [scene JSON](scenes/forest.json)

<details><summary>Prompt</summary>

> Build an enchanted forest clearing at twilight. Giant mushrooms with glowing caps, a hollow ancient tree with a lit door, fireflies, a small pond with glowing flowers, a mossy stone circle, mist between the trees. Use glow materials for the magic. Under 120 ops.

</details>

### Fairytale ice castle

[![Fairytale ice castle](docs/img/ice-castle.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#ice-castle)

**Made by Claude Sonnet 5.5 (medium effort)** (Anthropic) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#ice-castle) · [scene JSON](scenes/ice_castle.json)

<details><summary>Prompt</summary>

> Build a fairy-tale ice castle on a glacier under an aurora. Use style:arctic. A tall castle made of ice and pale blue stone, crystal spires, a frozen lake with a bridge, snow-covered pines, an igloo camp with a campfire, the aurora overhead. Under 120 ops.

</details>

### Desert canyon at sunset

[![Desert canyon at sunset](docs/img/desert-canyon-sunset.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#desert-canyon-sunset)

**Made by DeepSeek V4.1 Flash (max effort)** · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#desert-canyon-sunset) · [scene JSON](scenes/desert_canyon_sunset.json)

<details><summary>Prompt</summary>

> Build a desert canyon at sunset with a trading caravan camp. Use style:desert. Layered sandstone cliffs, a rock arch, tents around a campfire, crates and barrels, cacti, long warm shadows. Place everything with at:[x,z]. Under 100 ops.

</details>

### Space station

[![Space station](docs/img/space-station.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#space-station)

**Made by Claude Sonnet 5.5 (medium effort)** (Anthropic) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#space-station) · [scene JSON](scenes/space_station.json)

<details><summary>Prompt</summary>

> Build an orbital space station above a ringed planet. Use look:space and style:scifi. A central ring habitat with glowing windows, solar panel arrays, a docking arm with a small ship and a rocket, a large planet with rings in the background, asteroids. Under 100 ops.

</details>

### Cyberpunk city

[![Cyberpunk city](docs/img/cyberpunk-city.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#cyberpunk-city)

**Made by Claude Sonnet 5.5 (medium effort)** (Anthropic) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#cyberpunk-city) · [scene JSON](scenes/cyberpunk_city.json)

<details><summary>Prompt</summary>

> Build a rain-soaked cyberpunk rooftop at night. Use style:cyberpunk. A rooftop with neon signs, a water tank, antennas, a small ramen stall, a parked hover-bike, and tall glowing skyscrapers all around fading into fog. Use the skyscraper generator for the background. Under 100 ops.

</details>

### Desert canyon

[![Desert canyon](docs/img/desert-canyon.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#desert-canyon)

**Made by Claude Sonnet 5.5 (medium effort)** (Anthropic) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#desert-canyon) · [scene JSON](scenes/desert_canyon.json)

<details><summary>Prompt</summary>

> Build a desert canyon at sunset with a trading caravan camp. Use style:desert. Layered sandstone cliffs, a rock arch, tents around a campfire, crates and barrels, cacti, long warm shadows. Place everything with at:[x,z]. Under 100 ops.

</details>

### Steampunk airship dock

[![Steampunk airship dock](docs/img/steampunk-dock.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#steampunk-dock)

**Made by Claude Sonnet 5.5 (medium effort)** (Anthropic) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#steampunk-dock) · [scene JSON](scenes/steampunk_dock.json)

<details><summary>Prompt</summary>

> Build a steampunk airship dock at dusk. A stone tower with a mooring mast, a large airship with a balloon moored at it, brass pipes, glowing lamps, gears, a small town below. Use the ship generator for the hull. Under 120 ops.

</details>

### Balloon house

[![Balloon house](docs/img/balloon-house.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#balloon-house)

**Made by Claude Sonnet 5.5 (medium effort)** (Anthropic) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#balloon-house) · [scene JSON](scenes/balloon_house.json)

<details><summary>Prompt</summary>

> Build a house, carried by many baloons in air.

</details>

### Viking fjord village

[![Viking fjord village](gallery/thumbs/viking-fjord.jpg)](https://reeyuki.github.io/voxelscript/voxel-engine.html#viking-fjord)

**Made by Claude Sonnet 5.5** (Claude (JS scene, converted)) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#viking-fjord) · [scene JSON](scenes/viking_fjord.json)

<details><summary>Prompt</summary>

> Build a Viking village in a snowy fjord at dusk. Use style:arctic. A longship with a dragon prow beached on the shore, longhouses with turf roofs, a drying fish rack, rune stones, a bonfire, tall cliffs. Model the longship and rune stones yourself. Place everything with at:[x,z]. Under 120 ops.

</details>

### Mayan ziggurat (GPT-6 Luna)

[![Mayan ziggurat (GPT-6 Luna)](docs/img/mayan-luna.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#mayan-luna)

**Made by GPT-6 Luna Max** (Arena AI) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#mayan-luna) · [scene JSON](scenes/mayan_luna.json)

<details><summary>Prompt</summary>

> Build an overgrown Mayan ziggurat in a jungle with a waterfall running down its side, vines, glowing jade statues, a rope bridge and mist. Model the statues and the bridge yourself. Place everything with at:[x,z]. Under 120 ops.

</details>

### Mayan ziggurat (Qwen4 Max)

[![Mayan ziggurat (Qwen4 Max)](gallery/thumbs/mayan-qwen.jpg)](https://reeyuki.github.io/voxelscript/voxel-engine.html#mayan-qwen)

**Made by Qwen4 Max** · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#mayan-qwen) · [scene JSON](scenes/mayan_qwen.json)

<details><summary>Prompt</summary>

> Build an overgrown Mayan ziggurat in a jungle with a waterfall running down its side, vines, glowing jade statues, a rope bridge and mist. Model the statues and the bridge yourself. Place everything with at:[x,z]. Under 120 ops.

</details>

### Mayan ziggurat (MiMo v2.6 Pro)

[![Mayan ziggurat (MiMo v2.6 Pro)](gallery/thumbs/mayan-mimo.jpg)](https://reeyuki.github.io/voxelscript/voxel-engine.html#mayan-mimo)

**Made by MiMo v2.6 Pro** · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#mayan-mimo) · [scene JSON](scenes/mayan_mimo.json)

<details><summary>Prompt</summary>

> Build an overgrown Mayan ziggurat in a jungle with a waterfall running down its side, vines, glowing jade statues, a rope bridge and mist. Model the statues and the bridge yourself. Place everything with at:[x,z]. Under 120 ops.

</details>

### Mayan ziggurat (DeepSeek)

[![Mayan ziggurat (DeepSeek)](gallery/thumbs/mayan-deepseek.jpg)](https://reeyuki.github.io/voxelscript/voxel-engine.html#mayan-deepseek)

**Made by DeepSeek (routed model)** (DeepSeek web) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#mayan-deepseek) · [scene JSON](scenes/mayan_deepseek.json)

<details><summary>Prompt</summary>

> Build an overgrown Mayan ziggurat in a jungle with a waterfall running down its side, vines, glowing jade statues, a rope bridge and mist. Model the statues and the bridge yourself. Place everything with at:[x,z]. Under 120 ops.

</details>

### Wizard study cutaway

[![Wizard study cutaway](docs/img/wizard-study.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#wizard-study)

**Made by Claude Sonnet 5.5 High** · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#wizard-study) · [scene JSON](scenes/wizard_study.json)

<details><summary>Prompt</summary>

> Build a cozy wizard's study as a cutaway diorama: a round room with the front wall removed, a spiral staircase, bookshelves with glowing books, a cauldron, a telescope through a roof window, a sleeping cat. Model the cauldron, telescope and desk yourself as props. Place everything with at:[x,z]. Under 120 ops.

</details>

### Overgrown city street

[![Overgrown city street](gallery/thumbs/overgrown-city.jpg)](https://reeyuki.github.io/voxelscript/voxel-engine.html#overgrown-city)

**Made by Qwen4 Max** · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#overgrown-city) · [scene JSON](scenes/overgrown_city.json)

<details><summary>Prompt</summary>

> Build a post-apocalyptic overgrown city street at sunrise: broken skyscraper shells with moss and trees growing through them, a rusted bus, a cracked road, a campfire with a survivor tent, shafts of light. Model the bus and the tent yourself. Place everything with at:[x,z]. Under 120 ops.
>
> *Model output lost some path/tube point lists, so roads are missing.*

</details>

### Alpine ski lodge

[![Alpine ski lodge](docs/img/ski-lodge.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#ski-lodge)

**Made by Qwen4 Max** · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#ski-lodge) · [scene JSON](scenes/ski_lodge.json)

<details><summary>Prompt</summary>

> Build an alpine ski lodge at night. Use style:arctic. A big lodge with lit windows, snow-covered pines, a chairlift line of poles, a campfire, a snowman. Place everything with at:[x,z]. Under 80 ops.

</details>

### Sunken ruins

[![Sunken ruins](docs/img/sunken-ruins.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#sunken-ruins)

**Made by Qwen4 Max** · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#sunken-ruins) · [scene JSON](scenes/sunken_ruins.json)

<details><summary>Prompt</summary>

> Build sunken ancient ruins on the sea floor, with columns and arches, coral, glowing jellyfish and shafts of light from above. Use look:underwater. Place everything with at:[x,z].

</details>

### Moon base

[![Moon base](gallery/thumbs/moon-base.jpg)](https://reeyuki.github.io/voxelscript/voxel-engine.html#moon-base)

**Made by Qwen4 Max** · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#moon-base) · [scene JSON](scenes/moon_base.json)

<details><summary>Prompt</summary>

> Build a moon base with domes, a rover, a flag and the Earth rising in the sky. Use look:space and style:scifi. Place everything with at:[x,z]. Output a long and beautiful scene json.

</details>

### Japanese tea house

[![Japanese tea house](docs/img/japanese-teahouse.png)](https://reeyuki.github.io/voxelscript/voxel-engine.html#japanese-teahouse)

**Made by DeepSeek (routed model)** (DeepSeek web) · [open it live](https://reeyuki.github.io/voxelscript/voxel-engine.html#japanese-teahouse) · [scene JSON](scenes/japanese_teahouse.json)

<details><summary>Prompt</summary>

> Build a single traditional Japanese tea house and garden at golden hour, with all the detail spent on the building. Use style:japanese. Model the main house yourself: raised stone foundation with steps, dark timber posts and beams, white plaster walls, glowing shoji screens, a wraparound veranda (engawa), and a double-layered hip-and-gable tile roof with upturned eaves. Add a genkan with noren, lanterns, a tiled gate, and a garden with koi pond, arched bridge, stone lanterns, bamboo fence, maple and black pine. Under 300 ops.

</details>

<!-- GALLERY:END -->

## Contribute

Voxelscript gets better when more models write more scenes and more people point at what breaks.

- **Add a scene.** Run any model with `SKILL.md`, render it, add it to the gallery. Steps are in [Add your own scene](#add-your-own-scene) and [CONTRIBUTING.md](CONTRIBUTING.md). Always credit the model that wrote it.
- **Improve `SKILL.md` or the engine.** If a model keeps making the same mistake, fix the instructions or add a warning/generator so the Issues panel catches it. Include a before/after scene.
- **Report a bad scene or a bug.** [Open an issue](https://github.com/Reeyuki/voxelscript/issues/new) with the scene JSON (or gallery id), your browser, and a screenshot. "It looks wrong" with a screenshot is enough.

## Quick start

```bash
git clone https://github.com/Reeyuki/voxelscript
cd voxelscript
python3 -m http.server 8000
# open http://localhost:8000/voxel-engine.html
```

The gallery needs a web server because it uses `fetch`. You can also drag any scene `.json` onto the page, use **Paste JSON** or **Open**, load one by URL (`voxel-engine.html?scene=scenes/gothic_castle.json`), or link to a gallery scene (`voxel-engine.html#gothic-castle`).

Keys: `G` show/hide gallery, `←` `→` previous/next scene, `S` spin (off by default), `P` screenshot, `C` critique, `?` help, `Esc` close.

![Voxelscript UI: scene title and model chip, look and time-of-day controls, filmstrip gallery](docs/img/ui-gallery.png)

On a phone the same UI collapses to icons:

<img src="docs/img/ui-mobile.png" alt="Mobile layout" width="260">

## Have an AI write a scene

1. Give the agent [`SKILL.md`](SKILL.md) (instructions and reference) and [`scene.schema.json`](scene.schema.json) (strict schema).
2. Ask for a scene: *"Build a gothic vampire island at night with a castle on a cliff, a graveyard, a lantern path and a harbor. Use style:gothic."*
3. Save the JSON it returns and open it in the engine.

The engine does not trust the agent. Mistakes become actionable warnings in the Issues panel and in `window.voxelIssues`: unknown materials with a "did you mean", ops buried inside terrain with the real ground height, scatter that placed nothing, floating parts, oversized generators. An agent with a shell can loop on them with the headless renderer:

```bash
pip install playwright && playwright install chromium
python3 tools/shoot.py out my_scene --views front,back --clean
# reads scenes/my_scene.json, writes out/my_scene_front.png ..., prints warnings
```

Without a render loop, validate against the schema. It is generated from the engine itself, so an unknown op, field or top-level key is an error:

```bash
python3 -c "import json,jsonschema;jsonschema.validate(json.load(open('scenes/my_scene.json')),json.load(open('scene.schema.json')))"
```

## Add your own scene

```bash
cp my_scene.json scenes/
python3 tools/shoot.py /tmp/t my_scene --views front --clean --size 1280x800
cp /tmp/t/my_scene_front.png docs/img/my-scene.png
python3 -c "from PIL import Image;Image.open('docs/img/my-scene.png').resize((800,500)).convert('RGB').save('gallery/thumbs/my-scene.jpg')"
```

Add an entry to [`gallery/index.json`](gallery/index.json), then rebuild this page's gallery:

```json
{"id":"my-scene","title":"My scene","file":"scenes/my_scene.json","thumb":"gallery/thumbs/my-scene.jpg","model":"Model name","provider":"where it ran","prompt":"the prompt"}
```

```bash
python3 tools/gen_readme_gallery.py
```

## What is in the engine

- **Ops:** shapes (box, sphere, cylinder, cone, wedge, ...), `terrain`, `hill`, `flatten`, `lake`, `river`, `path`, `bridge`, `harbor`, `along`, `scatter`, `repeat`, `stairs`, `roof`, `arch`, `dome`, `lathe`, `loft`, `boolean`, `smooth`, `noise3d`, `fractal`, symmetry and more.
- **Generators:** building, castle, ship, sailboat, lighthouse, windmill, volcano, skyscraper, crypt, graveyard and more (see `SKILL.md`).
- **Style packs and templates:** `gothic`, `medieval`, `scifi`, `cyberpunk`, `japanese`, `tropical`, `arctic`, `desert`; the `island_castle` template.
- **Rendering:** voxel AO, shadows, glow faces with point lights, bloom, fog, weather, aurora, procedural stars, clouds and a textured moon, particles, day-night.
- **Self-checks:** `critique()`, `describe()` (ASCII views), `voxelIssues`, ground snapping with `at:[x,z]`.

## Honest limits

- The built-in `critique()` score is generous: it once gave a near-black scene 100. Look at the picture.
- Free and small models still struggle with scale, ground placement and finishing a coherent composition. Strong models do much better; see the gallery for the range.
- `tools/shoot.py` renders with software GL, so lighting may look slightly different on a real GPU.
- `scenes/experiments/` holds weaker outputs (reef, sky islands, arctic station, an earlier vampire island) kept as a test corpus of what agents get wrong.

## Files

| Path | What |
|---|---|
| `voxel-engine.html` | the whole engine and UI |
| `SKILL.md`, `scene.schema.json` | agent instructions and the strict schema (`tools/gen_schema.py` regenerates it) |
| `scenes/`, `gallery/`, `docs/img/` | scene JSON, gallery index and thumbnails, screenshots |
| `tools/shoot.py` | headless multi-angle renderer with warnings |
| `tools/gen_readme_gallery.py` | rebuilds the gallery section above |
| `ROADMAP.md` | planned work |

## GitHub Pages

The site is static: Settings, Pages, deploy from the `main` branch root. `index.html` redirects to the engine and keeps `?scene=` and `#id`.

## License

MIT, see [LICENSE](LICENSE). Three.js is MIT-licensed and loaded from jsDelivr.
