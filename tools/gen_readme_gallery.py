#!/usr/bin/env python3
"""Rebuild the gallery section of README.md from gallery/index.json.
usage: python3 tools/gen_readme_gallery.py   (replaces text between the GALLERY markers)"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g = json.load(open(f'{ROOT}/gallery/index.json'))
out = []
for e in g:
    img = 'docs/img/' + e['id'] + '.png'
    if not os.path.exists(img): img = e['thumb']
    live = 'https://reeyuki.github.io/voxelscript/voxel-engine.html#' + e['id']
    out.append(f"### {e['title']}\n\n[![{e['title']}]({img})]({live})\n\n"
               f"**Made by {e['model']}**" + (f" ({e['provider']})" if e.get('provider') and e['provider'] not in e['model'] else '') +
               f" · [open it live]({live}) · [scene JSON]({e['file']})\n\n"
               f"<details><summary>Prompt</summary>\n\n> {e['prompt']}" + (f"\n>\n> *{e['note']}*" if e.get('note') else '') + "\n\n</details>\n")
body = '\n'.join(out)
p = f'{ROOT}/README.md'; r = open(p).read()
r = re.sub(r'(<!-- GALLERY:START -->\n).*?(<!-- GALLERY:END -->)', lambda m: m.group(1) + body + '\n' + m.group(2), r, flags=re.S)
open(p, 'w').write(r)
print(len(g), 'scenes')
