import time,os,json,csv,subprocess,re,pathlib,shutil
from pathlib import Path
START=1798690775
END=START+9000
def elapsed():return round(time.time()-START,4)
E=[tuple(map(int,s.split(';'))) for s in open('../inputs/R3L3.txt') if s[0].isdigit()]
N=max(max(e[1:3]) for e in E)
def record(a,**kw):
 with open('decision_log.jsonl','a') as f:f.write(json.dumps(dict(elapsed_s=elapsed(),attempt_id=a,**kw))+'\n')
def event(t,a,c,k,obj='',v='',status='',file=''):
 b=Path('best.json')
 with open('progress.csv','a') as f:
  wr=csv.writer(f)
  if f.tell()==0:wr.writerow('elapsed_s,attempt_id,candidate_id,event,solver_objective,verified_objective,best_verified_objective,verification_status,artifact'.split(','))
  wr.writerow([t,a,c,k,obj,v,json.loads(b.read_text())['objective'] if b.exists() else '',status,file])
def check(d):
 assert len(d)==len(E) and set(d)==set(range(1,len(E)+1))
 g=[[] for i in range(N+1)]; z=0
 for i,u,v,l,h,w in E:
  assert l<=d[i]<=h and type(d[i])==int
  g[u].append((v,d[i]));g[v].append((u,-d[i]));z+=w*(d[i]-l)
 t={}
 for u in range(1,N+1):
  if u in t:continue
  t[u]=0;q=[u]
  for x in q:
   for y,k in g[x]:
    r=(t[x]+k)%60
    if y in t:assert t[y]==r
    else:t[y]=r;q.append(y)
 return z,t
def submit(a,c,d,obj='',found=None):
 p=Path('validation')/c;p.mkdir()
 event(elapsed() if found is None else found,a,c,'discovered',obj,file=str(p/'solution.txt'))
 (p/'solution.txt').write_text(''.join(f'{i}; {v}\n' for i,v in sorted(d.items())))
 z,t=check(d);assert obj=='' or z==round(obj),(z,obj)
 (p/'times.txt').write_text(' '.join(map(str,[0]+[t[i] for i in range(1,N+1)])))
 with (p/'verify.log').open('wb') as f:
  rc=subprocess.call(['../inputs/verification','../inputs/R3L3.txt',str(p/'solution.txt')],stdout=f,stderr=subprocess.STDOUT,timeout=300)
 now=elapsed()
 s=(p/'verify.log').read_text()
 ok=rc==0 and 'Timetable is feasible.' in s and 'Infeasibility' not in s and f'Objective is {z}\n' in s
 event(now,a,c,'verification_completed',obj,z if ok else '','passed' if ok else 'failed',str(p/'verify.log'))
 assert ok
 b=Path('best.json')
 if not b.exists() or z<json.loads(b.read_text())['objective']:
  for fn in ['solution.txt','verify.log']:shutil.copyfile(p/fn,fn)
  Path('new.json').write_text(json.dumps(dict(candidate=c,objective=z,verified_s=now)))
  os.replace('new.json',b)
  event(elapsed(),a,c,'best_updated',obj,z,'passed','solution.txt')
 print(a,c,z,now,flush=True)
def durations(t):return {i:l+(t[v]-t[u]-l)%60 for i,u,v,l,h,w in E}
if __name__=='__main__':
 record('forest',reason='Tight arcs form a forest. Use their minima, component roots at zero, and unique transfer residues.',period=60)
 g=[[] for _ in range(N+1)]
 for i,u,v,l,h,w in E:
  if h-l<59:g[u].append((v,l));g[v].append((u,-l))
 t={}
 for x in range(1,N+1):
  if x in t:continue
  q=[x];t[x]=0
  for u in q:
   for v,l in g[u]:
    if v not in t:t[v]=(t[u]+l)%60;q.append(v)
 d=durations(t);submit('forest','f0',d);record('forest',objective=check(d)[0])
