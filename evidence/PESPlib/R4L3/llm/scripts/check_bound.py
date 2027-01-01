import json,sys
A={}
for line in open('../inputs/R4L3.txt'):
 if line[:1].isdigit():
  i,a,b,l,u,w=map(int,line.split(';'));assert i not in A and 0<=l<=u and w>=0;A[i]=(a,b,l,u,w)
def check(file):
 p=json.load(open(file));s=p['scale'];assert type(s)==int and s>0
 used={i:0 for i in A};total=0
 for mul,C in p['terms']:
  assert type(mul)==int and mul>0 and C
  start=prev=None;z=0
  for signed in C:
   assert type(signed)==int and signed!=0
   a,b,l,u,w=A[abs(signed)]
   if signed<0:a,b=b,a;l=-l
   if start==None:start=a
   else:assert prev==a
   prev=b;z+=l
  assert prev==start
  r=(-z)%60;assert 0<r<60
  for signed in C:
   i=abs(signed);a,b,l,u,w=A[i]
   if l!=u:used[i]+=mul*((60-r) if signed>0 else r)
  total+=mul*r*(60-r)
 for i,amt in used.items():assert amt<=s*A[i][-1]
 assert total==p['numerator']
 print('PASS',file,'circuits',len(p['terms']),'weighted capacity checks',len(A),'exact',total,'/',s,'global integer lower bound',(total+s-1)//s)
if __name__=='__main__':check(sys.argv[1])
