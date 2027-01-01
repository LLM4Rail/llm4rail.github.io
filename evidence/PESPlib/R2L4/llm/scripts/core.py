import os,sys,time,csv,json,re,subprocess,shutil,collections
from pathlib import Path
start=1798633981.899
end=start+9000
def elapsed():return round(time.time()-start,4)
data=Path('../inputs/R2L4.txt')
lp='../inputs/R2L4_OpenLinTim_cb_ip_slack.lp'
A=[tuple(map(int,l.split(';'))) for l in data.read_text().splitlines() if l and l[0].isdigit()]
assert [a[0] for a in A]==list(range(1,len(A)+1))
n=max(max(a[1:3]) for a in A)
def decision(at,**kw):
 with open('decision_log.jsonl','a') as f:print(json.dumps(dict(elapsed_s=elapsed(),attempt_id=at,**kw),ensure_ascii=False),file=f)
def best():
 return int(Path('scratch/best').read_text()) if Path('scratch/best').exists() else None
def event(t,at,cid,what,s,v,status,art):
 with open('progress.csv','a') as f:
  if not f.tell():print('elapsed_s,attempt_id,candidate_id,event,solver_objective,verified_objective,best_verified_objective,verification_status,artifact',file=f)
  csv.writer(f).writerow([t,at,cid,what,s,v,best(),status,art])
def recover(d):
 assert len(d)==len(A)
 g=[[] for _ in range(n+1)]; obj=0
 for (i,u,v,l,h,w),x in zip(A,d):
  assert type(x)==int and l<=x<=h
  g[u].append((v,x));g[v].append((u,-x));obj+=w*(x-l)
 p=[None]*(n+1)
 for u in range(1,n+1):
  if p[u]!=None:continue
  p[u]=0;q=[u]
  for j in q:
   for v,x in g[j]:
    y=(p[j]+x)%60
    if p[v]==None:p[v]=y;q.append(v)
    assert p[v]==y
 return obj,p
def checkfile(path):
 rows=[tuple(map(int,s.split(';'))) for s in Path(path).read_text().splitlines()]
 assert [i for i,x in rows]==list(range(1,len(A)+1))
 return recover([x for i,x in rows])
def submit(at,cid,d,t,s=None):
 path=Path('validation')/cid;path.mkdir(exist_ok=cid=='tree_0')
 sol=path/'solution.txt';log=path/'verify.log'
 if not sol.exists():event(t,at,cid,'found',s,None,'pending',sol)
 sol.write_text(''.join(f'{i}; {x}\n' for i,x in enumerate(d,1)))
 obj,p=checkfile(sol)
 r=subprocess.run(['../inputs/verification',str(data),str(sol)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=600)
 tv=elapsed();log.write_bytes(r.stdout)
 ok=r.returncode==0 and b'Timetable is feasible.' in r.stdout and b'Infeasibility' not in r.stdout and re.findall(rb'Objective is (\d+)',r.stdout)==[str(obj).encode()] and (s==None or abs(s-obj)<0.01)
 event(tv,at,cid,'verified',s,obj if ok else None,'pass' if ok else 'fail',log)
 print(at,cid,t,tv,obj,ok,flush=True)
 assert ok
 if best()==None or obj<best():
  shutil.copy(sol,'solution.txt');shutil.copy(log,'verify.log');Path('scratch/best').write_text(str(obj))
  event(elapsed(),at,cid,'best',s,obj,'pass',sol)
 return obj
def duration(p):return [l+(p[v]-p[u]-l)%60 for i,u,v,l,h,w in A]
