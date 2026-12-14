#!/usr/bin/env python3
"""pimc_table.py -> out/pimc.md, out/pimc.json : exact exploitability of open-hand search (PIMC, PIMC-B), all seats using it.
W16 and W20: tables of the original solver over all upcards (out/orig_<deck>_<b>_roots.json, per upcard class).
W24 (and others solved per root): out/<deck>_r<root>_<b>_eval.json; deck total = NR x suited root + Wizard root + Jester root.
Conditional = given the upcard class."""
import json, os
res = {}
def add(deck, b, cls, w, v, gain):
    res.setdefault(deck, {}).setdefault(b, {})[cls] = dict(prob=w, value=v, gain=gain, nashconv=sum(gain))
for deck, NS, NR, NW, NJ in (('w16', 3, 4, 2, 2), ('w20', 4, 4, 2, 2)):
    NSU = NS * NR
    for b in ('pimc', 'pimcb'):
        fn = 'out/orig_%s_%s_roots.json' % (deck, b)
        if not os.path.exists(fn): continue
        j = json.load(open(fn)); us = sorted(set(r['u'] for r in j['roots']))
        per = {u: sorted([r for r in j['roots'] if r['u'] == u], key=lambda r: r['seat']) for u in us}
        su = [u for u in us if u < NSU]
        assert all(max(abs(per[u][p]['v'] - per[su[0]][p]['v']) + abs(per[u][p]['br'] - per[su[0]][p]['br']) for p in range(3)) < 1e-6 for u in su), 'suited roots differ'
        for cls, u, m in (('suited', su[0], NR), ('wizard', NSU, 1), ('jester', NSU + NW, 1)):
            add(deck, b, cls, m * per[u][0]['w'], [r['v'] for r in per[u]], [r['br'] - r['v'] for r in per[u]])
        add(deck, b, 'total', 1.0, j['value'], j['br_gain'])
for deck, NS, NR, NW, NJ in (('w24', 4, 5, 2, 2), ('w28', 4, 6, 2, 2), ('d24', 4, 4, 4, 4)):
    for b in ('pimc', 'pimcb'):
        got = {}
        for cls, rid, m in (('suited', 0, NR), ('wizard', NR, 1), ('jester', NR + 1, 1)):
            fn = 'out/%s_r%d_%s_eval.json' % (deck, rid, b)
            if not os.path.exists(fn) or os.path.getsize(fn) == 0: continue
            j = json.load(open(fn)); w = j['root_weight']; got[cls] = (j, m)
            add(deck, b, cls, m * w, [x / w for x in j['value']], [x / w for x in j['br_gain']])
        if len(got) == 3:
            add(deck, b, 'total', 1.0, [sum(m * j['value'][p] for j, m in got.values()) for p in range(3)], [sum(m * j['br_gain'][p] for j, m in got.values()) for p in range(3)])
json.dump(res, open('out/pimc.json', 'w'), indent=1)
L = ['| deck | strategy | scope | probability | NashConv | best-response gain seat 1 / 2 / 3 | own value seat 1 / 2 / 3 |', '|---|---|---|---|---|---|---|']
for deck in res:
    for b in ('pimc', 'pimcb'):
        for cls in ('total', 'suited', 'wizard', 'jester'):
            if b in res[deck] and cls in res[deck][b]:
                x = res[deck][b][cls]
                L.append('| %s | %s | %s | %.4f | %.4f | %.3f / %.3f / %.3f | %.3f / %.3f / %.3f |' % (deck.upper(), 'PIMC' if b == 'pimc' else 'PIMC-B', 'whole game' if cls == 'total' else cls + ' upcard (conditional)', x['prob'], x['nashconv'], *x['gain'], *x['value']))
open('out/pimc.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
