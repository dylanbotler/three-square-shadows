"""The 33 kinds of symmetry a set of cubes in a cube can have: subgroups of the 48 moves, up to turning."""
from itertools import permutations, product
MOVES = [(p, s) for p in permutations(range(3)) for s in product((1, -1), repeat=3)]
def act(g, c, n):
    p, s = g
    return tuple(c[p[i]] if s[i] == 1 else n - 1 - c[p[i]] for i in range(3))
def mul(a, b):  # a after b
    return (tuple(b[0][a[0][i]] for i in range(3)), tuple(a[1][i] * b[1][a[0][i]] for i in range(3)))
ID = ((0, 1, 2), (1, 1, 1))
def span(gens):
    g = {ID} | set(gens)
    while True:
        h = g | {mul(a, b) for a in g for b in g}
        if h == g: return frozenset(g)
        g = h
def det(g):
    p, s = g
    sign = 1 if p in ((0, 1, 2), (1, 2, 0), (2, 0, 1)) else -1
    return sign * s[0] * s[1] * s[2]
def trace(g): return sum(g[1][i] for i in range(3) if g[0][i] == i)
KIND = {(1, 3): "still", (1, 0): "third turn", (1, 1): "quarter turn", (-1, -3): "through centre",
        (-1, 0): "sixth turn+flip", (-1, -1): "quarter turn+flip"}
def kind(g):
    d, t = det(g), trace(g)
    if (d, t) in KIND: return KIND[d, t]
    straight = g[0] == (0, 1, 2)
    return ("half turn, " if d == 1 else "mirror, ") + ("face" if straight else "edge")
def inverse(g): return next(h for h in MOVES if mul(g, h) == ID)
def classes():
    subs = {span([])}
    while True:
        more = subs | {span(list(s) + [g]) for s in subs for g in MOVES}
        if more == subs: break
        subs = more
    out, seen = [], set()
    for s in sorted(subs, key=lambda s: (len(s), sorted(s))):
        if s in seen: continue
        for m in MOVES: seen.add(frozenset(mul(mul(m, g), inverse(m)) for g in s))
        out.append(s)
    return out
def name(s):
    from collections import Counter
    c = Counter(kind(g) for g in s if g != ID)
    return f"order {len(s)}: " + (", ".join(f"{v}x {k}" for k, v in sorted(c.items())) or "none")
if __name__ == "__main__":
    c = classes(); print(len(c))
    for s in c: print(name(s))
