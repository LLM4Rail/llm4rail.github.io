"""Rebuild a lower bound from the original icir97_potential MPS. Run from the instance directory."""
import gurobipy as gp
from collections import Counter

if not __debug__:
    raise RuntimeError("Enable assertions")
src = gp.read("model.mps.gz")
assert src.ModelSense == 1 and src.ObjCon == 0 and src.NumConstrs == 3314
values = {}
with open("llm/best.sol") as f:
    for line in f:
        if not line.startswith("#"):
            name, val = line.split()
            assert name not in values
            values[name] = int(val)
cols = {v.VarName: v for v in src.getVars()}
assert values.keys() == cols.keys()
assert all(v.LB <= values[k] <= v.UB for k, v in cols.items())
arcs = []
cost = Counter()
forest = set()
components = {k: {k} for k,v in cols.items() if v.VType == 'C'}
for i in range(1,3315,2):
    a,b = (src.getConstrByName("c"+str(j)) for j in (i,i+1))
    def terms(c):
        row = src.getRow(c)
        assert row.size() == 3
        return {row.getCoeff(j): row.getVar(j).VarName for j in range(3)}
    row = terms(a)
    assert row == terms(b) and set(row) == {-1,1,60} and a.Sense == '>' and b.Sense == '<'
    u,v,k = row[-1],row[1],row[60]
    assert u in components and v in components and cols[k].VType in ('I','B')
    assert cols[k].Obj in (0,60)
    w = int(cols[k].Obj/60)
    t = values[v]-values[u]+60*values[k]
    assert a.RHS <= t <= b.RHS
    arcs.append((b.RHS-a.RHS,k,u,v,a.RHS,b.RHS,w,t))
    for c,name in row.items():
        cost[name] += c*w
assert all(cost[k] == v.Obj for k,v in cols.items())
base = sum(lo*w for _,_,_,_,lo,hi,w,t in arcs)
primal = sum(w*t for *_,w,t in arcs)
print("Feasible objective", primal, "base",base)
# Each component can lift its phases along any spanning tree. Non-tree edges
# absorb arbitrary whole periods. Keep continuous root offsets, including +30.
for width,k,u,v,*_,w,t in sorted(arcs):
    if (w or width == 0) and components[u] != components[v]:
        forest.add(k)
        group = components[u] | components[v]
        for j in group:
            components[j] = group
roots = ['v0161120','v0160115','v0221109']
keep = set().union(*(components[r] for r in roots))
m = gp.Model()
d = m.addVars(sorted(keep),lb=-gp.GRB.INFINITY)
for r in roots:
    d[r].LB, d[r].UB = -30, 30
d[roots[0]].LB = d[roots[0]].UB = 0
obj = gp.LinExpr()
for _,k,u,v,lo,hi,w,t in arcs:
    if u in keep and v in keep:
        expr = t+d[v]-d[u]
        if k not in forest:
            expr += 60*m.addVar(lb=-gp.GRB.INFINITY,vtype='I')
        m.addConstr(expr >= lo)
        m.addConstr(expr <= hi)
        obj += w*(expr-lo)
m.setObjective(obj)
m.update()
for x in m.getVars():
    x.Start = 0
m.Params.Threads = 4
m.Params.MIPGap = m.Params.MIPGapAbs = 0
m.Params.IntFeasTol = m.Params.FeasibilityTol = 1e-9
m.Params.TimeLimit = 240
m.Params.MIPFocus = 2
m.Params.SoftMemLimit = 8
m.optimize()
assert m.Status == gp.GRB.OPTIMAL and abs(base+m.ObjBoundC-primal)<1e-6
print("Independent numerical lower bound",base+m.ObjBoundC)
