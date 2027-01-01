from data import *
import sys
def row(walk):
 bal=Counter();base=0;terms=[]
 for entry in walk:
  code=abs(entry);flip=code>10000;i=code-10000 if flip else code
  u,v,l,h,w=A[i];sgn=1 if entry>0 else -1
  bal[u]-=sgn;bal[v]+=sgn
  base+=sgn*(h if flip else l)
  terms.append((i,-sgn if flip else sgn,flip,h-l))
 assert not any(bal.values());r=(-base)%60;assert 0<r<60
 co=Counter();rhs=r*(60-r)
 for i,s,flip,b in terms:
  a=(60-r) if s>0 else r
  if flip:co[i]-=a;rhs-=a*b
  else:co[i]+=a
 return co,rhs
def verify(path):
 f=open(path);scale=int(next(f));assert scale>0
 lhs=Counter();rhs=0;n=0;flips=0
 for line in f:
  y,*walk=map(int,line.split());assert y>0
  co,b=row(walk);n+=1;rhs+=b*y
  flips+=any(abs(i)>10000 for i in walk)
  for i,a in co.items():lhs[i]+=a*y
 assert len(A)==9145 and all(l<=h and w>=0 for u,v,l,h,w in A.values())
 penalty=sum(max(0,lhs[i]-scale*w)*(h-l) for i,(u,v,l,h,w) in A.items())
 lb=(rhs-penalty+scale-1)//scale
 print(path,n,flips,rhs,penalty,scale,lb,flush=True)
 return lb
if __name__=='__main__':verify(sys.argv[1])
