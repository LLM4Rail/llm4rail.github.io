import sys
from collections import Counter
from pathlib import Path
E=[tuple(map(int,s.split(';'))) for s in Path('../inputs/R1L1.txt').read_text().splitlines() if s.strip() and not s.startswith('#')]
D=10**10;Q=[w*D for k,i,j,l,u,w in E];rhs=0;counts=Counter()
assert len(E)==6385
for line in open(sys.argv[1]):
 m,kind,*codes=map(int,line.split())
 assert m>0 and kind in (0,1) and codes
 counts[kind]+=1
 bal=Counter();corner=0;terms=[]
 for code in codes:
  assert 0<abs(code)<=2*len(E)
  idx=(abs(code)-1)%len(E)
  k,i,j,l,u,w=E[idx];assert k==idx+1
  sign=1 if code>0 else -1
  bal[i]+=sign;bal[j]-=sign
  upper=(sign<0) if kind==0 else abs(code)>len(E)
  corner+=sign*(u if upper else l)
  terms.append((idx,sign*(-1 if upper else 1),upper,u-l))
 assert not any(bal.values())
 b=(-corner)%60
 # P-N = b (mod 60), with both sums nonnegative.
 # If P-N>=b then P>=b. Otherwise N>=60-b.
 # Hence (60-b)P + bN >= b(60-b).
 # Kind 0 sets all coefficients positive, so P >= b.
 target=b if kind==0 else b*(60-b)
 for idx,s,upper,cap in terms:
  weight=1 if kind==0 else (60-b if s==1 else b)
  if upper:target-=weight*cap;weight=-weight
  Q[idx]-=m*weight
 rhs+=m*target
correction=sum(min(q,0)*(u-l) for q,(_,i,j,l,u,w) in zip(Q,E))
print('PASS: exact integer check. Original R1L1, period 60, no restrictions. Rows',dict(counts))
print('numerator before correction',rhs,'box correction',correction,'denominator',D)
print('integer global lower bound',-(-(rhs+correction)//D))
