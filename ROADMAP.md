# Voxelscript Roadmap

The engine is a renderer for scene JSON written by AI agents. Agents never read the engine; they read `SKILL.md`. So every feature must pass one test: **does it let a weak agent produce a better scene with less effort and fewer mistakes?**

## Where we are now

**Working (written; shaders compile and the JS smoke-tests clean with a stubbed Three.js; not yet verified visually in a real browser)**
- One HTML file with Three.js: baked ambient occlusion, soft shadows, ACES tone mapping, bloom, sky dome, time of day, 9 looks.
- Shapes: box, rbox, sphere, cyl, cone, pyramid, line, tube, torus, wedge. Free-angle rotation, mirror, hollow, noise.
- Structure: prefabs, repeat, scatter, group, terrain, water, sprite, layers, voxels, replace.
- Generators: tree, house, rock, cloud, lamp, tower, car, character, bush, flower, fence, bridge.
- Glow materials light their surroundings (voxel light propagation).
- Tolerant input: auto-growing grid, numeric and CSS-color materials, fuzzy material names, JSON repair.
- Phase 2 visuals (partial): look blending, per-look color grading, tilt-shift, moving clouds, moon phases, aurora, point lights for glow clusters, particles, wind sway, flicker, snow and moss weathering, day-night playback, `?t=` frozen time for deterministic shots.
- Lighting polish: adaptive bloom, soft moon/sun disc, stronger glow spill on dark surfaces, fill light, vignette and dither.
- Agent feedback: warnings panel, `HINT:` quality lints, `describe()` ASCII views, `shot.mjs` multi-angle screenshots.

**Known weaknesses**
- Nothing has been run end to end. First job is a test pass.
- The mesher emits one quad per visible face. Scenes above about 300k faces will be slow, and any change rebuilds everything.
- All lighting is baked once. There is no animation.
- No export, so scenes cannot leave the viewer.
- The engine has no tests, so a change can silently break old scenes.
- Weak agents still produce short, plain scenes. The hints help but cannot add content.

## Principles

1. **Forgive input, never crash.** Every bad value gets a sensible fallback plus a warning.
2. **Good by default.** An empty `look` and three ops should already look polished.
3. **Deterministic.** Same JSON, same pixels, on every machine.
4. **Small vocabulary, big reach.** Add a new op only when prefabs and existing ops cannot express it cleanly.
5. **Agents can see.** Every feature needs a way for an agent to check its own result without a human.

## Phase 0: Make it solid (do first)

| Item | Why |
|---|---|
| Run the full engine in Chromium and fix every runtime error | The code has never been executed |
| Golden test scenes (20+) covering every op, plus screenshot comparison | Stops regressions; doubles as examples |
| Fuzz test: random and malformed JSON must never throw or hang | Protects the "never crash" promise |
| Hard limits with warnings: max ops, max loop work per op, time budget | One bad op must not freeze the tab |
| Verify mirror, rotate and scale composition (mirror inside rotated scaled prefabs) | Most likely place for subtle bugs |
| Check light pass and AO on transparent and glow edges | Possible dark seams |
| Accessibility basics: keyboard camera, readable panel contrast | Usable by more people |

**Done when:** every golden scene renders with no warnings and the screenshot suite passes in CI.

## Phase 1: Performance and scale

| Item | Impact | Effort |
|---|---|---|
| Greedy meshing that respects per-vertex AO and light (merge only equal-lit quads) | Large | Medium |
| Chunked meshes (16x16x16) with dirty flags; rebuild only changed chunks | Large | Medium |
| Typed-array geometry buffers instead of JS arrays | Medium | Low |
| Move scene execution and meshing to a Web Worker | Large | Medium |
| Instanced rendering for scatter-heavy scenes (trees, grass) | Medium | Medium |
| Progressive load: show terrain first, then details, with a progress bar | Medium | Low |
| Frustum and distance culling for chunks; LOD for far chunks | Medium | Medium |
| Sparse storage (octree or chunk hash) so grids of 1024+ per axis are possible | Large | High |

**Targets:** 1M voxels in under 2 seconds on a mid laptop, 60 fps on 500k faces, grids up to 512 per axis.

## Phase 2: Visual quality (partly done)

Legend: [x] done, [~] partly done, [ ] not started. New scene options are listed in `SKILL-additions.md`.

**Lighting and atmosphere**
- [~] Real point lights for the brightest glow clusters (cap 8, flicker). Missing: shadows for the top 2.
- [ ] Screen-space ambient occlusion and soft contact shadows on top of baked AO.
- [ ] Height fog, god rays, light shafts through windows.
- [x] Color grading per look: contrast, saturation, tint, vignette, film grain (`light.*` overrides). Missing: lift.
- [x] Tilt-shift depth of field (`miniature` look, `light.tiltshift`).
- [~] Sky: moving clouds, moon phases and aurora done. Planets for `space` not done.
- [ ] Reflections: planar water, cubemap for glass and metal.
- [x] Look blending: `"look":["noon","neon"],"mix":0.4`.

**Materials**
- [ ] Per-material roughness, metalness, emissive strength, subsurface.
- [ ] Pattern materials: brick, checker, stripes, noise, gradients.
- [~] Micro detail: contrast curve and AO-driven shading. Missing: per-face bevel and edge highlight, crevice grime.
- [ ] Water: animated waves, foam, depth color, caustics.
- [~] Weathering (`weather`): snow on top faces and moss on stone, brick and wood. Missing: rust, wetness near water.

**Animation (all deterministic, driven by `time`)**
- [x] Wind sway for leaves, pine, cherry, moss. Missing: grass, flags, cloth. Shadows do not sway.
- [x] Flicker for glow materials and point lights.
- [ ] `animate` on a prefab: spin, bob, orbit, path.
- [~] Particles: snow, rain, fireflies, embers, dust, bubbles, chosen per look or `light.particles`. Missing: smoke from chimneys and per-material emitters.
- [x] Day-night playback button.

**Known risks to check first:** point-light intensity (may read too strong or weak), wind on thin leaf shells, bloom threshold on very bright noon scenes, particle size at long camera distances.

**Done when:** every item above is checked or deliberately dropped, and golden scenes for each look pass the screenshot suite with `?t=` frozen.

## Phase 3: Richer modeling vocabulary (mostly done)

Legend: [x] done, [ ] not started. Usage is in `SKILL-additions.md`.

**Built (all expand to existing primitives, so they work with `at`, `rot`, `scale`, `rotate` and `mirror`)**
- [x] `stairs`, `spiral`, `arch`, `dome`, `column`, `roof` (gable, hip, flat, mansard)
- [x] `lathe`: revolve a `[radius,y]` profile, with optional `wall` for hollow vessels
- [x] `extrude` and `polygon`: sprite rows or a polygon outline pushed along an axis, with `shell` for outlines only
- [x] `radial`: N-fold symmetry around any axis
- [x] `text`: built-in 3x5 pixel font (A-Z, 0-9, `-`, `!`, `.`)
- [x] `boolean`: union, subtract, intersect of two op groups
- [x] `outline`: colored shell around any group
- [x] Variables and expressions (`"var"`, `"$w+2"`), plus `$i $j $k $n` inside `repeat`
- [x] `clipY` option on shapes (used by `dome` so it can sit on terrain)

**Built in the second pass**
- [x] `loft` (between two outlines), `vault`, `building` (floor plan to walls, floors, windows, door, roof), `fractal` (tree, coral, lightning), `noise3d` (blob, asteroid, floating island, cloud, cave carving)
- [x] Terrain-aware ops: `path`/`road` (flattens terrain, edges, center marks), `river` (carves channel, fills water, sand banks), `smooth` (erode/dilate), flood `fill` (skips with a warning if the region leaks)
- [x] 8 style packs: `lowpoly medieval scifi cyberpunk japanese desert arctic tropical`

**Still to do**
- [ ] Generators not yet written: cathedral, pagoda variants, plane, helicopter, train, tank, bike, tractor, spaceship, knight, wizard, dog, cat, bird, fish, dragon, dinosaur, waterfall, cave, cliff, willow, sunflower field, room/interior sets, potion, key, crown, flag
- [ ] Style packs only change palette aliases, look and light; most older generators (`house`, `tree`, ...) do not read them yet
- [ ] Known limits: `radial` at non-90 degree angles can leave gaps; `roof` does not fill gable end walls; `text` faces +z only; `path`, `river`, `fill`, `smooth` use scene coordinates, so use them at the top level, not inside rotated or scaled groups

**More generators (each is a reusable prefab)**
- Nature: mountain, volcano, waterfall, cave, cliff, coral, mushroom, cactus, bamboo, willow, sunflower field.
- Buildings: castle, cathedral, pagoda, skyscraper, lighthouse, windmill, barn, igloo, greenhouse, ruins.
- Vehicles: ship, sailboat, plane, helicopter, train, rocket, tank, bike, tractor, spaceship.
- Characters and creatures: humanoid with poses, knight, wizard, robot, dog, cat, bird, fish, dragon, dinosaur, snowman.
- Props: tables, chairs, beds, bookshelves, lamps, crates, barrels, signs, tents, campfires, tombstones.
- Interiors: room generator with furniture sets (kitchen, bedroom, library, throne room).
- Items: sword, shield, potion, chest, key, crown, planet, flag.
- Each generator takes `style`, `size`, `seed`, and color options, and varies by seed.

**Style packs:** `lowpoly`, `medieval`, `scifi`, `cyberpunk`, `japanese`, `desert`, `arctic`, `tropical`. One field switches palette, generator variants, look and props together.

## Phase 4: Agent experience (highest leverage)

| Item | Why |
|---|---|
| **Structured error codes**: DONE. `window.voxelIssues` gives `{code,op,msg,fix}` per issue; `op` is the op path like `3>1:box` | Agents can fix issues automatically |
| **Schema file** (`scene.schema.json`): DONE for top-level, camera, light, weather and common op fields | Catches mistakes before rendering |
| **`validate.mjs`** CLI: schema check, dry-run, warnings, hints, voxel stats, no browser needed | Fast loop for any agent with a shell |
| **Critique mode**: PARTLY DONE. `critique()` and the Critique button report score, floating parts, low variety, dominant material, low contrast, sparse footprint, flat scene. Missing: `shot.mjs --critique` wiring and pixel-based checks | Agents currently cannot see their output |
| **Auto-fix pass** (`"autofix":true`): PARTLY DONE (floating parts drop down until they rest). Missing: connect nearly touching parts, fill thin gaps | Cleans common mistakes |
| **`"polish"` option**: automatic finishing: edge noise, material variation, trim lines on big surfaces, contact shadows, ground scatter | Raises the floor for lazy output |
| **`"fit"` option**: scale and center the scene to the grid automatically | Removes size guessing |
| **Scene templates**: `{"template":"village"}` with slots the agent fills | Fastest route to a good result |
| **Example gallery** of 30+ scenes, each with prompt, JSON and screenshot, linked from `SKILL.md` | Models imitate good examples best |
| **Skill variants**: a short `SKILL-lite.md` (under 2k tokens) for small models, and a full reference for large ones | Match document size to the model |
| **Prompt recipes** in `SKILL.md`: "when asked for X, do Y", for the 20 most common requests | Reduces blank-page failure |
| **Self-review checklist emitted by the engine** after each render, specific to the scene | Turns hints into targeted tasks |
| **Diff mode**: render two versions side by side so agents can see what an edit changed | Safer iterative editing |
| **Scene versioning**: `"version":2` plus automatic migration of older scenes | Old scenes keep working as ops change |

## Phase 5: Output and sharing

- **Export:** PNG at any resolution, transparent background, turntable GIF or MP4, `.vox` (MagicaVoxel), GLB/glTF, OBJ, and a stats JSON.
- **Standalone bundle:** one HTML file with the scene baked in and no network needed, for sharing.
- **Embeddable viewer:** a small `<voxel-scene src="...">` web component with orbit controls and autoplay.
- **Camera tools:** saved camera bookmarks, cinematic flythrough from waypoints, orthographic and isometric modes, photo mode with exposure and filters.
- **Presentation mode:** hide UI, slow auto-rotate, title card.
- **Import:** read `.vox` files and convert images to relief or sprites, so agents can build on existing assets.
- **Share link:** scene encoded in the URL hash (compressed) for small scenes.

## Phase 6: Interactivity and live editing

- Click a voxel to see its material and the op that created it (op provenance), which makes debugging easy.
- Hover tooltips with coordinates; measuring tool; grid and axis overlay toggle.
- Live JSON editor panel with error markers and instant re-render.
- Layer visibility: hide ops, prefabs, or materials to inspect hidden structure.
- Section tool: cut plane along x, y or z to inspect interiors.
- Simple hand editing: paint, erase, and fill with undo, saved back into JSON as an added `voxels` op.
- Play mode: walk around inside the scene in first person, with basic collision.
- Light interaction: moveable sun, toggleable lamps.
- Scene scripting hooks (opt-in, sandboxed): simple triggers such as "door opens on click".

## Phase 7: Ecosystem

- Package the engine as an npm module and a CDN script, in addition to the single HTML file.
- A plugin interface for custom ops, materials and looks, registered by name.
- Community prefab library with search and previews.
- Benchmark suite that scores agents: a fixed list of prompts, automatic critique metrics, and a leaderboard. This measures whether `SKILL.md` changes actually help.
- Docs site with live editable examples.

## Suggested order

| Order | Work | Reason |
|---|---|---|
| 1 | Phase 0 in full | Nothing else is trustworthy until the engine is verified |
| 2 | Structured errors, schema, `validate.mjs`, critique mode, example gallery | Biggest quality gain per effort for agents |
| 3 | Greedy meshing, chunking, typed arrays, worker | Unlocks big scenes, which the Minimum Bar asks for |
| 4 | `polish`, `fit`, pattern materials, weathering, wind and flicker | Makes lazy output look good |
| 5 | Phase 3 modeling vocabulary: shipped. Remaining: more generators | Largest modeling gaps |
| 6 | Generator library expansion and style packs | Fast, reliable results for common requests |
| 7 | Finish Phase 2: SSAO, height fog, reflections, water, pattern materials, `animate` | Visual wow factor; first pass already shipped |
| 8 | Export (PNG, GIF, GLB, `.vox`) and standalone bundle | Makes results usable outside the viewer |
| 9 | Interactivity, editor panel, inspection tools | Better for humans in the loop |
| 10 | Plugins, library, benchmark | Long-term ecosystem |

## How we will know it is better

- **Reliability:** over 99% of agent-written scenes render with zero errors after at most 2 fix rounds.
- **Richness:** median scene has 20,000+ voxels and 80+ ops without the user asking for more.
- **Quality:** blind side-by-side preference tests against the previous version, plus automatic critique scores (contrast, material variety, coverage, symmetry where expected).
- **Speed:** 1M voxels in under 2 seconds; screenshot loop in under 10 seconds.
- **Token cost:** `SKILL.md` stays under 6k tokens for the full version and 2k for lite, while example scenes get better.
- **Coverage:** the benchmark prompt list (cars, castles, dragons, cities, interiors, landscapes, characters, spaceships) all pass.

## Open questions

- Should `polish` be on by default, or would it surprise agents that want exact control?
- How far should generators go before they replace the agent's creativity? Keep them as starting points that agents extend.
- Is a worker-based pipeline worth the complexity if most scenes stay under 200k voxels?
- Which export formats matter most to users: video, GLB, or `.vox`?
