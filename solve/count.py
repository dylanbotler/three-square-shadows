"""Count the 5x5x5 ones again by trying everything, with no solver. Standard library only.
Each upright line through the block meets it in one run (see the README), and one quarter
of the lines decides the rest, so there are 15^6 x 3 blocks to try."""
import json
from itertools import product
from groups import MOVES, act
N = 5
G = [((0,1,2),(1,1,1)), ((1,0,2),(1,-1,-1)), ((0,1,2),(-1,-1,1)), ((1,0,2),(-1,1,-1))]
assert all(act(g, (2,2,2), N) == (2,2,2) for g in G)
runs = [range(a, b) for a in range(N) for b in range(a + 1, N + 1)]
lines, seen = [], set()
for x, y in product(range(N), repeat=2):
    if (x, y) in seen: continue
    seen |= {act(g, (x, y, 0), N)[:2] for g in G}; lines.append((x, y))
lines.sort(key=lambda l: (l != (2, 2), l))
choices = []
for l in lines:
    c = []
    for r in runs:
        S = frozenset(act(g, l + (z,), N) for g in G for z in r)
        if l != (2, 2) or len(S) == len(r): c.append(S)
    choices.append(c)
print("ways", [len(c) for c in choices])
full = [{act(g, l + (0,), N)[:2] for g in G} for l in lines]
def one_piece(S):
    todo = [next(iter(S))]; got = set(todo)
    while todo:
        x, y, z = todo.pop()
        for q in ((x+1,y,z),(x-1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z+1),(x,y,z-1)):
            if q in S and q not in got: got.add(q); todo.append(q)
    return len(got) == len(S)
tried = 0; found = []
def go(i, S):
    global tried
    if len(S) > 37: return
    if i == len(lines):
        tried += 1
        if len(S) == 37 and len({c[1:] for c in S}) == 25 and len({(c[0], c[2]) for c in S}) == 25 and one_piece(S): found.append(S)
        return
    if len(S) + sum(map(len, full[i:])) > 37: return
    for c in choices[i]: go(i + 1, S | c)
go(0, frozenset())
different = {min(tuple(sorted(act(g, c, N) for c in S)) for g in MOVES) for S in found}
theirs = {min(tuple(sorted(act(g, tuple(c), N) for c in S)) for g in MOVES) for S in json.load(open("quarter-5.json"))}
print("tried", tried, "found", len(found), "different", len(different), "same as the solver's:", different == theirs)
