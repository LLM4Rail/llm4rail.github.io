from common import *
def row(codes):
 bal={};base=0;terms=[]
 for code in codes:
  sg=1 if code>0 else -1
  up=abs(code)>len(A)
  i=abs(code)-int(up)*len(A)
  assert 1<=i<=len(A)
  j,x,y,l,u,w=A[i-1]
  bal[x]=bal.get(x,0)-sg;bal[y]=bal.get(y,0)+sg
  base+=sg*(u if up else l)
  if u>l:terms.append((i,sg,up,u-l))
 assert not any(bal.values())
 r=(-base)%60;assert 0<r<60
 rhs=r*(60-r);d={}
 for i,sg,up,width in terms:
  a=60-r if sg*(1-2*int(up))==1 else r
  if up:rhs-=a*width;a=-a
  d[i]=d.get(i,0)+a
 return d,rhs
def verify(file):
 data=json.load(open(file));scale=data['scale'];assert type(scale)==int and scale>0
 weight=[0]*(len(A)+1);val=0
 for lam,codes in data['cuts']:
  assert isinstance(lam,int) and lam>0 and all(type(i)==int for i in codes)
  d,rhs=row(codes)
  val+=lam*rhs
  for i,x in d.items():weight[i]+=lam*x
 extra=sum(max(weight[i]-scale*w,0)*(u-l)for i,x,y,l,u,w in A)
 return dict(bound=(val-extra+scale-1)//scale,numerator=val-extra,scale=scale,capacity_correction=extra,cycles=len(data['cuts']))
if __name__=='__main__':
 import sys
 print(json.dumps(verify(sys.argv[1])))
