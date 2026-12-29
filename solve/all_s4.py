"""Every fewest-cube block of size N with the quarter-turn-and-flip symmetry, up to turning and mirroring."""
import sys, json, time
from groups import *; import lace
n=int(sys.argv[1]); cap=int(sys.argv[2])
G=next(g for g in classes() if name(g)=="order 4: 1x half turn, face, 2x quarter turn+flip")
seen=set(); found=[]
def block(m,on):
    for S in seen: m.add_bool_or([~on[c] for c in S])
while len(found)<cap:
    t=time.time(); r,S=lace.solve(n,G,3000,workers=6,extra=block)
    if not S: print(r); break
    copies={frozenset(act(g,c,n) for c in S) for g in MOVES}
    seen|={T for T in copies if all(frozenset(act(g,c,n) for c in T)==T for g in G)}
    found.append(sorted(S)); print(len(found),"different, symmetries",48//len(copies),round(time.time()-t,1),flush=True)
json.dump(found,open(f"quarter-{n}.json","w"))
