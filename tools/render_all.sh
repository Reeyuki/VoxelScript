#!/usr/bin/env bash
# Regenerate every gallery image (1600x1000 PNG + 800x500 thumbnail) and the 20s hero video at Fine 2x on the GPU.
# usage: tools/render_all.sh   (needs playwright, chromium, ffmpeg; takes a long time with a software renderer)
set -e
cd "$(dirname "$0")/.."
OUT=${OUT:-/tmp/voxelscript_render}; mkdir -p "$OUT/big"
NAMES=$(python3 - <<'P'
import json;print(' '.join(e['file'].split('/')[-1][:-5] for e in json.load(open('gallery/index.json'))))
P
)
python3 tools/shoot.py "$OUT/big" $NAMES --views front --clean --size 1600x1000 --scale 2
python3 - "$OUT" <<'P'
import json,sys
from PIL import Image
out=sys.argv[1]
for e in json.load(open('gallery/index.json')):
    n=e['file'].split('/')[-1][:-5]; im=Image.open(f'{out}/big/{n}_front.png').convert('RGB')
    im.save(f"docs/img/{e['id']}.png", optimize=True)
    im.resize((800,500), Image.LANCZOS).save(e['thumb'], quality=88)
P
python3 tools/render_video.py "$OUT/hero" ${HERO:-mayan_luna ski_lodge japanese_teahouse sunken_ruins wizard_study} --hero --seconds 4.4 --from 0 --to 0.5 --fps 30 --scale 2
ffmpeg -y -loglevel error -i "$OUT/hero/hero.mp4" -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -movflags +faststart docs/hero.mp4
ffmpeg -y -loglevel error -i "$OUT/hero/hero.mp4" -vf "fps=12,scale=960:-1" -loop 0 -quality 45 docs/hero.webp
python3 tools/gen_readme_gallery.py
