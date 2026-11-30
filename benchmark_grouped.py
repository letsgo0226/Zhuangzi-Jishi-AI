"""Compare individual vs grouped inference on same eight actual short passages.
Only aggregate metrics leave runner. No drafts, no source text are published.
"""
import argparse,json,time
from pathlib import Path
from build import make_classic_record,digest
from classic_source import BASE,catalog,fetch_html
from translate import draft,file_sha,HEX
from grouped_translation import groups,group_drafts,PAIR

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--model',type=Path,required=True);p.add_argument('--sha256',required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if a.out.exists() or not HEX.fullmatch(a.sha256) or file_sha(a.model)!=a.sha256:
        raise ValueError('Output or model verification failed')
    urls=catalog(fetch_html(BASE));time.sleep(2)
    rec=make_classic_record('01',urls['01'],fetch_html(urls['01']))
    candidates=[dict(id=s['id'],text=s['text'],source_text_sha256=digest(s['text']),layer=s['layer'])
                for s in rec['segments'] if 15<=len(s['text'])<=50]
    # Eight fixed-order short passages, no success-based selection.
    q=candidates[:8]
    if len(q)!=8:raise ValueError('Insufficient test samples')
    from llama_cpp import Llama
    model=Llama(model_path=str(a.model),n_ctx=4096,n_threads=2,n_gpu_layers=0,seed=42,verbose=False)
    def infer(system,user,schema):
        model.reset()
        r=model.create_chat_completion(messages=[{'role':'system','content':system},{'role':'user','content':user}],
            temperature=0,max_tokens=1536,response_format={'type':'json_object','schema':schema})
        if r['choices'][0].get('finish_reason')!='stop':raise ValueError('Truncated')
        return r['choices'][0]['message']['content']
    metrics={}
    for method,blocks in [('individual',[[x] for x in q]),('grouped',list(groups(q)))]:
        started=time.monotonic();passed=0;calls=0;failed=0
        for block in blocks:
            calls+=1
            try:
                if method=='individual':
                    rows=[draft(block[0],lambda s,u:infer(s,u,PAIR),a.sha256)]
                else:rows=group_drafts(block,infer,a.sha256)
                passed+=len(rows)
            except (ValueError,RuntimeError,KeyError,IndexError):
                failed+=len(block)
        elapsed=time.monotonic()-started
        metrics[method]={'attempted':len(q),'format_passed':passed,'failed':failed,
                         'calls':calls,'seconds':round(elapsed,3),
                         'valid_drafts_per_minute':round(60*passed/max(elapsed,0.001),3)}
        # Preserve partial diagnostic evidence even if next phase fails.
        a.out.write_text(json.dumps({'sample_segments':len(q),'metrics':metrics,
            'semantic_quality_verified':False,'published_text':False,'production_changed':False},
            ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps(metrics))
    if any(v['format_passed']!=len(q) for v in metrics.values()):raise SystemExit(2)
if __name__=='__main__':main()
