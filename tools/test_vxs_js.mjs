// Cross-check: vxsLoads (tools/vxs.js) on every scenes/**/*.vxs must equal tools/vxs.py to-json output.
// Run: node tools/test_vxs_js.mjs   Exit status nonzero on any failure.
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const here = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.dirname(here);
const { vxsLoads } = require(path.join(here, 'vxs.js'));
const PY = path.join(here, 'vxs.py');
const SCENES = path.join(ROOT, 'scenes');

// Numbers compare numerically (int/float interchangeable); bool/null/string types must match exactly.
function eq(a, b) {
  if (a === null || b === null) return a === b;
  if (typeof a !== typeof b) return false;
  if (typeof a !== 'object') return a === b;
  if (Array.isArray(a) !== Array.isArray(b)) return false;
  if (Array.isArray(a)) return a.length === b.length && a.every((x, i) => eq(x, b[i]));
  const ka = Object.keys(a).sort(), kb = Object.keys(b).sort();
  return ka.length === kb.length && ka.every((k, i) => k === kb[i] && eq(a[k], b[k]));
}

function walk(dir, out = []) {
  for (const ent of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, ent.name);
    if (ent.isDirectory()) walk(p, out);
    else if (ent.isFile() && p.endsWith('.vxs')) out.push(p);
  }
  return out;
}

const files = walk(SCENES).sort();
let fails = 0;
// Size form, whitespace and error fixtures (JS loader only; Python is the reference for scenes).
const TEXT_CASES = [
  ['size positive', 'ops [\nbox 145,32,118 ~9,4,6 stone,gray\n]\n',
    { ops: [{ op: 'box', from: [145, 32, 118], to: [154, 36, 124], mat: ['stone', 'gray'] }] }],
  ['size negative', 'ops [\nbox 10,10,10 ~-2,-1,-3 red\n]\n',
    { ops: [{ op: 'box', from: [10, 10, 10], to: [8, 9, 7], mat: 'red' }] }],
  ['size zero', 'ops [\nbox 4,4,4 ~0,0,0 red\n]\n', { ops: [{ op: 'box', from: [4, 4, 4], to: [4, 4, 4], mat: 'red' }] }],
  ['size decimals', 'ops [\nbox 1.5,2,3 ~-2,0.5,1 red\n]\n',
    { ops: [{ op: 'box', from: [1.5, 2, 3], to: [-0.5, 2.5, 4], mat: 'red' }] }],
  ['size extra fields', 'ops [\nbox 0,0,0 ~1,1,1 stone glow=2\n]\n',
    { ops: [{ op: 'box', from: [0, 0, 0], to: [1, 1, 1], mat: 'stone', glow: 2 }] }],
  ['size rbox', 'ops [\nrbox 0,0,0 ~3,3,3 glass\n]\n', { ops: [{ op: 'rbox', from: [0, 0, 0], to: [3, 3, 3], mat: 'glass' }] }],
  ['plain to kept', 'ops [\nbox 0,0,0 5 red\n]\n', { ops: [{ op: 'box', from: [0, 0, 0], to: 5, mat: 'red' }] }],
  ['fx positional', 'ops [\nfx emitter 10,14,20 preset=smoke tag=chimney\nfx anim target=blades rot=0,0,40\n]\n',
    { ops: [{ op: 'fx', kind: 'emitter', at: [10, 14, 20], preset: 'smoke', tag: 'chimney' }, { op: 'fx', kind: 'anim', target: 'blades', rot: [0, 0, 40] }] }],
  ['fx quoted expr and json legend', 'ops [\nfx field 25,2,25 size=6,8,6 g="0.5+0.2*noise(x,y,z+t)" legend={"o":"#ffe27a"} grid=".o.|oOo|.o."\n]\n',
    { ops: [{ op: 'fx', kind: 'field', at: [25, 2, 25], size: [6, 8, 6], g: '0.5+0.2*noise(x,y,z+t)', legend: { o: '#ffe27a' }, grid: '.o.|oOo|.o.' }] }],
  ['tag on box', 'ops [\nbox 0,0,0 ~1,1,1 wood tag=blades\n]\n',
    { ops: [{ op: 'box', from: [0, 0, 0], to: [1, 1, 1], mat: 'wood', tag: 'blades' }] }],
  ['quoted tilde string', 's "~x"\n', { s: '~x' }],
  ['indented equals flat', '  ops [\n\t\tbox 0,0,0 ~1,1,1 stone\n\t]\n',
    { ops: [{ op: 'box', from: [0, 0, 0], to: [1, 1, 1], mat: 'stone' }] }],
];
const TEXT_ERRORS = ['ops [\nbox ~1,1,1 5,5,5 red\n]\n', 'ops [\nbox 0,0,0 ~1,2 red\n]\n',
  'ops [\nbox 0,0,0 ~a,b,c red\n]\n', 'ops [\nbox from=0,0,0 to=~1,1,1 mat=red\n]\n', 's ~1,2,3\n'];
for (const [label, text, want] of TEXT_CASES) {
  let ok = false;
  try { ok = eq(vxsLoads(text), want); } catch (e) { ok = false; }
  console.log(ok ? 'PASS' : 'FAIL', 'text', label);
  if (!ok) fails++;
}
for (const text of TEXT_ERRORS) {
  let threw = false;
  try { vxsLoads(text); } catch (e) { threw = true; }
  console.log(threw ? 'PASS' : 'FAIL', 'text error', JSON.stringify(text));
  if (!threw) fails++;
}

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'vxs-js-'));
try {
  for (const src of files) {
    const rel = path.relative(ROOT, src);
    const out = path.join(tmp, rel.replace(/[\\/]/g, '__').replace(/\.vxs$/, '.json'));
    try {
      execFileSync('python3', [PY, 'to-json', src, out], { stdio: ['ignore', 'ignore', 'pipe'] });
      const want = JSON.parse(fs.readFileSync(out, 'utf8'));
      const got = vxsLoads(fs.readFileSync(src, 'utf8'));
      if (eq(got, want)) console.log('PASS', rel);
      else { fails++; console.log('FAIL', rel, 'mismatch'); }
    } catch (e) {
      fails++;
      console.log('FAIL', rel, String(e.stderr || e.message).split('\n').filter(Boolean).pop());
    }
  }
} finally {
  fs.rmSync(tmp, { recursive: true, force: true });
}
console.log(`${files.length - fails}/${files.length} passed`);
process.exit(fails || files.length === 0 ? 1 : 0);
