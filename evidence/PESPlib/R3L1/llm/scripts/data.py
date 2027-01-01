import time,os
from collections import Counter,defaultdict
T=60
def elapsed():return round(time.time()-1798680525,6)
inst='../inputs/R3L1.txt'
lp='../inputs/R3L1_OpenLinTim_cb_ip_slack.lp'
A={i:(u,v,l,h,w) for i,u,v,l,h,w in (map(int,r.split(';')) for r in open(inst) if not r.startswith('#') and r.strip())}
V={v for u,v,*_ in A.values()}|{u for u,v,*_ in A.values()}
if __name__=='__main__':
 print(len(A),len(V),max(V),sum(l*w for u,v,l,h,w in A.values()))
 print(Counter((l,h) for u,v,l,h,w in A.values()).most_common(40))
 for j in range(1,len(A),500):
  a=list(A.values())[j-1:j+499]
  print(j,a[0],sum(w==0 for u,v,l,h,w in a),Counter(h-l for u,v,l,h,w in a).most_common(6))
