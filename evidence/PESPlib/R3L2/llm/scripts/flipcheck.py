"""Certificate checker for signed cycles reoriented around upper or lower arc bounds.
An arc with index i+9251 is referenced to its upper bound. The stored sign is the graph traversal sign.
"""
from structure import A
from collections import Counter
import sys
N=len(A)
def cut(cyc,check=False):
 bal=Counter();r=0;p=n=0;pieces=[]
 for k in cyc:
  idx=(abs(k)-1)%N+1;flip=abs(k)>N
  i,a,b,l,u,w=A[idx-1]
  assert i==idx and 0<abs(k)<=2*N
  sg=1 if k>0 else -1
  if check:bal[a]+=sg;bal[b]-=sg
  r-=sg*(u if flip else l)
  sign=-sg if flip else sg
  if sign>0:p+=u-l
  else:n+=u-l
  pieces.append((idx,sign,flip,u-l))
 if check:assert not any(bal.values())
 r%=60
 if r==0:return None
 if n<60-r:cp,cn,rhs=1,-1,r
 elif p<r:cp,cn,rhs=-1,1,60-r
 else:cp,cn,rhs=60-r,r,r*(60-r)
 co=[]
 for i,sign,flip,width in pieces:
  t=cp if sign>0 else cn
  if flip:rhs-=t*width;t=-t
  co.append((i,t))
 return co,rhs
def verify(file):
 weights=[0]*(N+1);rhs=0;nc=0;flipped=0
 with open(file) as f:
  scale=int(next(f));assert scale>0
  for s in f:
   mul,*cyc=map(int,s.split());assert mul>0;nc+=1
   co,r=cut(cyc,True);rhs+=r*mul;flipped+=int(any(abs(i)>N for i in cyc))
   for i,q in co:weights[i]+=mul*q
 excess=sum(max(0,weights[i]-scale*w)*(u-l) for i,b,h,l,u,w in A)
 lb=(rhs-excess+scale-1)//scale
 assert all(w>=0 for *_,w in A)
 print(dict(cycles=nc,cycles_with_flips=flipped,weighted_rhs=rhs,upper_bound_correction=excess,denominator=scale,integer_global_bound=lb))
 return lb
if __name__=='__main__':verify(sys.argv[1])

