import os,time,json,csv,re,subprocess,shutil,collections,sys
from pathlib import Path
start=1798794893.537
def elapsed():return round(time.time()-start,6)
E=[tuple(map(int,l.split(';'))) for l in open('../inputs/R1L1v.txt') if l[0].isdigit()]
assert [e[0] for e in E]==list(range(1,6496))
def decision(a,**k):
 with open('decision_log.jsonl','a') as f:print(json.dumps(dict(elapsed_s=elapsed(),attempt_id=a,**k),ensure_ascii=False),file=f)
def best():
 return int(Path('best').read_text().split()[0]) if Path('best').exists() else ''
def report(t,a,c,event,obj,v='',status='',file=''):
 with open('progress.csv','a') as f:
  w=csv.writer(f)
  if not f.tell():w.writerow('elapsed_s,attempt_id,candidate_id,event,solver_objective,verified_objective,best_verified_objective,verification_status,artifact'.split(','))
  w.writerow([t,a,c,event,obj,v,best(),status,file])
def verify(a,c,d,obj,t=None):
 if t is None:t=elapsed()
 folder=Path('validation')/c;folder.mkdir()
 path=folder/'solution.txt'
 path.write_text(''.join(f'{i}; {x}\n' for i,x in enumerate(d,1)))
 report(t,a,c,'discovered',obj,file=str(path))
 rows=[tuple(map(int,s.split(';'))) for s in path.read_text().splitlines()]
 assert len(rows)==6495
 G=[[] for _ in range(3665)];z=0
 for (j,x),(i,u,v,l,h,w) in zip(rows,E):
  assert i==j and l<=x<=h
  G[u].append((v,x));G[v].append((u,-x));z+=w*(x-l)
 T={1:0};q=[1]
 for u in q:
  for v,x in G[u]:
   b=(T[u]+x)%60
   if v not in T:T[v]=b;q.append(v)
   assert T[v]==b
 assert len(T)==3664 and z==obj
 (folder/'check.json').write_text(json.dumps(dict(activities=len(d),events=len(T),objective=z,period=60,all_bounds_and_residues=True)))
 p=subprocess.run(['../inputs/verification','../inputs/R1L1v.txt',str(path)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 t2=elapsed();(folder/'verify.log').write_bytes(p.stdout)
 ok=p.returncode==0 and b'Timetable is feasible.' in p.stdout and b'Infeasibility' not in p.stdout and f'Objective is {z}\n'.encode() in p.stdout
 report(t2,a,c,'verified',obj,z if ok else '','passed' if ok else 'failed',str(folder/'verify.log'))
 print(t,t2,c,z,ok,flush=True)
 assert ok
 if not best() or z<best():
  shutil.copyfile(path,'solution.txt');shutil.copyfile(folder/'verify.log','verify.log')
  Path('best.tmp').write_text(f'{z} {c}\n');os.replace('best.tmp','best')
  report(elapsed(),a,c,'best_updated',obj,z,'passed','solution.txt')
