"""Fewest-cube blocks with three full square shadows, in one piece, with a given symmetry.
python lace.py N [seconds]"""
import sys, json
from itertools import product
from ortools.sat.python import cp_model
from groups import classes, name, act
def near(c, n):
    for i in range(3):
        for d in (1, -1):
            e = list(c); e[i] += d
            if 0 <= e[i] < n: yield tuple(e)
def check(S, n, G=()):
    S = set(S); assert S
    seen = {next(iter(S))}; todo = list(seen)
    while todo:
        for e in near(todo.pop(), n):
            if e in S and e not in seen: seen.add(e); todo.append(e)
    return (len(seen) == len(S) and len(S) == 3 * n * n // 2
            and all(len({c[:i] + c[i+1:] for c in S}) == n * n for i in range(3))
            and all({act(g, c, n) for c in S} == S for g in G))
def solve(n, G, seconds=120, seed=0, workers=12, extra=None):
    cells = list(product(range(n), repeat=3))
    rep = {c: min(act(g, c, n) for g in G) for c in cells}
    m = cp_model.CpModel()
    v = {r: m.new_bool_var(str(r)) for r in set(rep.values())}
    on = {c: v[rep[c]] for c in cells}
    done = set()
    for c in cells:
        for i in range(3):
            line = [c[:i] + (k,) + c[i+1:] for k in range(n)]
            if line[0] in done and (line[0], i) in done: continue
            done |= {line[0], (line[0], i)}
            m.add_bool_or([on[q] for q in line])
            if n % 2:  # at the floor there is no slack, so every line is exactly one run
                for a in range(n):
                    for b in range(a + 2, n):
                        for k in range(a + 1, b): m.add_bool_or([~on[line[a]], ~on[line[b]], on[line[k]]])
    if n % 2:  # and no loops, so no 2x2 squares
        for c in cells:
            for i, j in ((0, 1), (0, 2), (1, 2)):
                q = []
                for a, b in product((0, 1), repeat=2):
                    e = list(c); e[i] += a; e[j] += b; q.append(tuple(e))
                if all(max(e) < n for e in q): m.add_bool_or([~on[e] for e in q])
    m.add(sum(on.values()) == 3 * n * n // 2)
    # One piece: exactly one root; every other cube hangs from a neighbour nearer the root.
    size = 3 * n * n // 2
    if n % 2:
        # A symmetric tree has a middle: a cube nothing moves, or two touching cubes that swap.
        # So connect the orbits up instead of the cubes.
        orbit = {}
        for c in cells: orbit.setdefault(rep[c], []).append(c)
        nodes = list(orbit)
        def ok(o): return len(o) == 1 or (len(o) == 2 and o[1] in near(o[0], n))
        roots = {r for r in nodes if ok(orbit[r])}
        links = {r: {rep[e] for e in near(r, n)} - {r} for r in nodes}
    else:
        nodes, roots, links = cells, set(cells), {c: set(near(c, n)) for c in cells}
    if not roots: return "none", None
    root = {r: m.new_bool_var("") for r in roots}
    m.add_exactly_one(root.values())
    far = {r: m.new_int_var(0, size, "") for r in nodes}
    for r in nodes:
        h = [root[r]] if r in roots else []
        if r in roots:
            m.add_implication(root[r], on[r]); m.add(far[r] == 0).only_enforce_if(root[r])
        for e in links[r]:
            a = m.new_bool_var(""); h.append(a); m.add_implication(a, on[e])
            m.add(far[r] >= far[e] + 1).only_enforce_if(a)
        m.add(sum(h) == on[r])
    if extra: extra(m, on)
    s = cp_model.CpSolver()
    s.parameters.num_workers = workers; s.parameters.max_time_in_seconds = seconds; s.parameters.random_seed = seed
    st = s.solve(m)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        S = [c for c in cells if s.value(on[c])]
        assert check(S, n, G)
        return "yes", S
    return ("none" if st == cp_model.INFEASIBLE else "unknown"), None
if __name__ == "__main__":
    n = int(sys.argv[1]); sec = float(sys.argv[2]) if len(sys.argv) > 2 else 120
    out = []
    for G in classes():
        r, S = solve(n, G, sec)
        print(n, r, name(G), flush=True); out.append(dict(n=n, group=name(G), answer=r, cubes=S))
    json.dump(out, open(f"found-{n}.json", "w"))
