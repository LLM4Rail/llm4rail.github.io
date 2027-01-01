from base import *
def check_cert(path):
 cert=json.load(open(path));scale=cert['scale']
 assert type(scale)==int and scale>0
 rate=collections.Counter();rhs=0
 for mult,seq in cert['cycles']:
  assert type(mult)==int and mult>0
  flow=collections.Counter();offset=0
  for j in seq:
   assert type(j)==int and 1<=abs(j)%10000<=len(E) and abs(j)<20000
   i,x,y,l,h,w=E[abs(j)%10000-1]
   sign=1 if j>0 else -1
   flow[x]-=sign;flow[y]+=sign;offset+=(h if abs(j)>10000 else l)*sign
  assert not any(flow.values())
  r=(-offset)%60;assert r>0
  rhs+=mult*r*(60-r)
  for j in seq:
   i=abs(j)%10000;flip=abs(j)>10000
   k=mult*(60-r if (j>0)!=flip else r)
   rate[i]+= -k if flip else k
   if flip:rhs-=k*(E[i-1][4]-E[i-1][3])
 penalty=sum(max(0,rate[i]-scale*w)*(h-l) for i,x,y,l,h,w in E)
 lb=(rhs-penalty+scale-1)//scale
 return dict(count=len(cert['cycles']),scale=scale,rhs=rhs,penalty=penalty,integer_lower_bound=lb)
if __name__=='__main__':
 print(json.dumps(check_cert(sys.argv[1]),indent=2))
