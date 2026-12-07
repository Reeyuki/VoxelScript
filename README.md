# Voxelscript

A single-file voxel scene renderer for the browser, built so an AI agent can write a whole 3D scene as **one JSON file**. Open `voxel-engine.html`, drop the JSON in, and get ambient occlusion, soft shadows, glow lights, bloom, weather, a day-night cycle and a built-in gallery. No build step. The only dependency is Three.js, loaded from a CDN.

![Gothic castle](docs/img/gothic-castle.png)
*Gothic vampire island, written by Kimi K3.1 Pro from a one-sentence prompt (see [Gallery](#gallery)).*

## Quick start

```bash
python3 -m http.server 8000
# open http://localhost:8000/voxel-engine.html
```

The gallery needs a web server (it uses `fetch`). You can also drag a scene `.json` onto the page, use **Paste JSON** / **Open**, or load one by URL: `voxel-engine.html?scene=scenes/gothic_castle.json`. Links like `voxel-engine.html#gothic-castle` open a gallery scene directly.

### GitHub Pages

It is static, so Pages works as is: Settings, Pages, deploy from the `main` branch root. `index.html` redirects to the engine and keeps `?scene=` and `#id`. Pages on a private repo needs a paid GitHub plan; make the repo public for the free tier.

## Have an AI write a scene

1. Give the agent [`SKILL.md`](SKILL.md) (instructions) and [`scene.schema.json`](scene.schema.json) (strict schema, generated from the engine by `tools/gen_schema.py`).
2. Ask for a scene: *"Build a gothic vampire island at night with a castle on a cliff, a graveyard, a lantern path and a harbor. Use style:gothic."*
3. Save its JSON output and open it in the engine.

The engine does not trust the agent. Mistakes become **actionable warnings** shown in the Issues panel and in `window.voxelIssues`, for example: unknown materials with a "did you mean", ops buried inside the terrain with the actual ground height, scatter that placed nothing and why, giant generators, floating parts. An agent with a shell can loop on them using the headless renderer below.

```bash
pip install playwright && playwright install chromium
python3 tools/shoot.py out my_scene --views front,back --clean
# reads scenes/my_scene.json, writes out/my_scene_front.png ..., prints warnings
```

## What is in the engine

- **Ops**: shapes (box, sphere, cylinder, cone, wedge, ...), `terrain`, `hill`, `flatten`, `lake`, `river`, `path`, `bridge`, `harbor`, `along`, `scatter`, `repeat`, `stairs`, `roof`, `arch`, `dome`, `lathe`, `loft`, `boolean`, `smooth`, `noise3d`, `fractal`, symmetry and more.
- **Generators**: castle, crypt, graveyard, deadtree, lighthouse, ship, windmill, skyscraper, ... (see `SKILL.md`).
- **Style packs and templates**: `gothic`, `medieval`, `scifi`, `cyberpunk`, ...; the `island_castle` template.
- **Rendering**: voxel AO, shadows, glow faces plus point lights, bloom, fog, weather (snow, moss), aurora, moon, particles, day-night.
- **Self-checks**: `critique()`, `describe()` (ASCII views), `voxelIssues`, ground-snapping with `at:[x,z]`.

## Gallery

Scenes are listed in [`gallery/index.json`](gallery/index.json) with the model that made each one. The gallery drawer shows it as a "made by" chip.

| Scene | Made by | Prompt |
|---|---|---|
| ![](docs/img/gothic-castle.png) **Gothic castle** | Kimi K3.1 Pro (NVIDIA NIM, via opencode) | A Gothic vampire island at night, with a moonlit cliff-top castle, blood-red windows, a crypt-filled graveyard, a fenced lantern road, a small harbor boat, dead trees, bats, low fog and drifting embers. |
| ![](docs/img/mars-outpost.png) **Mars outpost** | unknown | Mars surface outpost with habitat modules, landing pad, rover and boulders under a dusty sky. |
| ![](docs/img/desert-oasis.png) **Desert oasis** | Qwen4-35B-A3B IQ2_XXS (local, llama.cpp, low thinking) | Desert oasis with an ancient sun temple at sunset. The raw output had broken ops; 20 were removed by hand (106 -> 86 ops) (listed in the scene's `meta.note`). |
| ![](docs/img/japanese-shrine.png) **Japanese mountain shrine** | Claude Sonnet 5 (medium effort) | Build a serene Japanese mountain shrine at dawn. Use style:japanese. A stepped hillside with a long stone staircase, red torii gates, a pagoda and shrine hall with glowing lanterns, cherry trees, a stream with a wooden bridge, mist in the valley. Under 120 ops. |
| ![](docs/img/tropical-lagoon.png) **Tropical island village** | Claude Sonnet 5 (medium effort) | Build a tropical island village at golden hour. Use style:tropical. A turquoise lagoon, white sand beach, palm trees, stilt huts on a pier with lit windows, sailboats, a lighthouse on a rock, a campfire. Under 120 ops. |
| ![](docs/img/volcano-island.png) **Volcano island** | Claude Sonnet 5.5 (medium effort) | Build an active volcano island at dusk. A tall volcano with a glowing crater and lava rivers into the sea, a village and harbor at the safe end, drifting ash and embers, dark water. Use the volcano generator and glow materials. Under 100 ops. (Murky: lava is hard to see.) |
| ![](docs/img/medieval-port.png) **Medieval port** | Claude (version not recorded) | prompt not recorded |
| ![](docs/img/forest.png) **Enchanted forest** | Claude Sonnet 5.5 (medium effort) | prompt not recorded |
| ![](docs/img/ice-castle.png) **Fairytale ice castle** | Claude Sonnet 5.5 (medium effort) | prompt not recorded |
| ![](docs/img/desert-canyon-sunset.png) **Desert canyon at sunset** | DeepSeek V4.1 Flash (max effort) | prompt not recorded |
| ![](docs/img/space-station.png) **Space station** | Claude Sonnet 5.5 (medium effort) | prompt not recorded |
| ![](docs/img/cyberpunk-city.png) **Cyberpunk city** | Claude Sonnet 5.5 (medium effort) | prompt not recorded |
| ![](docs/img/desert-canyon.png) **Desert canyon** | Claude Sonnet 5.5 (medium effort) | prompt not recorded |

To add your own: put the scene in `scenes/`, make a thumbnail, and add an entry:

```bash
python3 tools/shoot.py /tmp/t my_scene --views front --clean --jpeg --size 800x500
cp /tmp/t/my_scene_front.jpg gallery/thumbs/my-scene.jpg
```

```json
{"id":"my-scene","title":"My scene","file":"scenes/my_scene.json","thumb":"gallery/thumbs/my-scene.jpg","model":"Model name","provider":"where it ran","prompt":"the prompt"}
```

`scenes/experiments/` holds weaker agent outputs (a reef, a sky archipelago, an arctic station, an earlier vampire island). They are kept as a test corpus of what agents get wrong, not as showcases.

## Interface

![Gallery drawer](docs/img/ui-gallery.png)

Keyboard: `G` gallery, `S` spin, `P` screenshot, `C` critique, `?` help, `Esc` close. The layout also works on a phone:

<img src="docs/img/ui-mobile.png" width="240" alt="mobile layout">

## Honest limits

- The built-in `critique()` score is generous: it gave a near-black scene 100. Look at the picture.
- Free and small models still struggle with scale (gen `size` is a multiplier, not voxels), ground placement and finishing a coherent composition. Strong models with a render loop do much better. The `scenes/experiments/` folder shows the failure modes.
- Rendering is software-GL in `tools/shoot.py`; lighting may look slightly different on a real GPU.

## Files

| Path | What |
|---|---|
| `voxel-engine.html` | the whole engine and UI |
| `SKILL.md`, `scene.schema.json` | agent instructions and schema |
| `ROADMAP.md` | planned work |
| `scenes/`, `gallery/` | scene JSON, gallery index and thumbnails |
| `tools/shoot.py` | headless multi-angle renderer with warnings |

## License

MIT, see [LICENSE](LICENSE). Three.js is MIT-licensed and loaded from jsDelivr.
