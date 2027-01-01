import time, csv, json, re, subprocess, shutil, os, sys, collections, math
from pathlib import Path
T0=1798628435.041
def elapsed(): return round(time.time()-T0,3)
def log(a,**kw):
 with open("decision_log.jsonl","a") as f: print(json.dumps(dict(attempt_id=a,elapsed_s=elapsed(),**kw)),file=f)
def dump(path,data):
 path=Path(path); tmp=path.with_suffix('.tmp'); tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n'); tmp.replace(path)
inst='../inputs/R2L3.txt'
lp='../inputs/R2L3_OpenLinTim_cb_ip_slack.lp'
E=[tuple(map(int,l.split(';'))) for l in open(inst) if l[0].isdigit()]
n=max(max(x,y) for i,x,y,l,h,w in E)
def phases(d,all_arcs=True):
 adj=[[] for _ in range(n+1)]
 for i,x,y,l,h,w in E:
  if all_arcs or h-l<59:
   adj[x].append((y,d[i])); adj[y].append((x,-d[i]))
 p=[None]*(n+1); k=0
 for u in range(1,n+1):
  if p[u]!=None:continue
  k+=1; p[u]=0; q=[u]
  for x in q:
   for y,t in adj[x]:
    val=(p[x]+t)%60
    if p[y]==None:q.append(y);p[y]=val
    assert p[y]==val,(x,y)
 return p,k
def check(path):
 rows=[tuple(map(int,l.split(';'))) for l in open(path)]
 assert sorted(i for i,t in rows)==list(range(1,len(E)+1))
 d=dict(rows)
 assert all(l<=d[i]<=h for i,x,y,l,h,w in E)
 p,k=phases(d)
 return dict(activities=len(d),components=k,vertices=n,period=60,objective=sum(w*(d[i]-l) for i,x,y,l,h,w in E))
def official(path,out):
 r=subprocess.run(['../inputs/verification',inst,str(path)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=900)
 Path(out).write_bytes(r.stdout)
 t=elapsed(); m=re.search(rb'Objective is (-?\d+)',r.stdout)
 return t,int(m[1]) if m and not r.returncode and b'Timetable is feasible.' in r.stdout and b'Infeasibility' not in r.stdout else None
def best():
 return json.load(open('best.json')) if Path('best.json').exists() else {}
def candidate(a,c,d,obj=None,found=None):
 found=elapsed() if found==None else found
 v=Path('validation')/c;v.mkdir(exist_ok=True)
 b=best().get('objective')
 def row(t,event,status='',z=None):
  with open('progress.csv','a') as f:csv.writer(f).writerow([t,a,c,event,obj,z,b,status,str(v)])
 if not (v/'solution.txt').exists():row(found,'found')
 path=v/'solution.txt';path.write_text(''.join(f'{i}; {d[i]}\n' for i,*_ in E))
 r=check(path);dump(v/'check.json',r)
 t,z=official(path,v/'verify.log')
 ok=z==r['objective'] and (obj==None or abs(z-obj)<0.01)
 row(t,'verified','passed' if ok else 'failed',z)
 print(c,found,t,z,ok,flush=True)
 if ok and (b==None or z<b):
  b=z;shutil.copyfile(path,'solution.txt');shutil.copyfile(v/'verify.log','verify.log')
  dump('best.json',dict(candidate=c,attempt=a,found=found,verified=t,objective=z))
  row(elapsed(),'best_updated','passed',z)
 return ok
if __name__=='__main__':
 a='forest'
 log(a,reason='Set all restrictive arcs to lower bounds, propagate phases; width 59 accepts every residue.',period=60)
 p,k=phases({i:l for i,x,y,l,h,w in E},False)
 d={i:l+(p[y]-p[x]-l)%60 for i,x,y,l,h,w in E}
 candidate(a,a+'01',d)
 log(a,hard_components=k,result=best())
