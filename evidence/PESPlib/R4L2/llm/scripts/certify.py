"""Check a PESPlib 60-cycle packing bound using integers only. Run from experiment directory, with assertions enabled."""
from collections import Counter
import sys,json
assert __debug__
edges={}
for line in open('../inputs/R4L2.txt'):
 if line[:1].isdigit():
  i,s,t,l,u,w=map(int,line.split(';'))
  assert i not in edges and 0<=l<=u and w>=0
  edges[i]=(s,t,l,u,w)
assert len(edges)==10735
with open(sys.argv[1] if len(sys.argv)>1 else 'proof/dual.txt') as f:
 scale=int(next(f));assert scale>0
 rhs=0;lhs=Counter();count=0
 for line in f:
  lam,*C=map(int,line.split());assert lam>0 and C
  bal=Counter();b=0
  for j in C:
   s,t,l,u,w=edges[abs(j)]
   sign=1 if j>0 else -1
   bal[s]+=sign;bal[t]-=sign;b-=sign*l
  assert not any(bal.values())
  b%=60;assert b>0
  # P-N = b (mod 60) for sums P,N of nonnegative slacks.
  # Either P>=b or N>=60-b. Thus (60-b)*P+b*N>=b*(60-b).
  for j in C:lhs[abs(j)]+=lam*(60-b if j>0 else b)
  rhs+=lam*b*(60-b);count+=1
 penalty=sum(max(0,lhs[i]-scale*w)*(u-l) for i,(s,t,l,u,w) in edges.items())
 bound=(rhs-penalty+scale-1)//scale
 print(json.dumps(dict(rows=count,scale=scale,rhs=rhs,upper_bound_correction=penalty,integer_lower_bound=bound,scope='all feasible integer R4L2 schedules, period 60',passed=True),indent=2))

