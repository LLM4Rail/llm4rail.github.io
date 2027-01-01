from pathlib import Path
import json, time, csv, re, subprocess, shutil,os,fcntl
start=1798628433
def elapsed():return round(time.time()-start,4)
inp=Path('../inputs')
A=[tuple(map(int,L.split(';'))) for L in open(inp/'R2L2.txt') if L[0].isdigit()]
n=max(max(x,y) for i,x,y,l,u,w in A)
assert [a[0] for a in A]==list(range(1,len(A)+1))
def note(a,**kw):
 with open('decision_log.jsonl','a') as f: print(json.dumps(dict(elapsed_s=elapsed(),attempt_id=a,**kw),ensure_ascii=False),file=f)
def event(a,c,ev,obj='',v='',status='',path='',t=None):
 with open('progress.csv','a') as f:
  out=csv.writer(f)
  if f.tell()==0:out.writerow('elapsed_s,attempt_id,candidate_id,event,solver_objective,verified_objective,best_verified_objective,verification_status,artifact'.split(','))
  out.writerow([t if t is not None else elapsed(),a,c,ev,obj,v,best() or '',status,path])
def best():
 return int(Path('best').read_text().split()[0]) if Path('best').exists() else None
def submit(a,c,ts,obj='',t=None):
 with open('verify.lock','a') as lk:
  fcntl.flock(lk,fcntl.LOCK_EX)
  d=Path('validation')/c;d.mkdir()
  event(a,c,'found',obj,path=d/'solution.txt',t=t)
  vals=[l+(ts[y]-ts[x]-l)%60 for i,x,y,l,u,w in A]
  Path(d/'phases.json').write_text(json.dumps(ts))
  p=d/'solution.txt'
  p.write_text(''.join(f'{i}; {v}\n' for i,v in enumerate(vals,1)))
  rows=[tuple(map(int,s.split(';'))) for s in p.read_text().splitlines()]
  assert len(rows)==len(A) and len(dict(rows))==len(A)
  val=0
  for (i,x,y,l,u,w),(j,v) in zip(A,rows):
   assert i==j and l<=v<=u and (ts[y]-ts[x]-v)%60==0
   val+=w*(v-l)
  q=subprocess.run([inp/'verification',inp/'R2L2.txt',p],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  t2=elapsed()
  (d/'verify.log').write_bytes(q.stdout)
  ok=q.returncode==0 and b'Timetable is feasible.' in q.stdout and b'Infeasibility' not in q.stdout and f'Objective is {val}\n'.encode() in q.stdout and (obj=='' or abs(obj-val)<.01)
  event(a,c,'verification_complete',obj,val if ok else '','passed' if ok else 'failed',d/'verify.log',t2)
  assert ok,(q.stdout[-200:],val,obj)
  if best() is None or val<best():
   for name in ['solution.txt','verify.log','phases.json']: shutil.copyfile(d/name,name+'.new');os.replace(name+'.new',name)
   Path('best.new').write_text(f'{val} {c}\n');os.replace('best.new','best')
   event(a,c,'best_updated',obj,val,'passed','solution.txt')
  print(elapsed(),c,val,best(),flush=True)
  return val
