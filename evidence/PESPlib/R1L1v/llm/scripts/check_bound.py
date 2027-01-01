from common import *
# Integer certificate checker. No solver or third-party package required.
def check(cert):
 D=json.load(open(cert));scale=D['scale']
 assert type(scale)==int and scale>0
 total=0;coef=[0]*6496
 A=[None]+E
 for count,(mult,CY,kind) in enumerate(D['cycles'],1):
  assert type(mult)==int and mult>0 and all(type(x)==int and 1<=abs(x)<=6495 for x in CY)
  flow=collections.Counter();offset=0;U=[0,0];H=[0,0]
  for x in CY:
   i,u,v,l,h,w=A[abs(x)];s=1 if x>0 else -1
   flow[u]-=s;flow[v]+=s;offset+=s*l
   U[x<0]+=h-l
   if h-l<59:H[x<0]+=h-l
  assert not any(flow.values())
  r=-offset%60;assert r>0
  # P minus Q (sums of nonnegative slacks in the positive and negative directions) is r modulo 60.
  if kind=='F':
   assert U[1]<60-r
   total+=r*mult
   for x in CY:coef[abs(x)]+=mult if x>0 else -mult
  elif kind=='B':
   assert U[0]<r
   total+=(60-r)*mult
   for x in CY:coef[abs(x)]+=mult if x<0 else -mult
  else:
   assert type(kind)==int and 0<=kind<=3
   # Either P >= r or Q >= 60-r. Omitted hard edges can supply at most H on their respective side.
   p=r-(H[0] if kind&1 else 0);q=60-r-(H[1] if kind&2 else 0)
   assert p>0 and q>0
   total+=p*q*mult
   for x in CY:
    _,u,v,l,h,w=A[abs(x)]
    if h-l<59 and kind&(1 if x>0 else 2):continue
    coef[abs(x)]+=(q if x>0 else p)*mult
 correction=sum(max(0,coef[i]-scale*w)*(h-l) for i,u,v,l,h,w in E)
 z=-((correction-total)//scale)
 result=dict(instance='R1L1v',period=60,certificate=cert,terms=count,weighted_rhs=total,overcharge_correction=correction,scale=scale,certified_integer_global_lower_bound=z)
 print(json.dumps(result));return result
if __name__=='__main__':check(sys.argv[1])

