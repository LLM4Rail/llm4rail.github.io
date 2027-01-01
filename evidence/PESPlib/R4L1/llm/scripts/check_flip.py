# Exact certificate verification on the supplied instance only.
import sys,json
E={i:(a,b,l,u,w) for i,a,b,l,u,w in (map(int,s.split(';')) for s in open('../inputs/R4L1.txt') if s[0].isdigit())}
assert len(E)==10262
def verify(data):
 D=data['denominator'];assert type(D)==int and D>0
 used={i:0 for i in E};rhs=0
 for y,cycle,F in data['rows']:
  assert type(y)==int and y>0 and type(F)==int and 0<=F<1<<len(cycle)
  bal={};l0=0
  for k,j in enumerate(cycle):
   assert type(j)==int
   a,b,l,u,w=E[abs(j)];s=1 if j>0 else -1
   bal[a]=bal.get(a,0)-s;bal[b]=bal.get(b,0)+s
   l0+=s*(u if (F>>k)&1 else l)
  assert not any(bal.values())
  r=(-l0)%60;assert r
  # Flipped slack is u-duration, so its coefficient in the signed equation changes sign.
  # P-N = r mod 60 implies P>=r or N>=60-r.
  rhs+=y*r*(60-r)
  for k,j in enumerate(cycle):
   i=abs(j);flip=(F>>k)&1
   g=y*(60-r if (j>0)^bool(flip) else r)
   if flip:
    used[i]-=g;rhs-=g*(E[i][3]-E[i][2])
   else:used[i]+=g
 for i,(a,b,l,u,w) in E.items():
  assert l<=u and w>=0
  rhs-=max(0,used[i]-D*w)*(u-l)
 print('PASS: signed circulation, endpoint flips, period residues, multipliers and width corrections verified with Python integers')
 print('cycles',len(data['rows']),'numerator',rhs,'denominator',D,'integer lower bound',(rhs+D-1)//D)
 return (rhs+D-1)//D
if __name__=='__main__':
 assert __debug__
 verify(json.load(open(sys.argv[1])))
