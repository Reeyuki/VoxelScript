// VXS parser: JS port of tools/vxs.py loads(). Spec: docs/VXS.md. Dependency-free; browser and node.
function vxsLoads(text) {
  const NUM_RE = /^[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?$/;
  const IDENT = /[A-Za-z_][A-Za-z0-9_]*/y;
  const IDENT_FULL = /^[A-Za-z_][A-Za-z0-9_]*$/;
  const POS = {
    box: ['from', 'to', 'mat'], rbox: ['from', 'to', 'mat'], sphere: ['at', 'r', 'mat'],
    cyl: ['at', 'r', 'h', 'mat'], line: ['from', 'to', 'r', 'mat'], torus: ['at', 'R', 'r', 'mat'],
    repeat: ['count', 'step'], use: ['name', 'at'], gen: ['type'], fx: ['kind', 'at'],
  };
  const has = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
  const put = (o, k, v) => Object.defineProperty(o, k, { value: v, writable: true, enumerable: true, configurable: true });
  const fail = (m) => { throw new Error(m); };
  const clone = (v) => JSON.parse(JSON.stringify(v));

  function scanQuoted(s, i) {
    let j = i + 1;
    for (; j < s.length; j++) {
      if (s[j] === '\\') j++;
      else if (s[j] === '"') return j + 1;
    }
    return fail('unterminated string');
  }
  function scanJson(s, i) {
    let depth = 0, j = i;
    for (; j < s.length; j++) {
      const c = s[j];
      if (c === '"') j = scanQuoted(s, j) - 1;
      else if (c === '[' || c === '{') depth++;
      else if ((c === ']' || c === '}') && --depth === 0) return j + 1;
    }
    return fail('unbalanced JSON token');
  }
  function readRaw(s, i) {
    const c = s[i];
    if (c === '"') return scanQuoted(s, i);
    if (c === '[' || c === '{') return scanJson(s, i);
    const j = s.indexOf(' ', i);
    return j < 0 ? s.length : j;
  }
  function tokenize(s) {
    const toks = [], n = s.length;
    let i = 0, opener = null;
    while (i < n) {
      if (s[i] === ' ') { i++; continue; }
      if ((s[i] === '[' || s[i] === '{') && i + 1 === n) { opener = s[i]; break; }
      let key = null;
      if (s[i] === '"') {
        const e = scanQuoted(s, i);
        if (e < n && s[e] === '=') { key = JSON.parse(s.slice(i, e)); i = e + 1; }
      } else {
        IDENT.lastIndex = i;
        const m = IDENT.exec(s);
        if (m && m.index + m[0].length < n && s[m.index + m[0].length] === '=') {
          key = m[0];
          i = m.index + m[0].length + 1;
        }
      }
      if (i >= n) fail('missing value in: ' + s);
      const e = readRaw(s, i);
      toks.push([key, s.slice(i, e)]);
      i = e;
    }
    return [toks, opener];
  }
  function popBlock(toks, opener) {
    if (!toks.length || toks[toks.length - 1][0] !== null) fail('block opener needs a field name');
    return [toks.slice(0, -1), toks[toks.length - 1][1], opener];
  }
  function name(raw) {
    if (raw[0] === '"') return JSON.parse(raw);
    return IDENT_FULL.test(raw) ? raw : fail('bad key name: ' + raw);
  }
  function scalar(p) {
    if (p === 'true') return true;
    if (p === 'false') return false;
    if (p === 'null') return null;
    return NUM_RE.test(p) ? Number(p) : p;
  }
  function sizeTo(frm, raw) {
    const isNum = (x) => typeof x === 'number';
    if (!Array.isArray(frm) || frm.length !== 3 || !frm.every(isNum)) fail('from must be 3 numbers for ~size');
    const d = raw.slice(1).split(',').map(scalar);
    if (d.length !== 3 || !d.every(isNum)) fail('~size needs 3 number components');
    return frm.map((f, i) => f + d[i]);
  }
  function decode(raw, macros) {
    const c = raw[0];
    if (c === '~') fail('~ only valid as box/rbox size');
    if (c === '"' || c === '[' || c === '{') return JSON.parse(raw);
    if (c === '$') {
      const nm = raw.slice(1);
      if (!has(macros, nm)) fail('unknown macro ' + raw);
      return clone(macros[nm]);
    }
    if (raw.includes(',')) return raw.split(',').map(scalar);
    return scalar(raw);
  }
  function topValue(toks, macros) {
    if (!toks.length) fail('missing value');
    const keyed = toks.filter((t) => t[0] !== null).length;
    if (keyed) {
      if (keyed !== toks.length) fail('mixed positional and key=value');
      const d = {};
      for (const [k, raw] of toks) {
        if (has(d, k)) fail('duplicate key ' + k);
        put(d, k, decode(raw, macros));
      }
      return d;
    }
    return toks.length === 1 ? decode(toks[0][1], macros) : toks.map((t) => decode(t[1], macros));
  }
  function buildOp(toks, macros) {
    if (!toks.length || toks[0][0] !== null) fail('op line must start with an op name');
    const op = decode(toks[0][1], macros);
    const rec = {};
    put(rec, 'op', op);
    const pos = typeof op === 'string' && has(POS, op) ? POS[op] : [];
    let npos = 0, seenKv = false;
    for (const [k, raw] of toks.slice(1)) {
      if (k === null) {
        if (seenKv || npos >= pos.length) fail('bad positional value in op');
        if (raw[0] === '~') {
          if (!(op === 'box' || op === 'rbox') || npos !== 1) fail('~ size only in box/rbox to');
          put(rec, 'to', sizeTo(rec.from, raw));
          npos++;
        } else put(rec, pos[npos++], decode(raw, macros));
      } else {
        if (has(rec, k)) fail('duplicate field ' + k);
        seenKv = true;
        put(rec, k, decode(raw, macros));
      }
    }
    return rec;
  }
  function openBlock(owner, field, opener, stack) {
    if (opener !== '[') { put(owner, field, null); stack.push({ kind: 'single', owner, field, n: 0 }); return; }
    const L = [];
    put(owner, field, L);
    stack.push({ kind: 'list', L });
  }
  function add(fr, item) {
    if (fr.kind === 'list') return fr.L.push(item);
    if (fr.n) fail('single block takes exactly one item');
    put(fr.owner, fr.field, item);
    fr.n = 1;
  }

  const macros = {}, top = {}, stack = [];
  let ln = 0;
  try {
    for (const raw of text.split('\n')) {
      ln++;
      const line = raw.replace(/^[ \t\r]+|[ \t\r]+$/g, '');
      if (!line || line.startsWith('//')) continue;
      if (stack.length) {
        const fr = stack[stack.length - 1];
        if (line === ']' || line === '}') {
          stack.pop();
          if (line !== (fr.kind === 'list' ? ']' : '}') || (fr.kind === 'single' && fr.n !== 1)) fail('bad block close');
          continue;
        }
        if (line.startsWith('! ')) { add(fr, decode(line.slice(2), macros)); continue; }
        let [toks, opener] = tokenize(line), bname = null, bopen = null;
        if (opener) [toks, bname, bopen] = popBlock(toks, opener);
        const item = buildOp(toks, macros);
        add(fr, item);
        if (bopen) openBlock(item, name(bname), bopen, stack);
        continue;
      }
      if (line === ']' || line === '}') fail('unmatched block close');
      let [toks, opener] = tokenize(line);
      if (opener) {
        let bname, bopen;
        [toks, bname, bopen] = popBlock(toks, opener);
        if (bopen !== '[') fail('top-level block must open with [');
        if (toks.length === 1 && toks[0][0] === null && toks[0][1] === 'prefab') {
          const nm = decode(bname, macros);
          if (!has(top, 'prefabs')) put(top, 'prefabs', {});
          const pf = top.prefabs;
          if (has(pf, nm)) fail('duplicate prefab ' + String(nm));
          const L = [];
          put(pf, nm, L);
          stack.push({ kind: 'list', L });
        } else if (!toks.length) {
          const key = name(bname);
          if (has(top, key)) fail('duplicate key ' + key);
          const L = [];
          put(top, key, L);
          stack.push({ kind: 'list', L });
        } else fail('bad top-level block line');
        continue;
      }
      if (!toks.length || toks[0][0] !== null) fail('top-level line must start with a key');
      const head = toks[0][1], rest = toks.slice(1);
      if (head === 'def') {
        if (rest.length !== 2 || rest[0][0] !== null || !rest[0][1].startsWith('$') || rest[1][0] !== null)
          fail('bad def line');
        put(macros, rest[0][1].slice(1), decode(rest[1][1], macros));
        continue;
      }
      const key = name(head);
      if (has(top, key)) fail('duplicate key ' + key);
      put(top, key, topValue(rest, macros));
    }
    if (stack.length) fail('unclosed block at end of file');
  } catch (e) {
    throw new Error('line ' + ln + ': ' + e.message);
  }
  return top;
}
if (typeof module !== 'undefined') module.exports = { vxsLoads };
