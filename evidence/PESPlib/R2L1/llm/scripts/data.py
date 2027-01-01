from collections import Counter,defaultdict
E={int(a):tuple(map(int,x)) for a,*x in (l.split(';') for l in open('../inputs/R2L1.txt') if l[0].isdigit())}
N=max(max(u,v) for u,v,*_ in E.values())
if __name__=='__main__':
 print(N,len(E),sum(l*w for u,v,l,h,w in E.values()),Counter(h-l for u,v,l,h,w in E.values()))
 for k in [0,4,10,30,58,59]:
  p=list(range(N+1))
  def find(i):
   while p[i]!=i:i=p[i]
   return i
  c=0
  for i,(u,v,l,h,w) in E.items():
   if h-l<=k:
    a,b=find(u),find(v)
    if a!=b:p[a]=b
    else:c+=1
  z=Counter(find(i) for i in range(1,N+1))
  print(k,len(z),c,z.most_common(6))
