#!/usr/bin/env python3
"""Render cinematic cutscene videos of scenes (deterministic frame-by-frame, needs ffmpeg + playwright + chromium).

usage:
  python3 tools/render_video.py OUT_DIR scene [scene ...] [--seconds 5] [--fps 30] [--size 1280x720]
      -> OUT_DIR/<scene>.mp4 per scene (uses scene.cutscene if present, else the automatic tour)
  python3 tools/render_video.py OUT_DIR a b c d --hero --seconds 5 --from 0.1 --to 0.6
      -> additionally OUT_DIR/hero.mp4 (+ hero.webp): the clips crossfaded into one montage
"""
import sys, os, json, subprocess, threading, http.server, functools, argparse
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('names', nargs='+')
ap.add_argument('--seconds', type=float, default=0, help='override duration (0 = scene.cutscene.duration or 20)')
ap.add_argument('--fps', type=int, default=30); ap.add_argument('--size', default='1280x720')
ap.add_argument('--from', dest='fr', type=float, default=None); ap.add_argument('--to', type=float, default=None)
ap.add_argument('--scale', type=int, default=2, help='resolution multiplier (1-4)')
ap.add_argument('--hero', action='store_true'); ap.add_argument('--fade', type=float, default=0.5)
a = ap.parse_args()
W, H = (int(v) for v in a.size.split('x')); os.makedirs(a.out, exist_ok=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *x, **k): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
port = srv.server_address[1]
clips = []
with sync_playwright() as p:
    kw = {'args': ['--no-sandbox', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--use-gl=angle', '--use-angle=vulkan', '--enable-features=Vulkan,VulkanFromANGLE,DefaultANGLEVulkan', '--disable-vulkan-surface', '--enable-unsafe-webgpu']}
    if os.path.exists('/usr/bin/chromium'): kw['executable_path'] = os.environ.get('CHROMIUM', '/usr/bin/chromium')
    b = p.chromium.launch(**kw)
    pg = b.new_page(viewport={'width': W, 'height': H})
    pg.add_init_script('window.__noAuto=true')
    pg.goto(f'http://127.0.0.1:{port}/voxel-engine.html?t=3&clean=1&scale={a.scale}'); pg.wait_for_timeout(2500)
    gal = {g['file'].split('/')[-1][:-5]: g for g in json.load(open(f'{ROOT}/gallery/index.json'))}
    for n in a.names:
        sc = json.load(open(f'{ROOT}/scenes/{n}.json'))
        cs = dict(sc.get('cutscene') or {})
        if a.seconds: cs['duration'] = a.seconds
        if a.fr is not None: cs['from'] = a.fr
        if a.to is not None: cs['to'] = a.to
        sc['cutscene'] = cs
        sc.pop('camera', None) if False else None
        pg.evaluate('s=>window.loadScene(s)', sc); pg.wait_for_timeout(2500)
        g = gal.get(n)
        pg.evaluate('([t,s])=>{document.getElementById("sName").textContent=t;document.getElementById("mchip").textContent=s}',
                    [g['title'] if g else n, ('made by ' + g['model']) if g else ''])
        dur = pg.evaluate('window.voxelCut.prepare()'); nf = int(dur * a.fps)
        mp4 = f'{a.out}/{n}.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(a.fps), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
        for i in range(nf):
            pg.evaluate('s=>window.voxelCut.seek(s)', i / a.fps)
            pg.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
            ff.stdin.write(pg.screenshot(type='jpeg', quality=94))
        ff.stdin.close(); ff.wait(); clips.append((mp4, dur)); print(n, mp4, f'{nf} frames', flush=True)
    b.close()
if a.hero and len(clips) > 1:
    f = a.fade; cmd = ['ffmpeg', '-y', '-loglevel', 'error']
    for m, _ in clips: cmd += ['-i', m]
    fl, last, off = [], '[0:v]', 0
    for i in range(1, len(clips)):
        off += clips[i-1][1] - f * (1 if i == 1 else 1) - (0 if i == 1 else 0)
        fl.append(f'{last}[{i}:v]xfade=transition=fade:duration={f}:offset={off - (f if i>1 else 0) + (f if i>1 else 0):.3f}[v{i}]'); last = f'[v{i}]'
    cmd += ['-filter_complex', ';'.join(fl), '-map', last, '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{a.out}/hero.mp4']
    subprocess.run(cmd, check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{a.out}/hero.mp4', '-vf', 'fps=15,scale=720:-1', '-loop', '0', '-quality', '70', f'{a.out}/hero.webp'], check=True)
    print('hero ->', f'{a.out}/hero.mp4')
