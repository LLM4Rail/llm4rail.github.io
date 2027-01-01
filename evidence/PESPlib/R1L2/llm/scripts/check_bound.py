from common import *
from collections import Counter
S,C=json.loads(P(sys.argv[1]).read_text());assert type(S)==int and S>0
used=Counter();total=0
for mult,ids in C:
 assert type(mult)==int and mult>0
 balance=Counter();lo=0
 for j in ids:
  assert type(j)==int and 1<=abs(j)<=len(E)
  i,x,y,l,u,w=E[abs(j)-1];s=1 if j>0 else -1
  balance[x]-=s;balance[y]+=s;lo+=l*s
 assert not any(balance.values())
 b=(-lo)%60
 total+=mult*b*(60-b)
 for j in ids:used[abs(j)]+=mult*(60-b if j>0 else b)
excess=sum((u-l)*max(0,used[i]-w*S) for i,x,y,l,u,w in E)
cert=dict(cycles=len(C),scaled_total=total,scaled_penalty=excess,denominator=S,LB=(total-excess+S-1)//S)
print(json.dumps(cert))
