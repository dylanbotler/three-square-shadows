"""python make/check.py : reads the STL files back and checks them. Standard library only."""
import struct
from collections import Counter
from pathlib import Path

for n in range(1, 11):
    data = (Path(__file__).parent.parent / f"docs/stl/block-{n}.stl").read_bytes()
    count = struct.unpack("<I", data[80:84])[0]
    assert len(data) == 84 + 50 * count
    edges, volume, points = Counter(), 0, set()
    for i in range(count):
        v = struct.unpack("<9f", data[84 + 50 * i + 12:84 + 50 * i + 48])
        a, b, c = (tuple(round(x, 3) for x in v[j:j + 3]) for j in (0, 3, 6))
        points |= {a, b, c}
        edges.update([(a, b), (b, c), (c, a)])
        volume += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                   + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
    closed = all(k == 1 and edges[(b, a)] == 1 for (a, b), k in edges.items())
    size = [round(max(p[i] for p in points) - min(p[i] for p in points), 2) for i in range(3)]
    print(n, "closed", closed, "size", size, "cm3", round(volume / 1000, 1))
