from data import *
import sys,json
from pathlib import Path
def cut(row):
 flip,*cy=map(int,row.split());assert cy and (0<=flip<=3 or 0 < -flip < (1<<len(cy)))
 coeff={};balance=Counter();off=0
 for position,j in enumerate(cy):
  i=abs(j);u,v,l,h,w=E[i];sg=1 if j>0 else -1
  assert i not in coeff
  balance[u]+=sg;balance[v]-=sg
  f=(((-flip)>>position)&1) if flip<0 else (h-l<59 and flip&(1 if sg>0 else 2))
  off+=sg*(h if f else l)
  coeff[i]=(-sg if f else sg,h-l if f else None)
 assert all(v==0 for v in balance.values())
 tau=-off%60
 assert 0<tau<60
 rhs=tau*(60-tau)
 for i,(sg,r) in coeff.items():
  c=60-tau if sg>0 else tau
  if r is not None:rhs-=r*c;c=-c
  coeff[i]=c
 return rhs,coeff
def check(path):
 load=Counter();num=0;count=0
 with open(path) as f:
  scale=int(next(f));assert scale>0
  for row in f:
   price,rest=row.split(' ',1)
   price=int(price);assert price>0
   rhs,c=cut(rest);num+=rhs*price
   for i,a in c.items():load[i]+=a*price
   count+=1
 penalty=sum(max(0,load[i]-w*scale)*(h-l) for i,(u,v,l,h,w) in E.items())
 return dict(certificate=str(path),cycles=count,denominator=scale,rhs_numerator=num,excess_penalty=penalty,numerator=num-penalty,integer_global_lower_bound=(num-penalty+scale-1)//scale)
if __name__=='__main__':
 for file in sys.argv[1:]:print(json.dumps(check(file)))

