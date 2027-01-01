import sys,collections
a=[tuple(map(int,s.split(';'))) for s in open('../inputs/R4L4v.txt') if s[0]!='#']
assert len(a)==18020 and all(k==i+1 and 0<=l<=u and w>=0 for i,(k,p,q,l,u,w) in enumerate(a))
scale=10**6
cap=[w*scale for k,i,j,l,u,w in a]
num=0;count=0
for line in open(sys.argv[1]):
 m,*walk=map(int,line.split());assert m>0 and walk
 flow=collections.Counter();r=0
 for h in walk:
  assert 0<abs(h)<=len(a)
  k,i,j,l,u,w=a[abs(h)-1];sgn=1 if h>0 else -1
  flow[i]-=sgn;flow[j]+=sgn;r-=sgn*l
 assert not any(flow.values())
 r%=60
 assert 0<r<60
 for h in walk:cap[abs(h)-1]-=m*(60-r if h>0 else r)
 num+=m*r*(60-r);count+=1
# Any rounding overuse is paid using the original upper bounds.
correction=sum(max(0,-c)*(u-l) for c,(k,i,j,l,u,w) in zip(cap,a))
print('input',sys.argv[1],'integer certificate rows',count,'scale',scale,'rhs',num,'capacity correction',correction)
print('GLOBAL LOWER BOUND',-((correction-num)//scale))
