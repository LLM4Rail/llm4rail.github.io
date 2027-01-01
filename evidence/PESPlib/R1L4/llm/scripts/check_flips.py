"""Verify split cuts using only input integers and a nonnegative integer multiplier file."""
import sys,json,hashlib
from pathlib import Path
def check(instance,cert):
 E={}
 for l in Path(instance).read_text().splitlines():
  if not l or not l[0].isdigit():continue
  i,u,v,lo,hi,w=map(int,l.split(';'))
  assert i not in E and 0<=lo<=hi and w>=0
  E[i]=(u,v,lo,hi,w)
 assert len(E)==8528
 scale=100000000
 rhs=0;co={i:0 for i in E};n=0
 for row in Path(cert).read_text().splitlines():
  if not row.strip():continue
  m,*walk=map(int,row.split())
  assert m>0 and walk
  balance={};lower=0
  for j in walk:
   idx=abs(j)%10000;assert abs(j)<20000
   u,v,l,h,w=E[idx]
   s=1 if j>0 else -1
   balance[u]=balance.get(u,0)-s;balance[v]=balance.get(v,0)+s
   lower+=s*(h if abs(j)>10000 else l)
  assert all(k==0 for k in balance.values())
  r=(-lower)%60
  assert 0<r<60
  # A-B = r mod 60. Either A>=r or B>=60-r.
  rhs+=m*r*(60-r)
  for j in walk:
   i=abs(j)%10000
   if abs(j)<10000:co[i]+=m*(60-r if j>0 else r)
   else:
    c=m*(r if j>0 else 60-r);u,v,l,h,w=E[i]
    co[i]-=c;rhs-=c*(h-l)
  n+=1
 # 0 <= slack <= upper-lower. Subtract over-coverage at full width.
 loss=sum(max(0,co[i]-scale*w)*(h-l) for i,(u,v,l,h,w) in E.items())
 assert n>0
 return dict(instance_sha256=hashlib.sha256(Path(instance).read_bytes()).hexdigest(),certificate=str(cert),certificate_sha256=hashlib.sha256(Path(cert).read_bytes()).hexdigest(),cuts=n,scale=scale,weighted_rhs=rhs,upper_bound_correction=loss,lower_bound=-((loss-rhs)//scale),integer_arithmetic=True)
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Run without -O')
 print(json.dumps(check(sys.argv[1],sys.argv[2]),indent=2))
