"""Standalone integer certificate checker. Run in the run directory, using python scripts/check_bound.py bounds/<id>.cert."""
import sys,hashlib,json
from pathlib import Path
from collections import defaultdict
S=1000000
file=Path('../inputs/R1L3.txt')
if hashlib.sha256(file.read_bytes()).hexdigest()!='0ac2f8079477045586ff923890ecbeb64562f13021fda8dc993d1f1e777fc6aa':raise ValueError('instance hash')
data={}
for line in file.read_text().splitlines():
 if not line or not line[0].isdigit():continue
 i,u,v,l,h,w=map(int,line.split(';'))
 if i in data or w<0 or h<l:raise ValueError('bad input')
 data[i]=(u,v,l,h,w)
if len(data)!=7031:raise ValueError('activity count')
def check(path):
 upper={i:S*w for i,(_,_,_,_,w) in data.items()}
 total=cnt=withflip=0
 for ln,line in enumerate(Path(path).read_text().splitlines(),1):
  m,*a=map(int,line.split())
  if m<=0 or not a:raise ValueError(('bad multiplier',ln))
  balance=defaultdict(int);constant=0;terms=[];pmax=nmax=0;hasflip=False
  for j in a:
   sign=1 if j>0 else -1
   code,i=divmod(abs(j),10000)
   if code not in (0,1):raise ValueError(('code',ln))
   hasflip|=bool(code);u,v,l,h,w=data[i];width=h-l
   balance[u]+=sign;balance[v]-=sign
   constant+=sign*(h if code else l)
   polarity=sign*(-1 if code else 1)
   if polarity==1:pmax+=width
   else:nmax+=width
   terms.append((i,polarity,width,code))
  if any(balance.values()):raise ValueError(('not circulation',ln))
  rem=(-constant)%60
  if rem==0:raise ValueError(('unnecessary zero residue',ln))
  if nmax<60-rem:pos,neg,right=1,-1,rem
  elif pmax<rem:pos,neg,right=-1,1,60-rem
  else:pos,neg,right=60-rem,rem,rem*(60-rem)
  for i,sg,width,code in terms:
   coefficient=pos if sg==1 else neg
   if code:right-=coefficient*width;coefficient=-coefficient
   upper[i]-=coefficient*m
  total+=right*m;cnt+=1;withflip+=hasflip
 penalty=sum(max(0,-x)*(data[i][3]-data[i][2]) for i,x in upper.items())
 return dict(certificate=str(path),sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),cycles=cnt,with_flips=withflip,weighted_rhs=total,scale=S,excess_penalty=penalty,integer_lower_bound=-((penalty-total)//S))
if __name__=='__main__':print(json.dumps(check(sys.argv[1]),indent=2))
