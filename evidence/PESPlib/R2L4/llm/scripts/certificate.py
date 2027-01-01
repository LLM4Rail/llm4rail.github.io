from core import *
def check(file):
 lines=Path(file).read_text().splitlines()
 scale=int(lines[0]);assert scale>0
 cap=[0]*(len(A)+1);gross=0
 for line in lines[1:]:
  mult,*arcs=map(int,line.split());assert mult>0 and arcs
  bal=collections.Counter();r=0
  for a in arcs:
   assert 0<abs(a)<=len(A)
   _,u,v,l,h,w=A[abs(a)-1]
   s=1 if a>0 else -1;bal[u]-=s;bal[v]+=s;r-=l*s
  assert all(x==0 for x in bal.values())
  r%=60;assert r
  gross+=mult*r*(60-r)
  for a in arcs:cap[abs(a)]+=mult*(60-r if a>0 else r)
 over=sum(max(0,cap[i]-scale*w)*(h-l) for i,u,v,l,h,w in A)
 lb=(gross-over+scale-1)//scale
 print(json.dumps(dict(cycles=len(lines)-1,gross=gross,overload=over,scale=scale,global_lower_bound=lb)))
 return lb
if __name__=='__main__':check(sys.argv[1])
