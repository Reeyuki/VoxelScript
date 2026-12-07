# Contributing

Thanks for helping. Three easy ways in: add a scene, improve `SKILL.md` / the engine, or report a bad scene.

## Add a scene

1. Get a model to write one JSON scene from a prompt, using [`SKILL.md`](SKILL.md) and [`scene.schema.json`](scene.schema.json).
2. Save it as `scenes/<snake_case_name>.json` (e.g. `scenes/haunted_mill.json`).
3. Render and check it (needs `pip install playwright && playwright install chromium`):
   ```bash
   python3 tools/shoot.py /tmp/t haunted_mill --views front --clean --size 1280x800
   cp /tmp/t/haunted_mill_front.png docs/img/haunted-mill.png
   python3 -c "from PIL import Image;Image.open('docs/img/haunted-mill.png').resize((800,500)).convert('RGB').save('gallery/thumbs/haunted-mill.jpg')"
   ```
   Fix every error in the Issues panel / `window.voxelIssues` first.
4. Add an entry to [`gallery/index.json`](gallery/index.json):
   ```json
   {"id":"haunted-mill","title":"Haunted mill","file":"scenes/haunted_mill.json","thumb":"gallery/thumbs/haunted-mill.jpg","model":"Model name","provider":"where it ran","prompt":"the exact prompt"}
   ```
5. Regenerate the README gallery: `python3 tools/gen_readme_gallery.py`.
6. Open a PR with the scene, thumbnail, screenshot, and index entry.

### Naming
- Files: `snake_case.json`; ids and images: `kebab-case`.
- `title`: short and human ("Haunted mill").

### Attribution
- `model` must name the model that actually wrote the scene (exact version if known, otherwise `unknown`). Put the runtime in `provider` (e.g. `llama.cpp, local`).
- `prompt` is the real prompt you gave, not a polished retelling.

### No hand-edits without a note
Scenes in the gallery show what a model can do. If you edited the JSON by hand (even a small fix), say so in a `note` field of the gallery entry describing what you changed. Unnoted hand-edits will be asked to be reverted. Fixing the engine or `SKILL.md` so the model gets it right itself is preferred.

## Improve SKILL.md or the engine
- Keep the engine a single file (`voxel-engine.html`), no build step.
- If you add an op, field or generator, run `python3 tools/gen_schema.py` to update `scene.schema.json`.
- Show a before/after render. Don't change look of existing gallery scenes without saying so.

## Report a bad scene or bug
[Open an issue](https://github.com/Reeyuki/voxelscript/issues/new) with: gallery id or scene JSON, browser/OS, what you expected, a screenshot. Console errors help.
