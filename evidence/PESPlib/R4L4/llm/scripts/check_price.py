from collections import Counter
import json,sys,hashlib
from pathlib import Path
instance=Path('../inputs/R4L4.txt')
A={i:(a,b,l,u,w) for i,a,b,l,u,w in (map(int,line.split(';')) for line in instance.read_text().splitlines() if line[0].isdigit())}
assert len(A)==17754
scale=1000000000
usage=Counter()
rhs=0
file=Path(sys.argv[1])
rows=file.read_text().splitlines()
for row in rows:
 y,*J=map(int,row.split())
 assert y>0 and len(J)>=2
 bal=Counter();r=0
 for j in J:
  i=abs(j)%20000;assert i in A and abs(j)<40000
  a,b,l,u,w=A[i]
  sign=1 if j>0 else -1
  bal[a]+=sign;bal[b]-=sign;r-=sign*(u if abs(j)>20000 else l)
 assert not any(bal.values())
 r%=60
 # Original orientation is sign(j). If |j|>20000 use (upper-duration)
 # and reverse the coefficient sign. These slacks remain nonnegative.
 # P-Q = r mod 60 implies (60-r)*P + r*Q >= r*(60-r).
 assert 1<=r<=59
 rhs+=y*r*(60-r)
 for j in J:
  i=abs(j)%20000;flip=abs(j)>20000
  coeff=y*(60-r if ((j>0)!=flip) else r)
  if flip:
   rhs-=coeff*(A[i][3]-A[i][2]);usage[i]-=coeff
  else:usage[i]+=coeff
loss=sum(max(usage[i]-scale*w,0)*(u-l) for i,(a,b,l,u,w) in A.items())
print(json.dumps(dict(scope='all R4L4 integer schedules at period 60',level='exact_integer_arithmetic',rows=len(rows),denominator=scale,rhs=rhs,box_correction=loss,global_lower_bound=-((loss-rhs)//scale),instance_sha256=hashlib.sha256(instance.read_bytes()).hexdigest(),certificate_sha256=hashlib.sha256(file.read_bytes()).hexdigest()),indent=2))
