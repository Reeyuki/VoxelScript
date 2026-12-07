#!/usr/bin/env python3
"""Render voxel scenes headlessly and print the engine's warnings.

usage: python3 tools/shoot.py OUT_DIR scene_name [scene_name ...] [--views front,back,below,top] [--size 1280x800]

Scenes are read from scenes/<name>.json. Needs: pip install playwright and a Chromium
(playwright install chromium, or set CHROMIUM=/usr/bin/chromium).
Writes OUT_DIR/<name>_<view>.png (--clean hides the UI, --jpeg for thumbnails) and OUT_DIR/report.json (voxel stats, voxelIssues, critique).
"""
import sys, json, os, threading, http.server, functools, argparse
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIEWS = {'front': {'azimuth': 40, 'elevation': 25}, 'back': {'azimuth': 220, 'elevation': 12},
         'below': {'azimuth': 40, 'elevation': -35}, 'top': {'azimuth': 0, 'elevation': 80}}

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('names', nargs='+')
ap.add_argument('--views', default='front,back,below,top')
ap.add_argument('--size', default='1280x800')
ap.add_argument('--clean', action='store_true', help='hide the UI (for README screenshots)')
ap.add_argument('--scale', type=int, default=1, help='resolution multiplier (1-4)')
ap.add_argument('--jpeg', action='store_true', help='write .jpg instead of .png (thumbnails)')
a = ap.parse_args()
W, H = (int(v) for v in a.size.split('x'))
os.makedirs(a.out, exist_ok=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *x, **k):
        pass
h = functools.partial(Q, directory=ROOT)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
threading.Thread(target=srv.serve_forever, daemon=True).start()
port = srv.server_address[1]

report, errs = {}, []
with sync_playwright() as p:
    kw = {'args': ['--no-sandbox', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--use-gl=angle', '--use-angle=vulkan', '--enable-features=Vulkan,VulkanFromANGLE,DefaultANGLEVulkan', '--disable-vulkan-surface', '--enable-unsafe-webgpu']}
    if os.environ.get('CHROMIUM'):
        kw['executable_path'] = os.environ['CHROMIUM']
    elif os.path.exists('/usr/bin/chromium'):
        kw['executable_path'] = '/usr/bin/chromium'
    b = p.chromium.launch(**kw)
    pg = b.new_page(viewport={'width': W, 'height': H})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/voxel-engine.html?t=3&scale=' + str(a.scale) + ('&clean=1' if a.clean else ''))
    pg.wait_for_timeout(2500)
    for n in a.names:
        sc = json.load(open(f'{ROOT}/scenes/{n}.json'))
        info = {}
        for v in a.views.split(','):
            s = dict(sc)
            s['camera'] = {**(sc.get('camera') or {}), **VIEWS[v], 'mode': 'orbit'}
            pg.evaluate('s=>window.loadScene(s)', s)
            pg.wait_for_timeout(2500)
            pg.screenshot(path=f'{a.out}/{n}_{v}.' + ('jpg' if a.jpeg else 'png'), **({'type': 'jpeg', 'quality': 84} if a.jpeg else {}))
            if 'stat' not in info:
                info['stat'] = pg.evaluate("document.getElementById('stat').textContent")
                info['issues'] = pg.evaluate("(window.voxelIssues||[]).map(i=>i.code+': '+String(i.msg).slice(0,140))")
                info['critique'] = pg.evaluate("(()=>{try{const c=critique();return{score:c.score,issues:c.issues.map(i=>i.code)}}catch(e){return String(e)}})()")
        report[n] = info
    b.close()
report['_pageerrors'] = errs[:10]
json.dump(report, open(f'{a.out}/report.json', 'w'), indent=1)
for n, i in report.items():
    if n.startswith('_'):
        continue
    print(n, i['stat'], 'critique', i['critique'])
    for s in i['issues'][:12]:
        print('   ', s)
