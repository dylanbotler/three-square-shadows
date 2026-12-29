"""python solve/biro.py : checks the 37-cube block Michael Biro posted in 2012
(mathoverflow.net/questions/103882) and looks for it among my ten. Standard library only."""
import json
from itertools import permutations, product
from pathlib import Path

LAYERS = """
10000 11000 00100 00011 00001
01000 01000 11111 00010 00010
00100 00111 00100 11100 00100
00011 00010 00100 01000 11000
00001 00010 00100 01000 10000
"""
MOVES = list(product(permutations(range(3)), product((0, 1), repeat=3)))


def act(move, c):
    order, flips = move
    return tuple(4 - c[a] if f else c[a] for a, f in zip(order, flips))


def moved(move, block):
    return tuple(sorted(act(move, c) for c in block))


def same(block):
    return min(moved(m, block) for m in MOVES)


def pieces(block):
    left, n = set(block), 0
    while left:
        n += 1
        todo = [left.pop()]
        while todo:
            c = todo.pop()
            for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                for s in (1, -1):
                    e = tuple(a + s * b for a, b in zip(c, d))
                    if e in left:
                        left.remove(e)
                        todo.append(e)
    return n


rows = [line.split() for line in LAYERS.split("\n") if line]
biro = [(x, y, z) for z in range(5) for y in range(5) for x in range(5) if rows[z][y][x] == "1"]
mine = json.load(open(Path(__file__).parent / "quarter-5.json"))
print("cubes", len(biro), "pieces", pieces(biro))
print("shadows", [len({c[:a] + c[a + 1:] for c in biro}) for a in range(3)])
print("moves that keep it the same", sum(moved(m, biro) == moved(MOVES[0], biro) for m in MOVES))
print("same as my block", [k for k, b in enumerate(mine, 1) if same(b) == same(biro)])
