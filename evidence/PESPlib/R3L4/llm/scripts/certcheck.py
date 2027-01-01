from pathlib import Path
import sys
A={};load={};tot=0
for line in open('../inputs/R3L4.txt'):
 if line[0].isdigit():
  i,u,v,l,h,w=map(int,line.split(';'))
  assert i not in A
  A[i]=(u,v,l,h,w);load[i]=0
assert len(A)==15657
with open(sys.argv[1]) as f:
 scale=int(next(f));assert scale>0
 n=0
 for line in f:
  m,*walk=map(int,line.split());assert m>0 and walk
  n+=1;s=0;nodes=[]
  for i in walk:
   u,v,l,h,w=A[abs(i)]
   if i<0:u,v,l=v,u,-l
   nodes.append((u,v));s+=l
  assert all(x==nodes[j-1][1] for j,(x,y) in enumerate(nodes))
  r=(-s)%60
  tot+=m*r*(60-r)
  for i in walk:load[abs(i)]+=m*(60-r if i>0 else r)
over=sum(max(0,load[i]-scale*w)*(h-l) for i,(u,v,l,h,w) in A.items())
print('Verified exact integer certificate. Closed walks:',n,'gross numerator:',tot,'excess correction:',over,'scale:',scale)
print('Global lower bound (integer ceiling):',(tot-over+scale-1)//scale)
