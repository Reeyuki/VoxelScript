---
name: voxel-scenes
description: Create voxel scenes, models, vehicles, characters, buildings and environments as a single JSON file that voxel-engine.html renders with lighting, shadows, ambient occlusion and bloom. Use for any request to build or design something out of voxels.
---

# Voxel Scenes

You output ONE JSON object. Nothing else: no prose, no comments, no trailing commas. Save it as `scene.json`. The user opens it in `voxel-engine.html` (Paste JSON, Open file, drag and drop, or `?scene=scene.json`). Never write engine code.

**Output compressed JSON:** write it minified on a single line (`{"size":[96,64,96],"ops":[{"op":"box",...}]}`): no indentation, no newlines, no spaces after `:` or `,`. Whitespace wastes tokens and file size and the engine ignores it. Keep property names and values exactly as documented. (The examples below are shown formatted for reading only.)

## Minimum bar (read first, this is where weak outputs fail)
- WRITE LONG. A good scene is 80-300 ops (compressed JSON, so judge length in ops, not lines). Never abbreviate, never write "...", never leave TODOs. A short answer is a failed answer.
- Build BIG. Use `size` `[96,64,96]` or larger. The subject fills over half the grid. A hero object is 40+ voxels long. Under 5000 voxels looks like a toy; aim for 20000-150000.
- Work in 4 passes and do not stop after the first:
  1. Blockout: terrain or floor, plus the big shapes.
  2. Structure: a prefab for every repeated part, then assemble and place them.
  3. Detail (at least 30 small ops): windows with `repeat` grids, doors, steps, trims in contrasting colors, roof overhangs, chimneys, lamps, signs, pipes, plants, props.
  4. Polish: material arrays on every big surface, `noise` 0.05-0.15 on organic shapes, accent colors, `scatter` of flowers, rocks, bushes, glow materials, `time`, `light`, clouds, ground variety (paths, sand edges, dirt patches, water).
- Before you finish, reread your JSON and add 20 or more ops. Ask: what is flat, plain, empty, missing at the back, top or edges?
- Every object uses 3 or more materials. No single-material surface bigger than 6x6.
- Save effort: use `gen` types (car, character, house, tree...) and prefabs, then add your own details around them.
- Every scene tells a story: ground, subject, surroundings, sky and light.

## Use generators first, then model hero props
Generators are for **background and filler** (trees, rocks, fences, generic houses, barrels). The pieces that make a scene specific to its prompt are **hero props**: model them yourself (see "Hero props" below). A scene made only of generators looks like every other scene.
- Prefer `gen` types and templates over hand-built box ops for filler: castle, graveyard, crypt, harbor, bridge, along (lanterns/fences), hill (cliffs), deadtree. Snap placement to the ground with `"at":[x,z]` (two numbers), or `"y":"ground"` / `snap:true`.
- For a gothic night scene start from `"style":"gothic"` and `"template":"island_castle"`, then add your own ops. Templates run first; your ops are appended after.

## Coordinates
- x = right, y = UP, z = toward the viewer. Integers. The grid starts at `[0,0,0]`.
- `size` is `[X,Y,Z]` (default `[64,48,64]`, up to 256 each). The engine enlarges the grid and shifts negative coordinates automatically, so nothing is lost, but keep coordinates positive and compact. Put the ground at y=0 and build upward.

## Scene
```
{"size":[64,48,64],"look":"sunset","camera":{"mode":"turntable"},"palette":{"paint":"#d12f2f"},"prefabs":{"name":[ops]},"ops":[ops]}
```
Ops run in order. Later ops overwrite earlier ones. `"mat":"air"` erases (carving).
`cutscene` is optional: `{duration, shots:[{azimuth,elevation,distance,target,fov,t}]}` scripts the cinematic camera tour (at least 2 shots, `t` 0..1 optional). Omit it and the engine generates a tour automatically.

`camera` is optional: `mode` (`orbit` or `turntable`), `azimuth`, `elevation` (degrees), `distance`, `target [x,y,z]`, `fov`. The camera auto-frames by default: it frames the dense content (2nd to 98th percentile per axis of solid voxels), so stray far-off parts do not push it out. Override with `camera:{distance,azimuth,elevation,target}` (or `position [x,y,z]`); explicit values always win. Underwater look (or `camera.inside:true`) defaults to elevation 15 and distance 1.0 x radius.

## Materials (`mat`)
A name, any CSS color name (`teal`, `crimson`, `brown`, `silver`, `light_blue`), a hex like `"#ff8800"`, a palette name, a number (index into a `palette` array, 1-based; with no palette numbers use a default color table, 0 = air), or an ARRAY for a random mix: `["stone","stone","moss"]`.
- Nature: grass dirt stone sand snow moss water ice cloud leaves pine cherry wood bark plank
- Building: brick tile roof marble glass metal iron copper gold coal rubber fabric skin
- Colors: white black gray red orange yellow green blue purple pink cyan
- Glowing (bloom): glow fire lava neon_pink neon_blue neon_green neon_red neon_purple
- `air` erases. Custom glow: `"#ff00ff|g"`. Custom transparent: `"#88ccff|t.5"`.

## Looks (`look`)
noon, sunset, dawn, night, neon, snow, space, desert, underwater. Use glowing materials in night, neon and space scenes.
- Blend two looks: `"look":["noon","neon"],"mix":0.4` (mix 0..1, default 0.5).
- `look:"miniature"`: toy-like tilt-shift diorama look.

## Shape ops
All shapes accept: `mat`, `hollow` (true = shell), `noise` (0-0.4 randomly removes voxels for rough edges), `seed`, `mirror`, `mirrorAt`.

| op | fields |
|---|---|
| `box` | `from [x,y,z]`, `to [x,y,z]` (corners, any order) or `at` + `size` |
| `sphere` | `at` center, `r` number or `[rx,ry,rz]` for an ellipsoid |
| `cyl` | `at` base center, `r` number or `[rStart,rEnd]` (tapered), `h` length, `axis` x/y/z (default y) |
| `cone` | `at`, `r`, `h`, `axis` |
| `pyramid` | `at`, `r` (half width), `h` |
| `line` | `from`, `to`, `r` number or `[r1,r2]` (default 0.5 = thin) |
| `torus` | `at`, `R` ring radius, `r` tube radius, `axis` |
| `wedge` | `from`, `to` (box), `dir` `"+x"` `"-x"` `"+z"` `"-z"` = the direction the slope rises |
| `rbox` | like `box` plus `radius` (default 1): rounded corners. For car bodies, torsos, furniture, cartoon buildings |
| `tube` | `points [[x,y,z],...]` (2 or more, a smooth curve passes through them), `r` number or `[start,end]` taper. For tails, necks, vines, roads, tentacles, dragons, pipes |

Any radius can be 0 (one voxel line or a point).

## Free rotation
Add `"rotate":[rx,ry,rz]` (degrees, x then y then z) to ANY shape, `use`, `group` or `gen`. Shapes turn around `at` (sphere center, cyl/cone/torus base) or their box center; `pivot [x,y,z]` picks another point. For `use`/`group` the pivot is the prefab origin. Examples: tilted wing `{"op":"rbox","from":[0,0,0],"to":[10,1,4],"rotate":[0,0,-25],"pivot":[0,0,0],"mat":"white"}`; leaning tower `{"op":"gen","type":"tower","at":[20,1,20],"rotate":[0,0,8]}`; angled leg `{"op":"use","name":"leg","at":[5,6,0],"rotate":[30,0,0]}`.

## Time of day and light
- `"time":18` (0-24): 6 sunrise, 12 noon, 18 sunset, 0 midnight. Moves the sun, sky, stars and shadows; the `look` is used as the daytime palette. The viewer also has a time slider. Pass `?t=3.5` in the viewer URL to freeze animation time for reproducible screenshots.
- Glowing materials really light their surroundings (up to 14 voxels): lamps, lava, neon signs, fire. Night scenes become beautiful when you put `glow` voxels beside walls, streets and windows.
- `"weather"`: `{"snow":0..1,"moss":0..1}`. Snow covers exposed top faces. Moss grows on stone, brick, wood and bark.
- `"light"` overrides, all optional. Bad values fall back to defaults.

| Field | Range | Effect |
|---|---|---|
| `top` `horizon` `sun` | colors | Sky/sun colors |
| `sunIntensity` `ambient` `fog` `exposure` `bloom` | numbers | Core lighting (typical fog 0-0.02, bloom 0.6-1.4) |
| `stars` | 0 or 1 | Star field |
| `glow` | 0+ | Strength of light spilling from glow materials (default 1) |
| `clouds` | 0..1 | Sky cloud cover (default 0.3, 0 in space/underwater) |
| `aurora` | 0..1 | Aurora in night skies (default 0.5 for `neon` only) |
| `moonPhase` | 0..1 | 1 full moon, lower values give a crescent (night skies only) |
| `particles` | `snow` `rain` `fireflies` `embers` `dust` `bubbles` `none` | Looks have defaults: snow, night, neon, underwater, desert, sunset, dawn |
| `tiltshift` | 0..1 | Blur at top and bottom of the frame |
| `contrast` `saturation` | numbers | Grading overrides (typical 0.1-0.3 and 0.9-1.3) |
| `tint` | `[r,g,b]` | Multiplies final color, around 1.0 |
| `vignette` `grain` | 0..1 | Edge darkening (default 0.32) and film grain (default 0) |
| `wind` `flicker` | 0+ | Scale sway and glow flicker (default 1, 0 turns off) |

Example: `"light":{"fog":0.02,"bloom":1,"glow":1.6,"particles":"fireflies"}`.

## Structure ops
- `terrain`: `style` hills, island, mountains, dunes, canyon, flat; `seed`, `base` (ground height), `height` (variation), `water` (water level), `top`, `mid`, `base` materials. Place it FIRST. Islands get water and beaches automatically.
- `water`: `level`, fills empty cells up to that height.
- `gen`: ready-made objects with `type`, `at`, `rot`, `size`, `seed`: tree (`style` oak pine palm cherry dead), house (`w d h wall roof`), rock, cloud, lamp, tower (`r h`), car (`color`), character (`skin shirt pants hair`), bush, flower, fence (`len`), bridge (`len w`).
- `scatter`: `item` (any op) or `items` (list, random pick; a string means a prefab name), `count`, `area [x0,z0,x1,z1]`, `seed`, `on` (only on this ground material), `scale`. The item origin is placed ON the ground (lowest point at the origin). Items rotate randomly. Run it after terrain.
- `repeat`: `item` (any op), `count` (number, or `[nx,ny,nz]` for a grid), `step [dx,dy,dz]`. Item coordinates are shifted by the step.
- `define`: `{"op":"define","name":"wheel","ops":[...]}` or use the top-level `prefabs`.
- `use`: `name`, `at`, `rot` (0-3, quarter turns around y), `scale` (integer 1-8, makes every voxel an NxNxN block). Prefab coordinates are local; build prefabs around `[0,0,0]`.
- `group`: `ops`, `at`, `rot`, `scale`.
- `replace`: `from`, `to` materials, over the whole grid.
- `voxels`: `at`, `data [[x,y,z,"mat"],...]`.
- `sprite`: pixel art as an upright picture. `at`, `rows` (top row first, char = x), `legend {"R":"red",".":"air"}`, `depth` (thickness along z). `plane:"zy"` makes it face sideways.
- `layers`: `at`, `legend`, `layers` = list of horizontal slices from y=0 up; each slice is a list of strings (row index = z, char index = x). Space or `.` = empty.

## Symmetry (key for cars, characters, animals, ships)
Model ONE HALF and add `"mirror":"z","mirrorAt":C`. Voxel z becomes `2*C - z`. Example: body spans z 0..4, `mirrorAt` 4, so the full width is z 0..8. `mirror` can be `"x"`, `"y"`, `"z"` or `"xz"`. Without `mirrorAt` it mirrors around the grid center.

## How to build ANYTHING (think in parts)
1. Decide the real-world size in voxels (car ~16x9x6, person ~12 tall, house ~10 wide, tree ~10 tall).
2. Break the object into parts: body, cabin, wheels, head, limbs, details, lights.
3. Build each part from the simplest shape: boxes for bodies, spheres for heads and bellies, `cyl` for wheels, columns and limbs, `line` for legs, wings and branches, `wedge` for slopes and roofs, `cone` for horns and spikes.
4. Add small details last: eyes (single voxels), lights (glowing materials), windows (`glass`), trims in a contrasting color.
5. Put the finished object in a `prefab`, then `use` it as many times as needed. Use `mirror` for symmetry and `repeat` for rows of things.
6. Use 2-3 materials per object plus one accent color. Use material arrays for natural variation.

## Scene recipe
1. `terrain` (or a floor box). 2. Large structures. 3. Detail parts. 4. `scatter` trees, rocks, flowers (a prefab with a `glow` voxel works well). 5. Clouds or lights. 6. Pick a `look` that matches the mood.

## Example: car
```json
{"size":[48,24,48],"look":"sunset","camera":{"mode":"turntable"},
"prefabs":{"car":[
{"op":"box","from":[0,3,0],"to":[15,5,4],"mat":"red","mirror":"z","mirrorAt":4},
{"op":"box","from":[4,6,0],"to":[10,8,4],"mat":"glass","mirror":"z","mirrorAt":4},
{"op":"box","from":[4,9,0],"to":[10,9,4],"mat":"red","mirror":"z","mirrorAt":4},
{"op":"wedge","from":[10,6,0],"to":[13,6,4],"dir":"-x","mat":"red","mirror":"z","mirrorAt":4},
{"op":"cyl","at":[3,2,0],"axis":"z","r":2,"h":2,"mat":"rubber","mirror":"z","mirrorAt":4},
{"op":"cyl","at":[12,2,0],"axis":"z","r":2,"h":2,"mat":"rubber","mirror":"z","mirrorAt":4},
{"op":"cyl","at":[3,2,0],"axis":"z","r":0,"h":1,"mat":"metal","mirror":"z","mirrorAt":4},
{"op":"cyl","at":[12,2,0],"axis":"z","r":0,"h":1,"mat":"metal","mirror":"z","mirrorAt":4},
{"op":"box","from":[15,4,0],"to":[15,4,1],"mat":"glow","mirror":"z","mirrorAt":4},
{"op":"box","from":[0,4,0],"to":[0,4,1],"mat":"neon_red","mirror":"z","mirrorAt":4}]},
"ops":[
{"op":"box","from":[0,0,0],"to":[47,0,47],"mat":["stone","stone","gray"]},
{"op":"use","name":"car","at":[16,1,20]}]}
```

## Example: island village
```json
{"size":[64,40,64],"look":"noon","ops":[
{"op":"terrain","style":"island","seed":3},
{"op":"scatter","count":4,"area":[18,18,46,46],"item":{"op":"gen","type":"house","wall":"plank"},"seed":1,"on":"grass"},
{"op":"scatter","count":40,"area":[8,8,56,56],"items":[{"op":"gen","type":"tree","style":"oak"},{"op":"gen","type":"tree","style":"pine"}],"seed":4},
{"op":"gen","type":"tree","style":"palm","at":[10,7,32]},
{"op":"gen","type":"cloud","at":[20,34,20]}]}
```

## Example: pixel character
```json
{"size":[16,16,16],"look":"neon","ops":[
{"op":"sprite","at":[2,2,6],"depth":3,"legend":{"R":"red","Y":"yellow","B":"blue","K":"black"},"rows":[
"..RRRR..",".RRRRRR.",".YYYYYY.",".YKYYKY.",".YYYYYY.","..BBBB..",".BBBBBB.",".BB..BB.","KK....KK"]}]}
```

## Quality checklist (check before answering)
- Valid JSON only. All coordinates `[x,y,z]` with 3 numbers, inside `size`.
- Ground exists and objects touch it (lowest voxel at y=0 or on the terrain).
- Terrain first; `scatter` after terrain; prefabs defined before they are used.
- Details present: windows, lights, trims. No big single-color slabs: use material arrays and `noise`.
- Night, neon and space looks include glow materials.
- Dimensions are plausible (wheels small relative to the car, doors about 2 voxels wide, 3 tall).
- Shapes overlap slightly so parts connect (no floating gaps).

## Tips for new visual options
- Night scenes: use `look:"night"`, add lamps, windows or lava so glow materials light the surroundings. Fireflies appear automatically.
- Winter scenes: `look:"snow"` plus `weather:{snow:0.8}`.
- Wind only moves `leaves`, `pine`, `cherry` and `moss`; use them for foliage.
- Frozen shot: pass `?t=3.5` in the viewer URL for reproducible screenshots.

## Common mistakes
- Using y as depth. y is UP.
- Forgetting `mirrorAt`; the copy lands in the wrong place.
- Using `rot` on a shape op. `rot` (quarter turns) works only on `use`, `group`, `gen`. Use `rotate` (degrees) for shapes.
- Building giant solid objects with `hollow` missing. Use `hollow:true` for buildings so they can have interiors.
- `scatter` before `terrain`: nothing to stand on.
- Writing comments or markdown fences inside the JSON.

## Creatures (animated animals)
`{"op":"creature","type":"deer","at":[x,z],...}` adds a modeled, animated voxel animal. It is NOT written into the voxel grid (no `mat`, no autofix, no `scatter`/`use` offset): each part is its own mesh posed every frame, so it moves, walks and flaps for free. Place it after `terrain`.
- Species: `deer horse cow sheep pig wolf fox dog cat` (land), `bird` (also `hawk duck seagull`), `bat`, `butterfly` (air), `fish` (water). Typical size at `size:1`: deer 5 tall, horse 7, cow 4, sheep 3, wolf 3, cat 2, bird 3 wide, fish 3 long.
- Fields: `type`, `at:[x,z]` (feet snap to the ground, like other ops; `[x,y,z]` is exact), `anim`, `rot` (degrees, start heading; animals that move turn along their path), `size` (multiplier 0.25-12, default 1), `seed`, `range` (radius in voxels of the loop they walk, fly or swim around `at`), `speed` (multiplier), `alt` (flight height above ground, or swim height above the seabed), `color` (body colour: hex or material name), `colors` (`{"b":body,"l":belly,"d":dark,"a":accent,"e":eye,"h":horn,"t":tail}`).
- Herds: `count` (max 60) with `area:[x0,z0,x1,z1]` scatters them on land (fish: only in water, birds/bats/butterflies anywhere) with per-animal phase; `seed` changes the spread. At most 200 creatures per scene.
- `anim`: `idle` (breathe, tail and head sway), `graze` (head dips; best for deer/cow/sheep), `walk` (wander in a loop of `range` voxels, follows the terrain height), `run`, `fly` (circle at `alt`), `glide`, `hover` (butterflies wander), `swim` (fish), `sway`. Defaults: deer/horse/wolf/fox/dog/pig `walk`, cow/sheep/cat `idle`, bird/bat `fly`, butterfly `hover`, fish `swim`. Walkers do not avoid water: give them dry land (`CREATURE_WANDER` warns). Fish need water (`CREATURE_NO_WATER`).
- Custom animal: add `parts` (and a `name`; add `at` to also place one, or omit `at` to only define it, then reuse with `"type":"<name>"`). Model space: 1 unit = 1 voxel, feet at y=0, forward = +z, x = sideways, centred on x=0,z=0. Each part: `name`, `boxes:[[x0,y0,z0,x1,y1,z1,"colour or key"],...]`, `pivot:[x,y,z]` (rotation point, in model space), `parent` (name of another part, so a head follows the neck; do not give parents a base rotation), `mirror:true` (also adds the x-flipped copy, rotations flip too: wings, ears, side fins), `base:[rx,ry,rz]` degrees, `anim`: one `{"clock":..,"rx":deg,"ry":deg,"rz":deg,"phase":rad,"frequency":mult,"rest":[rx,ry,rz]}` or a list. Clocks: `gait` (legs), `flap` (wings), `swish` (fish body), `idle` (slow sway), `graze` (head down pulses). A clock only runs while the creature anim uses it (`walk`/`run` run gait, `fly`/`hover` flap, `swim` swish, everything runs idle); `rest` is the pose when the clock is off (folded wings). Leg pairs: give the diagonal legs `phase` 0 and 3.14. Optional top-level: `colors`, `gaitHz`, `flapHz`, `swishHz`, `walkSpeed`, `bob:[walkBounce,flapLift]`, `anim` (default), `alt`.
- Example: `{"op":"creature","type":"deer","at":[22,22],"anim":"walk","range":6}`, `{"op":"creature","type":"sheep","count":5,"area":[56,14,84,34],"anim":"graze","seed":3}`, `{"op":"creature","type":"fish","count":5,"area":[38,34,50,46]}`, `{"op":"creature","type":"bird","count":4,"area":[20,20,70,70],"size":1}`.
- Custom example: `{"op":"creature","name":"slug","at":[48,30],"anim":"walk","range":2,"colors":{"b":"#7ad25a","d":"#2a5a20"},"parts":[{"name":"body","boxes":[[-0.8,0,-1.5,0.8,1,1.5,"b"]],"pivot":[0,0.5,0],"anim":{"clock":"gait","ry":8}},{"name":"head","parent":"body","boxes":[[-0.6,0.2,1.5,0.6,1.1,2.2,"b"]],"pivot":[0,0.6,1.5],"anim":{"clock":"idle","rx":10}}]}`
- Tips: put walkers on grass away from the shore, a few species together (herd of sheep + deer + birds + butterflies) make a scene feel alive, `window.voxelCreatures()` lists positions for debugging.

## Self-checking
- `"autofix":true` drops floating parts straight down until they rest on something. Clouds, water and `space` looks are ignored.
- `"float":true` or `"sky":true` on any op keeps it in the air (exempt from autofix/floater lowering); use for bats, clouds, lanterns. `gen` types `bat`, `bats`, `cloud` float by default.
- After each load, `window.voxelIssues` is an array of `{code,op,msg,fix}`. Fix by `code`; `op` is the path of the op that caused it, for example `3>1:box` is op 1 inside op 3. Codes: UNKNOWN_MATERIAL, UNKNOWN_LOOK, OP_ERROR, OPS_NOT_ARRAY, LEGEND_MISSING_CHAR, JSON_ERROR, BAD_SCENE, SIZE_REDUCED, CLIPPED, EMPTY_SCENE, LOW_VOXELS, LOW_OPS, ONE_MATERIAL, SMALL_FILL, DARK_NO_GLOW, FLOATING_PART, AUTOFIX_FLOAT.
- `window.critique()` returns `{score,issues,stats}` with issues such as LOW_VARIETY, DOMINANT_MATERIAL, LOW_CONTRAST, SPARSE_FOOTPRINT, FLAT_SCENE, FLOATING_PART. Aim for a score of 80 or more, fix the listed issues, then render again.
- `scene.schema.json` describes the scene format for validation and editor autocomplete.

## New modeling ops
All positions are local; use `at` to place and `rot` (0-3), `scale` or `rotate:[x,y,z]` to orient. All take `mat`.
| Op | Fields | Notes |
|---|---|---|
| `stairs` | `steps`, `w`, `run`, `dir` (`+x -x +z -z`), `solid` | Solid underneath by default; `solid:false` for floating steps |
| `spiral` | `h`, `r`, `turn` (degrees per step), `core` | Spiral staircase around a center post |
| `roof` | `from`, `to` (footprint corners; y is the eave height), `style` (`gable hip flat mansard`), `overhang`, `ridge` (`x` or `z`) | Gable ridge runs along the longer side |
| `arch` | `w`, `h`, `depth`, `thick` | Opening is `w` wide and `h` tall below the curve |
| `dome` | `r`, `thick`, `hollow` | Half sphere that does not cut the ground below it |
| `column` | `h`, `r`, `style` (`round` or `square`) | Base, shaft and capital |
| `lathe` | `profile:[[radius,y],...]`, `wall`, `floor` | Vases, bottles, goblets, chess pieces. `wall:1` hollows it |
| `extrude` / `polygon` | `rows`+`legend`, or `points:[[x,y],...]`; `depth`, `plane` (`xy xz zy`), `shell` | `plane:"xz"` lays a floor plan flat and `depth` becomes height |
| `radial` | `n`, `axis`, `item` or `ops` | Repeats the item `n` times around the axis: flowers, wheels, snowflakes |
| `text` | `text`, `depth` | 3x5 pixel letters, 4 voxels per character; use `scale` to enlarge |
| `boolean` | `mode` (`union subtract intersect`), `ops` (A), `with` (B), optional `mat` | Combines whole groups, not single voxels |
| `outline` | `ops`, `color` | Adds a one-voxel shell around the group |

## Variables
- `"var":{"w":12,"h":8}` at scene level, then any value can be `"$w"` or an expression such as `"$w+2"` or `"$h*2-1"`. Functions: sin, cos, abs, min, max, sqrt, floor, round, pow, PI.
- Inside `repeat`, `$i`, `$j`, `$k` are the loop indices and `$n` is the count, so you can build rings, spirals and staircases: `{"op":"repeat","count":12,"item":{"op":"box","from":["$i*2",0,0],"to":["$i*2","$i+1",0],"mat":"brick"}}`.
- A name that is not defined stays as plain text, so a typo shows up as an op error instead of silently becoming 0.

## Style packs
`"style":"medieval"` (also `lowpoly scifi cyberpunk japanese desert arctic tropical gothic`) sets a default look and light, and adds these material names: `wall roof trim floor accent glow ground window`. Use them instead of fixed materials and the whole scene changes with one field. `building`, `castle`, `pagoda` and `skyscraper` read the pack. Your own `palette` overrides it. `gothic` sets a night look, red roof (`#7e1524`), iron trim, coal floor, candle/ember glow, moss ground, embers particles, bloom and full moon lighting.

## Buildings, roads, rivers
| Op | Fields | Notes |
|---|---|---|
| `building` | `w`, `d`, `floors`, `fh` (floor height, min 4), `wall`, `trim`, `window`, `roof` (`gable hip flat mansard none`), `roofMat`, `door` (`+z -z +x -x`) | Walls, floor slabs, corner trim, windows, door, roof, chimney in one op |
| `path` / `road` | `points:[[x,z],...]`, `width`, `mat`, `edge`, `mark`, `flatten` | Follows the terrain, smooths bumps, levels the ground under it. Put it after the `terrain` op |
| `river` | `points`, `width`, `depth`, `edge`, `bed` | Carves a channel, fills it with water, sand on the banks. Put it after the `terrain` op |
| `fill` | `at`, `mat`, `limit`, `open` | Flood fills the enclosed air around `at`. If the region leaks it is skipped with a FILL_LEAK issue |
| `smooth` | `from`, `to`, `mode` (`erode dilate both`), `passes` | Softens blocky organic shapes. Default region is the whole scene |
| `noise3d` | `from`, `to`, `scale`, `threshold`, `seed`, `shape` (`blob asteroid island cloud`) | With `mat:"air"` it carves caves |
| `loft` | `bottom`, `top` (outlines `[[x,z],...]` with the same point count), `h`, `shell` | Smooth transition between two shapes: hulls, towers, wings |
| `vault` | `w`, `len`, `thick` | Barrel-vault tunnel |
| `fractal` | `style` (`tree coral lightning`), `depth`, `len`, `spread`, `shrink`, `branches`, `seed`, `leaf` | Branching structures. `coral` and `lightning` are also direct ops |

`path`, `river`, `fill` and `smooth` read the scene as it is at that point, in scene coordinates. Use them at the top level, after the ops they depend on.

## Terrain & placement ops (hill, flatten, along, bridge, lake, harbor, crenels)
| op | fields | notes |
|---|---|---|
| `hill` | `at [x,z]`, `r`, `h` (height above ground) or `to` (absolute top y), `flat`, `topMat`, `mat`, `noise`, `seed` | Round mound; needs `h` or `to`. `topMat` paints the top layer. |
| `flatten` | `at [x,z]`, `r`, `blend`, `topMat`, `mat` (default dirt), `y` | Levels a circular area to ground height; `y` forces an explicit level. |
| `along` | `points [[x,z],...]`, `item`/`items`, `every` (default 4), `face` | Repeats an item along points at spacing `every`; a string item is a prefab name. |
| `bridge` | `from`, `to` ([x,y,z] or [x,z]), `width`, `rails`, `supports`, `arch`, `railMat`, `supportMat`, `mat` | Plank deck with rails and stone supports between two ends; `arch` adds sag. |
| `lake` | `at [x,z]`, `r`/`rx`/`rz`, `shape` (circle or rect), `w`/`d`, `depth`, `level`, `edge`, `bed`, `mat` | Carves water at `level` (auto from ground), sand edge and bed. |
| `harbor` | `at [x,z]`, `w`, `d`, `boats`, `depth`, `dock` | Rect lake plus dock and `boats` sailboats. |
| `crenels` | box field `crenels:{h,step,w}` or `crenels: mat` | Battlements on the top edges of a `box`. `h`=2, `step`=3, `w`=2 defaults. |

## More generators
All take `at`, `rot`, `scale`, `seed` and mostly `mat`.
- Nature: `mountain`, `volcano`, `cactus`, `mushroom`, `bamboo`, `coral`, `ruins`
- Buildings: `castle`, `pagoda`, `lighthouse`, `windmill`, `igloo`, `barn`, `greenhouse`, `skyscraper`
- Vehicles: `ship`, `sailboat`, `rocket`
- Characters: `snowman`, `robot`
- Props: `table`, `chair`, `bed`, `barrel`, `crate`, `campfire`, `tent`, `tombstone`, `chest`, `sword`
- Spooky: `deadtree`, `crypt`, `graveyard` (tombstones + deadtrees + crypts + fence). Also `bat`/`bats`, `brazier`, `flag`, `gargoyle`, `fencepost`, `lantern`, `statue`.

## Templates
`"template":"island_castle"` (top-level field) loads a ready-made scene: island terrain, a castle, a bridge, plus optional harbor and graveyard. It reads `seed`, `style` (default `gothic`), `harbor` and `graveyard` flags (set `false` to skip). Your `ops` run after the template's ops. Example:
`{"size":[96,96,96],"template":"island_castle","style":"gothic","seed":7,"ops":[{"op":"box","from":[0,0,0],"to":[5,1,5],"mat":"glow"}]}`

## Seeing your result (do this when you have a shell)
`node shot.mjs scene.json out` renders 4 angles to `out-1.png` to `out-4.png` and prints warnings plus ASCII top, front and side views (letters = materials, `.` = empty). Setup once: `npm i playwright && npx playwright install chromium`. Keep `shot.mjs` next to `voxel-engine.html`. Look at the images, read the ASCII for floating or missing parts, fix the JSON, repeat 1-3 times. Without a shell, ask the user to open the engine and call `describe()` in the console.

The engine also prints `HINT:` lines in its warnings panel (and in `shot.mjs` output) when a scene looks too small, too plain, too empty or too dark. Treat every HINT as a task: fix it, then render again.

## Placement and common traps (read before writing a scene)
- Terrain height varies. Never hard-code the y of a building on terrain: use `"at":[x,z]` (two numbers) so it snaps to the ground, or add `"y":"ground"`. If the engine says OP_HIDDEN with a ground height, your op is buried: raise it or snap it. A terrain op adds a `TERRAIN_INFO` line with the surface y range. `scatter` `"on"` takes a material name, an array, or `"any"`, and is matched against each column's top solid voxel (water/glass above it is skipped); SCATTER_SHORT lists the surface materials that actually exist.
- Use `baseHeight` for the terrain height and `mats:{top,mid,bottom}` for materials. A duplicate `base` key silently drops one value.
- Dead trees: `{"op":"gen","type":"deadtree"}`, or a fractal tree with `"leaf":false`. A fractal tree without `leaf:false` gets green leaves and the scene turns into a forest.
- Do not build a voxel moon: the night look already draws one (`light.moon:{azimuth,elevation}`, `moonSize`).
- Material lists go in `mat`; `edge`, `bed` take one material (arrays use the first).

## Generator anchors and sizes (facts from the engine, not guesses)
`at:[x,z]` (two numbers) snaps the generator to the ground and puts its local y=0 on the voxel above the highest solid at that x,z (transparent materials such as water and glass, and leaves/cloud, are skipped, so on a lake it snaps to the lake bed). `at:[x,y,z]` is absolute. `size` is a multiplier (1 = default, clamp 0.5..3), never voxels. Local axes: +x east, +z south; "front" below means +z.

| gen | origin at `at` | default size (x × y × z) | notes |
|---|---|---|---|
| `building` | min corner (corner-anchored, footprint `w`×`d`; stone base slab 1 voxel beyond each side) | `w`12 × `d`10, `floors`2 × `fh`4, plus roof | `door` `+z` default. `wall` is one material name or a list of names (random mix per voxel). Fields not listed in the building table are ignored |
| `house` | min corner | `w`9 × `d`7 × `h`5 plus roof | simple hollow house; prefer `building` |
| `ship` | min corner, bow toward +x | 23 × ~25 × 9 incl. mast | hull y0 at `at` |
| `sailboat` | min corner, bow +x | 13 × ~14 × 6 | hull y0 at `at`; to float, put `at` y at the water surface minus 1 |
| `lighthouse` | centre | ~11 wide × 28 tall | fixed look |
| `windmill` | centre | ~11 wide × 16 tall, sails on the +z face | `angle` rotates the sails |
| `volcano` | centre of the cone | radius 14·size, height 16·size, crater radius 2.5·size | already contains a lava-filled crater and one lava stream; add rivers with lava `path`/`line` ops and `glow` materials |
| `tower` | centre | `r` 4, `h` 16 plus cone roof | `mat`, `r`, `h` only |
| `castle` | min corner | `w`/`d` 30 | |
| `barrel`, `crate` | centre / min corner | ~6 × 6 × 6 / 4 × 4 × 4 | |
| `tree` | trunk centre | oak ~7 tall, pine ~9, `size` scales | `style` `oak pine palm dead cherry` |

Rule of thumb for scale: a person-sized prop is 3 voxels, a door is 2 high, a house wall is 8 to 12. A `ship` is two houses long. Plan 100 ops and a grid under 160 on each side.

### Water, lakes and boats
- `lake` carves down by `depth` and fills water up to the surrounding ground height (the "water surface"). Surface y = ground y of the rim. Boats and piers use that y: boat `at:[x, surfaceY, z]`, pier deck at surfaceY+1, stilts from the lake bed up to the deck.
- `terrain` has `water` (level) and `waterMat`. There is no separate water colour field; change the water look with `waterMat` or with the `look`/fog.
- Do not hard-code heights from guesses. Either use `at:[x,z]`, or read the value off `TERRAIN_INFO` after the first load.

### Fields that do NOT exist (agents invent these)
`skyscraper` takes `h` in voxels (default 30), `w`, `d`, `mat`, `window`; it has no `floors` (only `building` does). `harbor`: `dock:false` removes the dock; it also takes `boats`, `level`, `edge`, `bed`. `repeat` needs `step`, or `$i` expressions inside its item (e.g. `"at":["10+6*$i",0]"`). `terrain` takes `baseHeight`/`mats`, not `base`. `scene.schema.json` is strict and generated from the engine (`python3 tools/gen_schema.py`): an unknown top-level key, op name or op field is a schema error, so validate with it (`jsonschema`, or your editor) if you have no render loop. Use canonical op names (`cyl`, `box`, `sphere`), not aliases like `cylinder`. `voxelDocs()` in the page console lists the same fields.

### Lighting recipes (so scenes are not murky)
- Dusk with glowing subject: `look` sunset, `time` ~18, **low fog**, add 6 to 10 `glow` materials (lava, windows, lanterns) and keep the sky colour clearly different from the subject colour. A red sky plus dark red rock plus red fog hides everything.
- Dawn mist: use fog sparingly; heavy fog flattens the whole scene.
- Night: `light.moon` and `ambient` >= 1.2 or the underside and shadows go black.

### Preflight (check mentally before answering, no tools needed)
1. Every placed thing uses `at:[x,z]` (or a stated reason not to), including inside prefabs for ground-level things.
2. Every `repeat` has `count` and `step`; every `scatter` has `item` and `on` (a material the ground really has).
3. Only fields from the tables above; no invented fields; materials only from the material list.
4. Anchors respected: corner-anchored items (`building`, `ship`, `sailboat`, `castle`) are placed by their min corner, so centre them yourself.
5. At most ~100 ops, scene grid under 160 per axis, nothing floating unless `float:true`.
6. The main subject is bigger and brighter than its surroundings.

## Hero props (model the things that make the scene yours)
A hero prop is a small custom object built from shape ops and saved as a named prefab, then placed with `use`. Strong models should build **2 to 4 per scene**; small or weak models should build at most 1 and use generators for everything else. Pick props that the prompt names and no generator covers: a hover-bike, a ramen stall, a clock tower, a skull rock, a market awning, a mooring mast.

Recipe (about 10 to 25 ops per prop):
1. **Silhouette first.** One or two big shapes (`rbox`, `cyl`, `wedge`, `lathe`, `loft`) that read correctly from 30 voxels away. Size it with the scale rules: person 3, door 2 high, house wall 8 to 12.
2. **Symmetry.** Build half and mirror it: `"mirror":"z","mirrorAt":<centre>` on each op halves the work and keeps it clean.
3. **Material breakup.** Give each big surface a list of 2 or 3 close materials (`["metal","#3a3f4d"]`), a dark underside, and a lighter top. Never one flat colour.
4. **One or two glow details.** A `|g` colour (`"#ffffcc|g"`) or `glow` material on lamps, windows or trim. It lights the scene and draws the eye.
5. **Repeat, don't copy-paste.** Use `repeat` with `count` and `step` for wheels, legs, slats, crates, rungs.
6. **Local coordinates.** Build from `[0,0,0]` as the footprint's min corner and y=0 as the ground. Define the prefab before the ops that use it, and place it with `"op":"use","name":"bike","at":[x,z]` so it snaps to the ground. `rot` turns it; `scale` sizes it.

Example: a hover-bike prefab (about 12 ops, 15 voxels long):
```json
"prefabs": {"bike": [
 {"op":"rbox","from":[1,3,0],"to":[13,5,2],"radius":1,"mat":["#d4145a","#b01048"],"mirror":"z","mirrorAt":2},
 {"op":"box","from":[3,6,0],"to":[7,6,2],"mat":"rubber","mirror":"z","mirrorAt":2},
 {"op":"wedge","from":[9,6,0],"to":[12,8,2],"dir":"-x","mat":"#66e0ff|t.5","mirror":"z","mirrorAt":2},
 {"op":"repeat","count":[2,1,1],"step":[9,0,0],"item":{"op":"box","from":[1,1,0],"to":[3,2,4],"mat":["metal","#3a3f4d"]}},
 {"op":"repeat","count":[2,1,1],"step":[9,0,0],"item":{"op":"box","from":[1,0,1],"to":[3,0,3],"mat":"#27e6ff|g"}},
 {"op":"box","from":[14,3,1],"to":[14,4,3],"mat":"#ffffcc|g"}
]}
```
placed with `{"op":"use","name":"bike","at":[40,30],"rot":30}`.

Budget: hero props use at most 40 percent of your ops; the rest is terrain, layout, generators and lighting. Do not hand-model filler (trees, barrels, fences) that a generator already makes. If you are unsure about size, make the prop the size of the closest generator in the anchors table.
