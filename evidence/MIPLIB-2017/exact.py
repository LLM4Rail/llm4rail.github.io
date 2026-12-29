"""Exact checks for the two no-start solutions and the integer recovery of mzzv11."""
import gzip
from collections import defaultdict
from decimal import Decimal, getcontext
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Enable assertions")
getcontext().prec = 80
folder = Path(sys.argv[1])
recover = folder.name == "mzzv11"
values = {}
solution = gzip.open(folder / "solver.sol.gz", "rt").read() if recover else (folder / "llm/best.sol").read_text()
for line in solution.splitlines():
    if line.startswith('#') or not line.strip():
        continue
    k, val = line.split()
    assert k not in values
    v = Decimal(val)
    assert abs(v-round(v)) <= (Decimal("1e-6") if recover else 0)
    values[k] = round(v)

sense, activity, rhs, upper = {}, defaultdict(int), defaultdict(int), {}
cols = set()
lower = {}
integer = False
sections = []
with gzip.open(folder / "model.mps.gz", "rt") as f:
    for line in f:
        p = line.split()
        if not p:
            continue
        if not line.startswith(" "):
            section = p[0]
            sections.append(section)
        elif section == "ROWS":
            kind, row = p
            assert row not in sense
            sense[row] = kind
        elif section == "BOUNDS":
            kind, _, k, val = p
            assert kind in ("UP","LO")
            bounds = upper if kind == "UP" else lower
            assert k not in bounds
            bounds[k] = int(val)
        elif section in ("COLUMNS","RHS"):
            k = p[0]
            if p[1] == "'MARKER'":
                assert p[2] == ("'INTEND'" if integer else "'INTORG'")
                integer = not integer
                continue
            assert len(p) in (3,5)
            if section == "COLUMNS":
                assert integer or (folder.name == "icir97_potential" and k.startswith("v"))
                cols.add(k)
            for row,val in zip(p[1::2],p[2::2]):
                assert row in sense
                if section == "RHS":
                    rhs[row] += Decimal(val)
                elif values.get(k,0):
                    activity[row] += Decimal(val)*values[k]
        else:
            raise ValueError(line)
assert sections == ["NAME","ROWS","COLUMNS","RHS","BOUNDS","ENDATA"]
assert not integer and values.keys() <= cols == upper.keys()
assert all(lower.get(k,0) <= values.get(k,0) <= upper[k] for k in cols)
for row, kind in sense.items():
    delta = activity[row]-rhs[row]
    assert {"G":delta>=0,"L":delta<=0,"E":delta==0,"N":row=="obj"}[kind], row
print(folder.name,len(cols),len(sense)-1,"feasible",activity["obj"]-rhs["obj"])
