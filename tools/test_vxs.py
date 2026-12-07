#!/usr/bin/env python3
"""Round-trip test for tools/vxs.py over scenes/**/*.vxs plus adversarial fixtures.

Checks: strict round trip for compact and non-compact dumps, size form (box/rbox `~dx,dy,dz`),
indentation tolerance in loads, and that both dump modes load to the same value.
Exit status is nonzero on any failure. Stdlib only.
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from vxs import dumps, loads  # noqa: E402


def strict_eq(a, b):
    """Strict deep equality: bool/None/str types must match exactly.
    int and float are interchangeable, bool is never interchangeable with int."""
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a == b
    if a is None or b is None:
        return a is b
    if isinstance(a, str) or isinstance(b, str):
        return isinstance(a, str) and isinstance(b, str) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    if isinstance(a, dict) and isinstance(b, dict):
        return set(a) == set(b) and all(strict_eq(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(strict_eq(x, y) for x, y in zip(a, b))
    return False


def exact_eq(a, b):
    """Stricter than strict_eq: int vs float, -0.0 vs 0.0 and key order must not change the JSON."""
    return json.dumps(a, sort_keys=True, allow_nan=False) == json.dumps(b, sort_keys=True, allow_nan=False)


def verify(obj, fails, label):
    """Round trip both modes; return (compact_text, errors)."""
    errs = []
    try:
        ct = dumps(obj, compact=True)
        nt = dumps(obj, compact=False)
        back_c = loads(ct)
        back_n = loads(nt)
        if not (strict_eq(back_c, obj) and exact_eq(back_c, obj)):
            errs.append('compact mismatch')
        if not (strict_eq(back_n, obj) and exact_eq(back_n, obj)):
            errs.append('non-compact mismatch')
        if not (strict_eq(back_c, back_n) and exact_eq(back_c, back_n)):
            errs.append('compact != non-compact')
        if any(t.startswith('~') for line in nt.split('\n') for t in line.split(' ')):
            errs.append('non-compact output used size form')
        if any(line != line.lstrip() for line in ct.split('\n') if line):
            errs.append('compact output indented')
        if ct.strip() and ('\n\n' in ct or ct.startswith('\n')):
            errs.append('compact output has blank lines')
        return ct, errs
    except Exception as e:  # report and continue
        fails.append(label)
        print('FAIL %s %s: %s' % (label, type(e).__name__, e))
        return '', ['exception']


def check(label, obj, fails):
    _, errs = verify(obj, fails, label)
    ok = not errs
    print('%s %s %s' % ('PASS' if ok else 'FAIL', label, ', '.join(errs)))
    if not ok:
        fails.append(label)


def fixtures():
    yield 'bool/null', {'v': True, 'w': False, 'n': None, 'l': [True, None, False]}
    yield 'tricky strings', {'s': ['', 'true', '1e5', 'inf', 'a b', 'a,b', 'a=b', '$m1', '//x', '-x',
                                   '#30d5c8|t.6', 'nan', '1_0', ' 5', 'x"y', '[1]', '~x', '~1,2,3']}
    yield 'single strings', {'a': '', 'b': 'true', 'c': '$m1', 'd': '//x', 'e': 'a\nb', 'f': '~x'}
    yield 'unicode separators', {'meta': {'text': 'a b\x85c d\tz'}}
    yield 'floats', {'f': [1e-07, 1e+21, -0.0, 0, 5, 0.04, -0.5, 1.0, 2.5e-300]}
    yield 'one-elem mat', {'ops': [{'op': 'box', 'from': [0, 0, 0], 'to': [1, 1, 1], 'mat': ['stone']}]}
    yield 'empty list', {'e': [], 'eo': {}}
    yield 'mixed mat', {'ops': [{'op': 'box', 'mat': ['1', 2]}]}
    yield 'bool-int list', {'t': [True, 1], 'u': [1, False]}
    yield 'spaced list', {'t': ['a b', 'c']}
    yield 'unknown op', {'ops': [{'op': 'frob', 'q': [1, 2]}]}
    yield 'no-op dict in ops', {'ops': [{'from': [0, 0, 0]}, 5, 'x', [1, 2]]}
    yield 'nested ops in non-op field', {'ops': [{'op': 'box', 'from': [0, 0, 0], 'to': [1, 1, 1],
                                                  'mat': 'stone', 'extra': [{'op': 'sphere', 'at': [0, 0, 0],
                                                                              'r': 1}]}]}
    yield 'two op-list fields', {'ops': [{'op': 'scatter', 'items': [{'op': 'gen', 'type': 'rock'}],
                                          'item': {'op': 'box', 'from': [0, 0, 0], 'to': [1, 1, 1]}}]}
    yield 'empty ops', {'ops': []}
    yield 'empty prefabs', {'prefabs': {}}
    yield 'odd top keys', {'def': [1, 2], 'prefab': {'a': 1}, 'my key': 'v', 'a=b': 1, 'x': {'a=b': 2}}
    yield 'macro repeated', {'ops': [{'op': 'box', 'mat': ['$m1', 'x']} for _ in range(3)]}
    yield 'prefab dict', {'prefabs': {'lamp': [{'op': 'box', 'from': [0, 0, 0], 'to': [0, 0, 0],
                                                'mat': 'glow'}], 'empty': []}}
    yield 'mixed top list', {'ops': [{'op': 'box'}, [1, 2], {'x': 1}]}
    yield 'non-str op name', {'ops': [{'op': 5, 'a': 1}, {'op': None}]}
    yield 'empty dict root', {}
    yield 'nested empty', {'camera': {'target': {}}, 'light': {'tint': [1.05, 0.95, 0.9]}}
    yield 'bare op name then block', {'ops': [{'op': 'repeat', 'count': 2, 'step': [2, 0, 0],
                                                'item': {'op': 'line', 'from': [0, 0, 0], 'to': [0, 2, 0],
                                                         'r': 0, 'mat': 'wood'}}]}
    yield 'quoted op name', {'ops': [{'op': 'my op', 'x': '"q"'}]}
    yield 'hex and dash', {'ops': [{'op': 'wedge', 'dir': '-x', 'mat': '#ffcc66|g'}]}
    # size form (dumper side): exact cases use it, inexact ones keep from/to
    yield 'size form int', {'ops': [{'op': 'box', 'from': [145, 32, 118], 'to': [154, 36, 124],
                                     'mat': ['stone', 'gray']}]}
    yield 'size form negative and zero', {'ops': [{'op': 'box', 'from': [5, 5, 5], 'to': [3, 5, 5], 'mat': 'red'},
                                                  {'op': 'rbox', 'from': [0, 0, 0], 'to': [0, 0, 0], 'mat': 'red'}]}
    yield 'size form decimals', {'ops': [{'op': 'box', 'from': [1.5, 2, 3], 'to': [-0.5, 2.5, 4],
                                          'mat': 'red', 'mirror': 'z'}]}
    yield 'size form inexact float', {'ops': [{'op': 'box', 'from': [0.1, 0, 0], 'to': [0.3, 0, 0], 'mat': 'red'}]}
    yield 'size form negative zero', {'ops': [{'op': 'box', 'from': [0.0, 0, 0], 'to': [-0.0, 0, 0], 'mat': 'red'}]}
    yield 'size form to not triple', {'ops': [{'op': 'box', 'from': [0, 0, 0], 'to': 5, 'mat': 'red'},
                                              {'op': 'box', 'from': [0, 0, 0], 'to': [1, 2], 'mat': 'red'}]}
    yield 'size form extra fields', {'ops': [{'op': 'box', 'from': [0, 0, 0], 'to': [1, 1, 1], 'mat': 'stone',
                                              'glow': 2}]}
    # fx op: positional kind and at (docs/FX.md); tag on any op
    yield 'fx kind at', {'ops': [{'op': 'fx', 'kind': 'emitter', 'at': [10, 14, 20], 'preset': 'smoke', 'tag': 'chimney'}]}
    yield 'fx kind only', {'ops': [{'op': 'fx', 'kind': 'anim', 'target': 'blades', 'rot': [0, 0, 40]}]}
    yield 'fx at keyword only', {'ops': [{'op': 'fx', 'at': [1, 2, 3], 'kind': 'lightning', 'every': 6}]}
    yield 'fx expr and legend', {'ops': [{'op': 'fx', 'kind': 'field', 'at': [25, 2, 25], 'size': [6, 8, 6],
                                          'g': '0.5+0.2*noise(x,y,z+t)', 'steps': 16,
                                          'legend': {'o': '#ffe27a'}, 'grid': '.o.|oOo|.o.'}]}
    yield 'tagged ops', {'ops': [{'op': 'box', 'from': [0, 0, 0], 'to': [1, 1, 1], 'mat': 'wood', 'tag': 'blades'},
                                 {'op': 'group', 'tag': 'g', 'ops': [{'op': 'sphere', 'at': [0, 0, 0], 'r': 1, 'tag': 'x'}]}]}


TEXT_FIXTURES = [
    ('size positive', 'ops [\nbox 145,32,118 ~9,4,6 stone,gray\n]\n',
     {'ops': [{'op': 'box', 'from': [145, 32, 118], 'to': [154, 36, 124], 'mat': ['stone', 'gray']}]}),
    ('size negative', 'ops [\nbox 10,10,10 ~-2,-1,-3 red\n]\n',
     {'ops': [{'op': 'box', 'from': [10, 10, 10], 'to': [8, 9, 7], 'mat': 'red'}]}),
    ('size zero (one voxel)', 'ops [\nbox 4,4,4 ~0,0,0 red\n]\n',
     {'ops': [{'op': 'box', 'from': [4, 4, 4], 'to': [4, 4, 4], 'mat': 'red'}]}),
    ('size decimals', 'ops [\nbox 1.5,2,3 ~-2,0.5,1 red\n]\n',
     {'ops': [{'op': 'box', 'from': [1.5, 2, 3], 'to': [-0.5, 2.5, 4], 'mat': 'red'}]}),
    ('size extra fields', 'ops [\nbox 0,0,0 ~1,1,1 stone glow=2 mirror=z\n]\n',
     {'ops': [{'op': 'box', 'from': [0, 0, 0], 'to': [1, 1, 1], 'mat': 'stone', 'glow': 2, 'mirror': 'z'}]}),
    ('size rbox', 'ops [\nrbox 0,0,0 ~3,3,3 glass\n]\n',
     {'ops': [{'op': 'rbox', 'from': [0, 0, 0], 'to': [3, 3, 3], 'mat': 'glass'}]}),
    ('plain to still works', 'ops [\nbox 0,0,0 5 red\nbox 0,0,0 1,2 red\n]\n',
     {'ops': [{'op': 'box', 'from': [0, 0, 0], 'to': 5, 'mat': 'red'},
              {'op': 'box', 'from': [0, 0, 0], 'to': [1, 2], 'mat': 'red'}]}),
    ('indented equals flat', '  ops [\n\t\tbox 0,0,0 ~1,1,1 stone\n\t]\n',
     {'ops': [{'op': 'box', 'from': [0, 0, 0], 'to': [1, 1, 1], 'mat': 'stone'}]}),
    ('string ~ quoted', 's "~x"\n', {'s': '~x'}),
    ('fx positional', 'ops [\nfx emitter 10,14,20 preset=smoke tag=chimney\nfx anim target=blades rot=0,0,40\n]\n',
     {'ops': [{'op': 'fx', 'kind': 'emitter', 'at': [10, 14, 20], 'preset': 'smoke', 'tag': 'chimney'},
              {'op': 'fx', 'kind': 'anim', 'target': 'blades', 'rot': [0, 0, 40]}]}),
    ('fx quoted expr and json legend', 'ops [\nfx field 25,2,25 size=6,8,6 g="0.5+0.2*noise(x,y,z+t)" legend={"o":"#ffe27a"} grid=".o.|oOo|.o."\n]\n',
     {'ops': [{'op': 'fx', 'kind': 'field', 'at': [25, 2, 25], 'size': [6, 8, 6], 'g': '0.5+0.2*noise(x,y,z+t)',
               'legend': {'o': '#ffe27a'}, 'grid': '.o.|oOo|.o.'}]}),
    ('tag on box', 'ops [\nbox 0,0,0 ~1,1,1 wood tag=blades\n]\n',
     {'ops': [{'op': 'box', 'from': [0, 0, 0], 'to': [1, 1, 1], 'mat': 'wood', 'tag': 'blades'}]}),
]

TEXT_ERRORS = [
    ('size needs from', 'ops [\nbox ~1,1,1 5,5,5 red\n]\n'),
    ('size two components', 'ops [\nbox 0,0,0 ~1,2 red\n]\n'),
    ('size non-number', 'ops [\nbox 0,0,0 ~a,b,c red\n]\n'),
    ('size in k=v field', 'ops [\nbox from=0,0,0 to=~1,1,1 mat=red\n]\n'),
    ('size on non-box op', 'ops [\nsphere ~1,1,1 5 red\n]\n'),
    ('bare tilde value', 's ~1,2,3\n'),
]


def text_checks(fails):
    for label, text, want in TEXT_FIXTURES:
        try:
            got = loads(text)
            errs = []
            if not (strict_eq(got, want) and exact_eq(got, want)):
                errs.append('loads mismatch')
            _, e2 = verify(got, fails, 'text ' + label)
            errs += e2
        except Exception as e:  # report and continue
            errs = ['%s: %s' % (type(e).__name__, e)]
        ok = not errs
        print('%s text %s %s' % ('PASS' if ok else 'FAIL', label, ', '.join(errs)))
        if not ok:
            fails.append('text ' + label)
    for label, text in TEXT_ERRORS:
        try:
            loads(text)
            ok, err = False, 'accepted bad input'
        except ValueError:
            ok, err = True, ''
        print('%s text error %s %s' % ('PASS' if ok else 'FAIL', label, err))
        if not ok:
            fails.append('text error ' + label)


def main():
    fails = []
    files = sorted(glob.glob(os.path.join(ROOT, 'scenes', '**', '*.vxs'), recursive=True))
    print('scene files: %d' % len(files))
    if not files:
        print('FAILURES: no scene files found')
        return 1
    tot = 0
    for p in files:
        with open(p, encoding='utf-8') as f:
            text_in = f.read()
        label = 'scene ' + os.path.relpath(p, ROOT)
        try:
            d = loads(text_in)
            ct, errs = verify(d, fails, label)
            if not errs and not exact_eq(loads(ct), d):
                errs.append('exact mismatch')
            ok = not errs
            err = ', '.join(errs)
        except Exception as e:  # report and continue
            ok, err = False, '%s: %s' % (type(e).__name__, e)
        print('%s %s %s' % ('PASS' if ok else 'FAIL', label, err))
        if not ok:
            fails.append(label)
        nbytes = len(text_in.encode('utf-8'))
        tot += nbytes
        print('    vxs=%7d B (~%6d tok)' % (nbytes, nbytes / 3.5))
    print('TOTAL vxs=%d B (~%d tok) over %d files' % (tot, tot / 3.5, len(files)))
    for label, obj in fixtures():
        check('fixture ' + label, obj, fails)
    text_checks(fails)
    print('FAILURES: %d' % len(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
