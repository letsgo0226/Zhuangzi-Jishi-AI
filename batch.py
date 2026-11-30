"""Plan bounded daily batches and keep durable failure counts; no review claims."""
import argparse,json
from pathlib import Path
from build import load,save,digest
from translate import checked_item

MAX_FAILURES=3
def plan(queue, failures, limit=4):
    if not 1<=limit<=8: raise ValueError('limit')
    if not isinstance(queue,list) or not isinstance(failures,dict): raise ValueError('state')
    items=[]; blocked=[]; pending=0; review=0; seen=set()
    for i in queue:
        sid,_,_=checked_item(i)
        if sid in seen:raise ValueError('duplicate ID')
        seen.add(sid)
        if i.get('status')=='待覆核': review+=1;continue
        n=failures.get(sid,0)
        if not isinstance(n,int) or n<0:raise ValueError('invalid failure count')
        pending+=1
        if n>=MAX_FAILURES:blocked.append(sid)
        else:items.append(i)
    items.sort(key=lambda i:(failures.get(i['id'],0),i['id']))
    return items[:limit],{'pending':pending,'review_pending':review,'blocked':blocked,'eligible':len(items),'draft_generation_done':pending==0,'final_edition':False}

def record(selected,report,failures):
    ids={checked_item(i)[0] for i in selected}
    created=report.get('created',[]); failed=report.get('failed',[])
    if not isinstance(created,list) or not isinstance(failed,list):raise ValueError('report schema')
    bad=[x['id'] for x in failed]
    if len(set(created+bad))!=len(created+bad) or not set(created+bad)<=ids:
        raise ValueError('report IDs inconsistent')
    out=dict(failures)
    for sid in created:out.pop(sid,None)
    for sid in bad:out[sid]=out.get(sid,0)+1
    # Infrastructure timeouts are not evidence that individual text is invalid.
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['plan','record'])
    p.add_argument('--state',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    path=a.state/'translation-failures.json'
    failures=load(path) if path.exists() else {}
    if a.mode=='plan':
        selected,summary=plan(load(a.out/'translation-queue.json'),failures)
        save(a.out/'batch-input.json',selected)
        save(a.out/'batch-plan.json',summary)
        print(json.dumps(summary,ensure_ascii=False))
    else:
        selected=load(a.out/'batch-input.json')
        report=load(a.out/'inference-report.json')
        save(path,record(selected,report,failures))
if __name__=='__main__':main()
