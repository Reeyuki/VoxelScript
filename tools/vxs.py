#!/usr/bin/env python3
"""VXS: lossless line-based text form of scene JSON. Spec: docs/VXS.md.

API:  loads(text) -> dict,  dumps(obj, compact=True) -> str
CLI:  python3 tools/vxs.py to-vxs IN.json OUT.vxs [--pretty]
      python3 tools/vxs.py to-json IN.vxs OUT.json
"""
import copy
import json
import re
import sys

NUM_RE = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?')
IDENT_RE = re.compile(r'[A-Za-z_][A-Za-z0-9_]*')
CLOSERS = (']', '}')

# Positional fields per op (spec: docs/VXS.md, "Positional table").
POS_TABLE = {
    'box': ['from', 'to', 'mat'],
    'rbox': ['from', 'to', 'mat'],
    'sphere': ['at', 'r', 'mat'],
    'cyl': ['at', 'r', 'h', 'mat'],
    'line': ['from', 'to', 'r', 'mat'],
    'torus': ['at', 'R', 'r', 'mat'],
    'repeat': ['count', 'step'],
    'use': ['name', 'at'],
    'gen': ['type'],
    'fx': ['kind', 'at'],
}


# ---------- scalar and token helpers ----------

def _is_bare(s):
    if not s or s in ('true', 'false', 'null') or s[0] in '$!/~':
        return False
    if NUM_RE.fullmatch(s):
        return False
    return all(33 <= ord(c) <= 126 and c not in ',="[]{}' for c in s)


def _enc_scalar(v):
    if v is True:
        return 'true'
    if v is False:
        return 'false'
    if v is None:
        return 'null'
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if v != v or v in (float('inf'), float('-inf')):
            raise ValueError('non-finite float not representable')
        return re.sub(r'^(-?)0\.', r'\1.', repr(v))
    if isinstance(v, str):
        return v if _is_bare(v) else json.dumps(v, ensure_ascii=True)
    raise TypeError('not a scalar: %r' % (v,))


def _compact(v):
    return json.dumps(v, separators=(',', ':'), ensure_ascii=True, allow_nan=False)


def _enc_key(k):
    if IDENT_RE.fullmatch(k) and k not in ('def', 'prefab'):
        return k
    return json.dumps(k, ensure_ascii=True)


def _is_strlist(v):
    return isinstance(v, list) and len(v) >= 2 and all(isinstance(x, str) for x in v)


def _comma_ok(x):
    if isinstance(x, bool):
        return False
    if isinstance(x, (int, float)):
        return True
    return isinstance(x, str) and _is_bare(x)


def _is_block(v):
    if isinstance(v, list):
        return len(v) > 0 and all(isinstance(x, dict) for x in v)
    return isinstance(v, dict) and 'op' in v


def _is_prefab_dict(v):
    return isinstance(v, dict) and len(v) > 0 and all(isinstance(x, list) for x in v.values())


# ---------- dumper ----------

class _Dumper:
    def __init__(self, hoist, compact=False, size_form=False):
        self.hoist = hoist  # tuple(str list) -> '$mN'
        self.compact = compact
        self.size_form = size_form
        self.out = []

    def enc(self, v, use_hoist=True):
        if isinstance(v, list):
            if use_hoist and self.hoist and _is_strlist(v) and tuple(v) in self.hoist:
                return self.hoist[tuple(v)]
            if len(v) >= 2 and all(_comma_ok(x) for x in v):
                return ','.join(_enc_scalar(x) for x in v)
            return _compact(v)
        if isinstance(v, dict):
            return _compact(v)
        return _enc_scalar(v)

    def _size_token(self, frm, to):
        if not (isinstance(frm, list) and len(frm) == 3
                and all(isinstance(x, (int, float)) and not isinstance(x, bool)
                        for x in frm)):
            return None
        if not (isinstance(to, list) and len(to) == 3
                and all(isinstance(x, (int, float)) and not isinstance(x, bool)
                        for x in to)):
            return None
        encoded = self.enc([to_i - frm_i for frm_i, to_i in zip(frm, to)])
        comps = encoded.split(',')
        if len(comps) != 3:
            return None
        for i, comp in enumerate(comps):
            parsed = _scalar(comp)
            if not (isinstance(parsed, (int, float)) and not isinstance(parsed, bool)):
                return None
            if repr(frm[i] + parsed) != repr(to[i]):
                return None
            if isinstance(frm[i] + parsed, float) != isinstance(to[i], float):
                return None
        return '~' + encoded

    def top(self, k, v):
        if k == 'prefabs' and _is_prefab_dict(v):
            for name, items in v.items():
                self.out.append('prefab %s [' % self.enc(name))
                self.items(items, 1)
                self.out.append(']')
            return
        kt = _enc_key(k)
        if isinstance(v, dict):
            if not v:
                self.out.append(kt + ' {}')
            else:
                self.out.append(' '.join([kt] + ['%s=%s' % (_enc_key(a), self.enc(b))
                                                 for a, b in v.items()]))
        elif isinstance(v, list):
            if not v:
                self.out.append(kt + ' []')
            elif all(isinstance(x, dict) for x in v):
                self.out.append(kt + ' [')
                self.items(v, 1)
                self.out.append(']')
            elif self.hoist and _is_strlist(v) and tuple(v) in self.hoist:
                self.out.append(kt + ' ' + self.hoist[tuple(v)])
            elif len(v) >= 2:
                self.out.append(' '.join([kt] + [self.enc(x) for x in v]))
            else:
                self.out.append(kt + ' ' + _compact(v))
        else:
            self.out.append(kt + ' ' + self.enc(v))

    def items(self, items, depth):
        ind = '' if self.compact else '  ' * depth
        for x in items:
            if isinstance(x, dict) and 'op' in x:
                self.op(x, depth)
            else:
                self.out.append(ind + '! ' + self.enc(x))

    def op(self, rec, depth):
        name = rec['op']
        pos = POS_TABLE.get(name, []) if isinstance(name, str) else []
        n = 0
        while n < len(pos) and pos[n] in rec:
            n += 1
        parts = [self.enc(name)]
        for f in pos[:n]:
            if self.size_form and name in ('box', 'rbox') and f == 'to' and 'from' in rec:
                sf = self._size_token(rec['from'], rec['to'])
                if sf is not None:
                    parts.append(sf)
                    continue
            parts.append(self.enc(rec[f]))
        block = None
        kv = []
        for k, v in rec.items():
            if k == 'op' or k in pos[:n]:
                continue
            if block is None and _is_block(v):
                block = k
                continue
            kv.append('%s=%s' % (_enc_key(k), self.enc(v)))
        head = ' '.join(parts + kv)
        ind = '' if self.compact else '  ' * depth
        if block is None:
            self.out.append(ind + head)
            return
        v = rec[block]
        is_list = isinstance(v, list)
        self.out.append(ind + head + ' ' + _enc_key(block) + (' [' if is_list else ' {'))
        self.items(v if is_list else [v], depth + 1)
        self.out.append(ind + (']' if is_list else '}'))


def dumps(obj, compact=True, size_form=None):
    if not isinstance(obj, dict):
        raise TypeError('top level must be a dict')
    if size_form is None:
        size_form = compact
    counts = {}
    order = []

    def walk(x):
        if isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            if _is_strlist(x):
                t = tuple(x)
                if t not in counts:
                    counts[t] = 0
                    order.append(t)
                counts[t] += 1
            for v in x:
                walk(v)

    walk(obj)
    picked = sorted([t for t in order if counts[t] >= 3], key=lambda t: -counts[t])
    hoist = {}
    defs = []
    plain = _Dumper({})
    for i, t in enumerate(picked, 1):
        name = '$m%d' % i
        hoist[t] = name
        defs.append('def %s %s' % (name, plain.enc(list(t), use_hoist=False)))
    d = _Dumper(hoist, compact=compact, size_form=size_form)
    for k, v in obj.items():
        d.top(k, v)
    return '\n'.join(defs + d.out) + '\n'


# ---------- parser ----------

def _scan_quoted(s, i):
    j = i + 1
    n = len(s)
    while True:
        if j >= n:
            raise ValueError('unterminated string')
        c = s[j]
        if c == '\\':
            j += 2
            continue
        if c == '"':
            return j + 1
        j += 1


def _scan_json(s, i):
    depth = 0
    j = i
    n = len(s)
    while j < n:
        c = s[j]
        if c == '"':
            j = _scan_quoted(s, j)
            continue
        if c in '[{':
            depth += 1
        elif c in ']}':
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    raise ValueError('unbalanced JSON token')


def _read_raw(s, i):
    c = s[i]
    if c == '"':
        return _scan_quoted(s, i)
    if c in '[{':
        return _scan_json(s, i)
    j = s.find(' ', i)
    return len(s) if j < 0 else j


def _tokenize(s):
    """Return ([(key_or_None, raw_text)], opener_char_or_None)."""
    toks = []
    i = 0
    n = len(s)
    opener = None
    while i < n:
        if s[i] == ' ':
            i += 1
            continue
        if s[i] in '[{' and i + 1 == n:
            opener = s[i]
            break
        key = None
        if s[i] == '"':
            e = _scan_quoted(s, i)
            if e < n and s[e] == '=':
                key = json.loads(s[i:e])
                i = e + 1
        else:
            m = IDENT_RE.match(s, i)
            if m and m.end() < n and s[m.end()] == '=':
                key = m.group(0)
                i = m.end() + 1
        if i >= n:
            raise ValueError('missing value in: ' + s)
        e = _read_raw(s, i)
        toks.append((key, s[i:e]))
        i = e
    return toks, opener


def _pop_block(toks, opener):
    if not toks or toks[-1][0] is not None:
        raise ValueError('block opener needs a field name')
    return toks[:-1], toks[-1][1], opener


def _name(raw):
    if raw[0] == '"':
        return json.loads(raw)
    if not IDENT_RE.fullmatch(raw):
        raise ValueError('bad key name: ' + raw)
    return raw


def _scalar(p):
    if p == 'true':
        return True
    if p == 'false':
        return False
    if p == 'null':
        return None
    if NUM_RE.fullmatch(p):
        return float(p) if any(c in p for c in '.eE') else int(p)
    return p


def _decode(raw, macros):
    c = raw[0]
    if c == '~':
        raise ValueError('~ only valid as box/rbox size')
    if c == '"' or c in '[{':
        return json.loads(raw)
    if c == '$':
        name = raw[1:]
        if name not in macros:
            raise ValueError('unknown macro ' + raw)
        return copy.deepcopy(macros[name])
    if ',' in raw:
        return [_scalar(p) for p in raw.split(',')]
    return _scalar(raw)


def _top_value(toks, macros):
    if not toks:
        raise ValueError('missing value')
    keyed = [k is not None for k, _ in toks]
    if any(keyed):
        if not all(keyed):
            raise ValueError('mixed positional and key=value')
        d = {}
        for k, raw in toks:
            if k in d:
                raise ValueError('duplicate key ' + k)
            d[k] = _decode(raw, macros)
        return d
    if len(toks) == 1:
        return _decode(toks[0][1], macros)
    return [_decode(raw, macros) for _, raw in toks]


def _build_op(toks, macros):
    if not toks or toks[0][0] is not None:
        raise ValueError('op line must start with an op name')
    name = _decode(toks[0][1], macros)
    rec = {'op': name}
    pos = POS_TABLE.get(name, []) if isinstance(name, str) else []
    npos = 0
    seen_kv = False
    for k, raw in toks[1:]:
        if k is None:
            if seen_kv or npos >= len(pos):
                raise ValueError('bad positional value in op %r' % (name,))
            if name in ('box', 'rbox') and npos == 1 and raw.startswith('~'):
                if 'from' not in rec:
                    raise ValueError('~size needs from set first in op %r' % (name,))
                frm = rec['from']
                if not (isinstance(frm, list) and len(frm) == 3
                        and all(isinstance(x, (int, float)) and not isinstance(x, bool)
                                for x in frm)):
                    raise ValueError('from must be 3 numbers for ~size in op %r' % (name,))
                parts = raw[1:].split(',')
                if len(parts) != 3:
                    raise ValueError('~size needs exactly 3 components in op %r' % (name,))
                d = []
                for p in parts:
                    v = _scalar(p)
                    if not (isinstance(v, (int, float)) and not isinstance(v, bool)):
                        raise ValueError('~size component must be a number in op %r' % (name,))
                    d.append(v)
                rec['to'] = [f + di for f, di in zip(frm, d)]
                npos += 1
                continue
            rec[pos[npos]] = _decode(raw, macros)
            npos += 1
        else:
            if k in rec:
                raise ValueError('duplicate field ' + k)
            seen_kv = True
            rec[k] = _decode(raw, macros)
    return rec


def _open_block(owner, field, opener, stack):
    if opener == '[':
        L = []
        owner[field] = L
        stack.append({'kind': 'list', 'L': L})
    else:
        owner[field] = None
        stack.append({'kind': 'single', 'owner': owner, 'field': field, 'n': 0})


def _add(fr, item):
    if fr['kind'] == 'list':
        fr['L'].append(item)
    else:
        if fr['n']:
            raise ValueError('single block takes exactly one item')
        fr['owner'][fr['field']] = item
        fr['n'] = 1


def loads(text):
    macros = {}
    top = {}
    stack = []
    ln = 0
    try:
        for ln, raw_line in enumerate(text.split('\n'), 1):
            line = raw_line.strip(' \t\r')
            if not line or line.startswith('//'):
                continue
            if stack:
                fr = stack[-1]
                if line in CLOSERS:
                    stack.pop()
                    want = ']' if fr['kind'] == 'list' else '}'
                    if line != want or (fr['kind'] == 'single' and fr['n'] != 1):
                        raise ValueError('bad block close')
                    continue
                if line.startswith('! '):
                    _add(fr, _decode(line[2:], macros))
                    continue
                toks, opener = _tokenize(line)
                bname = bopen = None
                if opener:
                    toks, bname, bopen = _pop_block(toks, opener)
                item = _build_op(toks, macros)
                _add(fr, item)
                if bopen:
                    _open_block(item, _name(bname), bopen, stack)
                continue
            if line in CLOSERS:
                raise ValueError('unmatched block close')
            toks, opener = _tokenize(line)
            if opener:
                toks, bname, bopen = _pop_block(toks, opener)
                if bopen != '[':
                    raise ValueError('top-level block must open with [')
                if len(toks) == 1 and toks[0] == (None, 'prefab'):
                    name = _decode(bname, macros)
                    pf = top.setdefault('prefabs', {})
                    if name in pf:
                        raise ValueError('duplicate prefab ' + str(name))
                    L = []
                    pf[name] = L
                    stack.append({'kind': 'list', 'L': L})
                elif not toks:
                    key = _name(bname)
                    if key in top:
                        raise ValueError('duplicate key ' + key)
                    L = []
                    top[key] = L
                    stack.append({'kind': 'list', 'L': L})
                else:
                    raise ValueError('bad top-level block line')
                continue
            if not toks or toks[0][0] is not None:
                raise ValueError('top-level line must start with a key')
            head = toks[0][1]
            rest = toks[1:]
            if head == 'def':
                if (len(rest) != 2 or rest[0][0] is not None or not rest[0][1].startswith('$')
                        or rest[1][0] is not None):
                    raise ValueError('bad def line')
                macros[rest[0][1][1:]] = _decode(rest[1][1], macros)
                continue
            key = _name(head)
            if key in top:
                raise ValueError('duplicate key ' + key)
            top[key] = _top_value(rest, macros)
        if stack:
            raise ValueError('unclosed block at end of file')
    except (ValueError, TypeError, IndexError, KeyError) as e:
        raise ValueError('line %d: %s' % (ln, e)) from e
    return top


# ---------- CLI ----------

def main(argv):
    args = argv[1:]
    if not args or args[0] not in ('to-vxs', 'to-json'):
        print(__doc__)
        return 2
    cmd = args[0]
    rest = args[1:]
    pretty = False
    if '--pretty' in rest:
        pretty = True
        rest.remove('--pretty')
    if len(rest) != 2:
        print(__doc__)
        return 2
    inp, outp = rest
    if cmd == 'to-vxs':
        with open(inp, encoding='utf-8') as f:
            obj = json.load(f)
        with open(outp, 'w', encoding='utf-8', newline='\n') as f:
            f.write(dumps(obj, compact=not pretty))
    else:
        with open(inp, encoding='utf-8') as f:
            obj = loads(f.read())
        with open(outp, 'w', encoding='utf-8') as f:
            json.dump(obj, f, indent=1, ensure_ascii=False)
            f.write('\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
