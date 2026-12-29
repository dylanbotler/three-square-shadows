"""python make/stl.py : turns solve/quarter-5.json into docs/stl/*.stl (millimetres). Standard library only.
Cubes sit 12 mm apart but are 12.6 mm wide, so where two would only share an edge they weld
by a hair. Without that the edges have no thickness and slicers complain."""
import json, struct, sys
from itertools import product
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "solve"))
STEP, OVER = 12.0, 0.3
def mesh(S, step=STEP, over=OVER):
    n = 1 + max(max(c) for c in S)
    # Each axis is cut at i-over and i+over, giving slots 0..2n: odd slots are cube middles, even ones overlaps.
    cut = [s for i in range(n + 1) for s in (i * step - over, i * step + over)]
    solid = {tuple(2 * a + d for a, d in zip(c, o)) for c in S for o in product(range(3), repeat=3)}
    quads = []
    for c in solid:
        for i in range(3):
            for d in (0, 1):
                e = list(c); e[i] += 2 * d - 1
                if tuple(e) in solid: continue
                j, k = (i + 1) % 3, (i + 2) % 3
                q = []
                for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    v = list(c); v[i] += d; v[j] += a; v[k] += b; q.append(tuple(v))
                quads.append((q if d else q[::-1], i, 2 * d - 1))
    edges = Counter((q[t], q[(t + 1) % 4]) for q, _, _ in quads for t in range(4))
    assert all(v == 1 and edges[b, a] == 1 for (a, b), v in edges.items()), "not watertight"
    at = lambda v: tuple(cut[x] + over for x in v)
    tris = []
    for q, i, s in quads:
        nrm = [0.0] * 3; nrm[i] = float(s); p = [at(v) for v in q]
        tris += [(nrm, p[0], p[1], p[2]), (nrm, p[0], p[2], p[3])]
    vol = sum(a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0]) + a[2]*(b[0]*c[1]-b[1]*c[0]) for _, a, b, c in tris) / 6
    return tris, vol
if __name__ == "__main__":
    root = Path(__file__).parent.parent
    blocks = json.load(open(root / "solve/quarter-5.json"))
    for k, S in enumerate(blocks, 1):
        tris, vol = mesh(S)
        with open(root / f"docs/stl/block-{k}.stl", "wb") as f:
            f.write((b"block %d by Dylan Botler, millimetres" % k).ljust(80))
            f.write(struct.pack("<I", len(tris)))
            for n, a, b, c in tris: f.write(struct.pack("<12fH", *n, *a, *b, *c, 0))
        hi = [max(p[i] for t in tris for p in t[1:]) for i in range(3)]
        print(k, len(tris), "triangles", hi, "mm", round(vol / 1000, 1), "ml")
