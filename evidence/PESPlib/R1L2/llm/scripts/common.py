from pathlib import Path as P
import time,sys,json,csv,subprocess,re,os,shutil
start=1798608712
def elapsed():return round(time.time()-start,6)
inst=P('../inputs/R1L2.txt')
E=[tuple(map(int,s.split(';'))) for s in inst.read_text().splitlines() if s and s[0].isdigit()]
assert [r[0] for r in E]==list(range(1,len(E)+1))
def decision(a,**kw):
 with open('decision_log.jsonl','a') as f:print(json.dumps(dict(elapsed_s=elapsed(),attempt_id=a,**kw),ensure_ascii=False),file=f)
def best():return json.loads(P('best.json').read_text()) if P('best.json').exists() else {}
def check(d):
 assert len(d)==len(E)
 A=[[] for _ in range(3669)]
 score=0
 for (i,x,y,l,u,w),v in zip(E,d):
  assert l<=v<=u and type(v)==int
  score+=w*(v-l)
  A[x].append((y,v));A[y].append((x,-v))
 t={1:0};q=[1]
 for x in q:
  for y,v in A[x]:
   z=(t[x]+v)%60
   if y not in t:q.append(y);t[y]=z
   assert t[y]==z
 assert len(t)==3668
 return score
def read(p):
 D=[tuple(map(int,s.split(';'))) for s in P(p).read_text().splitlines()]
 assert [i for i,d in D]==list(range(1,6544))
 return [d for i,d in D]
def save(a,c,d,found,obj=None):
 folder=P('validation')/c;folder.mkdir()
 path=folder/'solution.txt'
 path.write_text(''.join(f'{i}; {v}\n' for i,v in enumerate(d,1)))
 b=best().get('objective')
 def event(t,e,z=None,status=None,file=path):
  new=not P('progress.csv').exists()
  with open('progress.csv','a') as f:
   if new:print('elapsed_s,attempt_id,candidate_id,event,solver_objective,verified_objective,best_verified_objective,verification_status,artifact',file=f)
   csv.writer(f,lineterminator='\n').writerow([t,a,c,e,obj,z,b,status,file])
 event(found,'discovered')
 score=check(read(path));assert obj==None or abs(obj-score)<.01
 log=folder/'verify.log'
 with log.open('wb') as f:rc=subprocess.run(['../inputs/verification',inst,path],stdout=f,stderr=subprocess.STDOUT,timeout=240).returncode
 done=elapsed()
 raw=log.read_bytes();ok=rc==0 and b'Timetable is feasible.' in raw and b'Infeasibility' not in raw and re.findall(rb'Objective is (\d+)',raw)==[str(score).encode()]
 event(done,'verified',score if ok else None,'PASS' if ok else 'FAIL',log)
 if not ok:raise ValueError(c)
 info=dict(attempt_id=a,candidate_id=c,objective=score,found_s=found,verified_s=done)
 print(info,flush=True)
 if b is None or score<b:
  for name in ['solution.txt','verify.log']:
   shutil.copyfile(folder/name,name+'.tmp');os.replace(name+'.tmp',name)
  b=score
  P('best.tmp').write_text(json.dumps(info));os.replace('best.tmp','best.json')
  event(elapsed(),'best_updated',score,'PASS')
 return score
