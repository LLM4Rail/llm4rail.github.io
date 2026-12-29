"""Self-contained rail03 primal and optimality certificate verifier. Python stdlib only.
Run normally (assertions required) from rail03/llm/. No solver, numpy, or cached matrix.
Proof inputs: ../model.mps.gz, best.sol, validation/{reductions,cert_proof}.json.gz.
"""
import sys,os,hashlib,json,gzip,time
from collections import Counter,deque
from decimal import Decimal,getcontext
from bisect import bisect_right
from pathlib import Path
if not __debug__:raise RuntimeError('Assertions required')
getcontext().prec=60
start=time.monotonic()
def note(*x):print('%.2fs'%(time.monotonic()-start),*x,flush=True)
def ids(z):
 assert z>=0
 while z:
  t=z&-z;yield t.bit_length()-1;z-=t
N=758775;R=253905;F=187092;P=78545
def number(name,c,n):
 i=int(name[1:]);assert 1<=i<=n and name==c+str(i);return i
sol=set();listed=set()
for line in open('best.sol'):
 if line.startswith('#') or not line.strip():continue
 a,b=line.split();x=number(a,'x',N)
 assert b in ('0','1') and x not in listed
 listed.add(x)
 if b=='1':sol.add(x)
tail=[0]*(N+1);head=tail.copy();profit=[0]*(P+1);active=[0]*(R+1)
typ=['']*(R+1);rhs=[0]*(R+1);extras=[[]for _ in range(R-F+1)]
bounds=set();cols=set();integers=False;mark=0;nz=0
hasher=hashlib.sha256();sections=[]
for line in gzip.open('../model.mps.gz','rb'):
 hasher.update(line)
 line=line.decode('ascii');p=line.split()
 if not p:continue
 if line[0]!=' ':
  part=p[0];sections.append(part)
  assert part=='NAME' and p==['NAME','rail03'] or p==[part]
  continue
 if part=='ROWS':
  kind,name=p
  if kind=='N':assert name=='obj';continue
  r=number(name,'c',R);assert not typ[r] and kind in ('E','L');typ[r]=kind
 elif part=='COLUMNS':
  name,rstr,v=p
  if rstr=="'MARKER'":
   assert v==("'INTEND'" if integers else "'INTORG'");integers=not integers;mark+=1;continue
  x=number(name,'x',N);assert integers;cols.add(x)
  if rstr=='obj':
   assert x<=P
   w=-Decimal(v)*10**21
   assert w==int(w);profit[x]+=int(w);continue
  r=number(rstr,'c',R);q=int(v);nz+=1
  if x in sol:active[r]+=q
  if r<=F:
   assert q in (-1,1)
   arr=tail if q>0 else head
   assert arr[x]==0;arr[x]=r
  else:extras[r-F].append((x,q))
 elif part=='RHS':
  name,row,v=p;r=number(row,'c',R);assert name=='rhs' and v=='1' and not rhs[r];rhs[r]=1
 elif part=='BOUNDS':
  kind,name,col,v=p;x=number(col,'x',N)
  assert kind=='UP' and name=='bnd' and v=='1' and x not in bounds;bounds.add(x)
 else:raise ValueError(part)
assert sections==['NAME','ROWS','COLUMNS','RHS','BOUNDS','ENDATA']
assert hasher.hexdigest()=='ecc8dbdbbbbe38f6a9d8189cd6861b83e92058bdfebf70c85254d9cd992e3060'
assert len(cols)==len(bounds)==N and mark==2 and not integers and nz==1728451
assert all(typ[1:]) and all(tail[1:])
del cols,bounds
viol=[abs(active[r]-rhs[r]) if typ[r]=='E' else max(0,active[r]-rhs[r]) for r in range(1,R+1)]
assert max(viol)==0
primal=sum(profit[x] for x in sol if x<=P)
note('Exact primal',-Decimal(primal)/10**21,'ones',len(sol),'violations',max(viol))
# Every component is a unit acyclic flow. Every used primary component
# therefore selects exactly one source-to-exit path.
sources=[r for r in range(1,F+1) if rhs[r]]
assert len(sources)==282 and sources[0]==1 and sources[255]==61370
assert [g for g,r in enumerate(sources) if typ[r]=='L']==list(range(63,255))
assert all(typ[r]=='E' or rhs[r] for r in range(1,F+1))
group=[bisect_right(sources,r)-1 for r in range(F+1)]
out=[[]for _ in group];degree=[0]*(F+1)
for x in range(1,N+1):
 r=tail[x];t=head[x]
 assert (group[r]<255)==(x<=P)
 assert not t or group[r]==group[t]
 out[r].append(x);degree[t]+=1
assert [r for r in range(1,F+1)if degree[r]==0]==sources
order=[[] for _ in sources];queue=deque(reversed(sources))
while queue:
 r=queue.popleft();order[group[r]].append(r)
 for x in out[r]:
  t=head[x];degree[t]-=1
  if t and not degree[t]:queue.append(t)
assert sum(map(len,order))==F
link={}
for r in range(F+1,249941):
 assert typ[r]=='E' and not rhs[r]
 (x,q),(y,t)=sorted(extras[r-F])
 assert x<=P<y and q==1 and t==-1 and x not in link and y not in link
 link[x]=y;link[y]=x
local={}
for r in range(249941,249971):
 assert typ[r]=='L' and not rhs[r]
 assert all(x<=P for x,q in extras[r-F]) and len({group[tail[x]]for x,q in extras[r-F]})==1
 for x,q in extras[r-F]:local.setdefault(x,[]).append((r,q))
def walk(r,path):
 if not r:
  total=Counter()
  for x in path:
   for a,b in local.get(x,()):total[a]+=b
  if all(t<=0 for t in total.values()):yield path
 else:
  for x in out[r]:yield from walk(head[x],path+(x,))
masks=[0]*255;owners=[];dollars=[];member=[0]*(P+1);paths=[]
for g,r in enumerate(sources[:255]):
 for path in walk(r,()):
  h=len(paths);paths.append(path);owners.append(g);masks[g]|=1<<h
  dollars.append(sum(profit[x]for x in path))
  for x in path:member[x]|=1<<h
n=len(paths);assert n==17461
full=(1<<n)-1;conflict=[0]*(P+1)
for r in range(249971,R+1):
 assert typ[r]=='L' and rhs[r]==1
 together=0
 for x,q in extras[r-F]:
  assert x<=P and q==1 and not member[x]&together
  together|=member[x]
 for x,q in extras[r-F]:conflict[x]|=together
note('Primary paths',n,'coupled arcs',len(link)//2)
# In any secondary path, two visited link arcs are ordered. If the end
# of the earlier arc cannot reach the start of the later one, they conflict.
# Otherwise a route with no direct unmarked connection must use a first
# intermediate link, reachable without any other link, from which the
# later one can be reached. Only this necessary implication is used.
implication={};reach=[0]*(F+1);direct=reach.copy()
for g in range(255,282):
 arcs=[x for r in order[g] for x in out[r] if x in link]
 pos={x:h for h,x in enumerate(arcs)}
 for r in reversed(order[g]):
  for x in out[r]:
   v=head[x];reach[r]|=reach[v]
   if x in link:
    direct[r]|=1<<pos[x];reach[r]|=1<<pos[x]
   else:direct[r]|=direct[v]
 for h,x in enumerate(arcs):
  r=head[x];a=link[x]
  later=(1<<len(arcs))-(2<<h)
  assert not (reach[r]&~later)
  for j in ids(later&~reach[r]):
   b=link[arcs[j]]
   assert not member[a]&member[b]
   conflict[a]|=member[b];conflict[b]|=member[a]
  for j in ids(reach[r]&~direct[r]):
   b=link[arcs[j]]
   assert not member[a]&member[b]
   if group[tail[a]]==group[tail[b]]:continue
   via=0
   for k in ids(direct[r]&((1<<j)-1)):
    if reach[head[arcs[k]]]&(1<<j):via|=member[link[arcs[k]]]
   if via:implication[a,b]=via
   else:conflict[a]|=member[b];conflict[b]|=member[a]
note('Conditional transitions',len(implication))
adj=[]
for h,path in enumerate(paths):
 z=masks[owners[h]]
 for x in path:z|=conflict[x]
 adj.append(z)
del reach,direct,conflict
# Each trace step is justified against the still available choices.
# A replacement may not remove a necessary witness, introduce an
# unsatisfied antecedent, introduce a new conflict, or lower profit.
trace=json.load(gzip.open('validation/reductions.json.gz'));live=full;actions=Counter()
for kind,*info in trace['trace']:
 if kind=='forced':
  g,removed=info;assert 0<=g<63
  for h in removed:
   assert owners[h]!=g and live>>h&1 and not (masks[g]&live&~adj[h])
   live-=1<<h;actions[kind]+=1
 elif kind=='edge':
  p,q,a,b=info;via=implication[a,b]
  assert member[a]>>p&1 and member[b]>>q&1 and p!=q
  assert (live>>p)&(live>>q)&1
  assert not via&live&(~(adj[p]|adj[q])|(1<<p)|(1<<q))
  adj[p]|=1<<q;adj[q]|=1<<p;actions[kind]+=1
 elif kind=='replace':
  guard=[0]*n;essential=0
  for (a,b),via in implication.items():
   for p in ids(member[a]&live):
    for q in ids(member[b]&live&~adj[p]):
     pair=(1<<p)|(1<<q)
     if pair&via:continue
     guard[p]|=1<<q;guard[q]|=1<<p
     essential|=via&live&~(adj[p]|adj[q])
  for p,q in info[0]:
   assert (live>>p)&(live>>q)&1 and p!=q and owners[p]==owners[q]
   assert dollars[q]>=dollars[p] and not (essential>>p)&1
   assert not (adj[q]|guard[q])&live&~adj[p]
   live-=1<<p;actions[kind]+=1
 else:raise ValueError(kind)
note('Verified reductions',actions,'surviving paths',live.bit_count())
# Close conflicts under the fact that each mandatory train needs a path.
while True:
 added=0
 for m in masks[:63]:
  mandatory=m&live;assert mandatory
  affected=0
  for h in ids(mandatory):affected|=adj[h]
  for h in ids(affected&live&~m):
   others=live&~m&~adj[h]
   for k in ids(mandatory&~adj[h]):others&=adj[k]
   if others:
    adj[h]|=others;added+=others.bit_count()
    for k in ids(others):adj[k]|=1<<h
 actions['closure']+=added
 if not added:break
# Optional train cancellation is an explicit zero-profit choice.
for g in range(255):
 h=n+g;adj.append(masks[g]|(1<<h));owners.append(g);dollars.append(0)
 if g>=63:
  for j in ids(masks[g]&live):adj[j]|=1<<h
  masks[g]|=1<<h;live|=1<<h
rows=[]
for a,b in trace['conditional']:
 rows.append((list(ids(member[a]&live))+list(ids(member[b]&live)),list(ids(implication[a,b]&live))))
proof=json.load(gzip.open('validation/cert_proof.json.gz'))
for clique in proof['cliques']:
 m=sum(1<<h for h in clique)
 assert len(clique)==len(set(clique)) and m&live==m
 assert all(m&~adj[h]==0 for h in clique)
 rows.append((clique,()))
note('Checked clique and conditional inequalities',len(rows),'inferred edges',actions['closure'])
# Exact integer profits. Any possible total difference in Z is smaller
# than a unit of W, so lexicographic and original objectives agree.
B=10**15;W=[(9*t+B//2)//B for t in dollars];Z=[9*t-B*w for t,w in zip(dollars,W)]
assert 510*max(map(abs,Z))<B
target=proof['target'];assert all(type(x)==int for x in target)
assert target[0]*B+target[1]==9*primal
scale=10**6;stats=Counter();leaves=[]
def verify(t,domain,phase=0,equal=frozenset()):
 stats['nodes']+=1;op=t[0];stats[op]+=1
 if op=='empty':
  assert any(not m&domain for m in masks);return
 assert all(m&domain for m in masks)
 if op=='split':
  h=t[1];assert domain>>h&1
  verify(t[2],(domain&~adj[h])|(1<<h),phase,equal)
  verify(t[3],domain-(1<<h),phase,equal);return
 # For any signed combination of known equations and nonnegative
 # combination of <= rows, move all coefficients into the profits.
 # Maximizing the adjusted profits separately per train gives a bound.
 prices=dict(t[1]);assert len(prices)==len(t[1])
 upper=0;profits=[v*scale for v in (W,Z)[phase]]
 for j,price in prices.items():
  assert type(price)==int and 0<=j<len(rows) and (j in equal or price>=0)
  upper+=price
  for h in rows[j][0]:profits[h]-=price
  for h in rows[j][1]:profits[h]+=price
 mx=[max(profits[h] for h in ids(m&domain)) for m in masks]
 upper+=sum(mx);gap=upper-target[phase]*scale
 if op=='prune':
  assert gap<0 if phase==0 else gap<scale
  leaves.append((phase,upper//scale));return
 # Loss above gap cannot be recovered by any combination of other choices.
 keep=sum(1<<h for h in ids(domain) if mx[owners[h]]-profits[h]<=gap)
 if op=='filter':verify(t[2],keep,phase,equal)
 elif op=='tie':
  assert phase==0 and 0<=gap<scale
  # Rows have integer slack: price above gap forces zero slack at W target.
  verify(t[2],keep,1,{j for j,p in prices.items() if p>gap})
 else:raise ValueError(op)
verify(proof['tree'],live)
note('Certificate verified',stats,'best leaf bounds',[max((v for p,v in leaves if p==q),default=None)for q in [0,1]])
report=dict(verifier='rail03-independent-1.0',python=sys.version,sha256_uncompressed=hasher.hexdigest(),sha256_solution=hashlib.sha256(Path('best.sol').read_bytes()).hexdigest(),exact=True,feasible=True,optimal=True,objective=str(-Decimal(primal)/10**21),objective_constant=0,direction='min',numerator=-primal,denominator=10**21,rows=R,columns=N,integer_columns=N,ones=len(sol),tolerance=0,max_row_violation=0,row='c1',max_bound_violation=0,max_integrality_violation=0,column='x1',primary_paths=n,reductions=actions,branch_proof=stats,integer_profit_components=target,elapsed_s=time.monotonic()-start)
print(json.dumps(report,indent=2))
