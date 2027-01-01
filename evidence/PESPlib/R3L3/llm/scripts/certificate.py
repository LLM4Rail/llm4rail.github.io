from base import *
import itertools,collections,sys
D=[0]+[h-l for i,u,v,l,h,w in E];L=[0]+[l for i,u,v,l,h,w in E];W=[0]+[w for i,u,v,l,h,w in E]
def row(c,flip):
 b=-sum((1 if j>0 else -1)*(L[abs(j)]+(D[abs(j)] if abs(j) in flip else 0)) for j in c)%60
 if b==0:return {},0
 co={};rhs=b*(60-b)
 for j in c:
  i=abs(j)
  if D[i]==0:continue
  if i in flip:
   v=b if j>0 else 60-b
   co[i]=-v;rhs-=D[i]*v
  else:co[i]=60-b if j>0 else b
 return co,rhs
def validate(c,flip):
 assert len(set(map(abs,c)))==len(c) and set(flip)<=set(map(abs,c))
 net=collections.Counter()
 for j in c:
  i,u,v,l,h,w=E[abs(j)-1]
  assert i==abs(j)
  net[u]+=1 if j>0 else -1;net[v]-=1 if j>0 else -1
 assert not any(net.values())
def checkcert(path):
 residual=W.copy();rhs=0;cnt=0
 with open(path) as f:
  scale=int(next(f));assert scale>0;residual=[scale*w for w in W]
  for s in f:
   y,c,flip=json.loads(s)
   assert type(y)==int and y>0
   validate(c,flip)
   co,b=row(c,set(flip))
   rhs+=b*y;cnt+=1
   for i,v in co.items():residual[i]-=y*v
 correction=sum(min(0,v)*d for v,d in zip(residual,D))
 bound=(rhs+correction+scale-1)//scale
 print('Exact check OK. rows',cnt,'rhs',rhs,'correction',correction,'denominator',scale,'integer lower bound',bound,flush=True)
 return bound
if __name__=='__main__':checkcert(sys.argv[1])

