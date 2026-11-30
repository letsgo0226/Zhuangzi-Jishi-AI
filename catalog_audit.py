"""Read-only catalog inventory: metadata only, no text redistribution."""
import argparse, json, math, time
from pathlib import Path
from build import make_classic_record, KEYS, LABELS
from classic_source import BASE, catalog, fetch_html
from chapter_probe import verify_rows

def inventory(urls, get=fetch_html, delay=2):
    results=[]
    for key in KEYS:
        try:
            rec=make_classic_record(key,urls[key],get(urls[key]))
            verify_rows(rec)
            results.append({'key':key,'title':LABELS[key],'url':urls[key],
                'characters':sum(len(s['text']) for s in rec['segments']),
                'segments':len(rec['segments']),'rows':rec['source_row_count'],
                'row_sha256':rec['source_rows_sha256'],
                'markers':rec['layer_diagnostics']['marker_counts'],'status':'extracted'})
        except Exception as e:
            results.append({'key':key,'title':LABELS[key],'status':'failed','error_type':type(e).__name__})
        if delay:time.sleep(delay)
    return results

def summarize(results):
    ok=[r for r in results if r['status']=='extracted']
    n=sum(r['segments'] for r in ok)
    return {'expected_sections':len(KEYS),'extracted_sections':len(ok),
            'extracted_chapters':sum(r['key'].isdigit() for r in ok),
            'characters':sum(r['characters'] for r in ok),'segments':n,
            'minimum_successful_daily_batches_at_four_segments':math.ceil(n/4),
            'all_sections_extracted':len(ok)==len(KEYS) and {r['key'] for r in ok}==set(KEYS),
            'translation_complete':False,'collation_verified':False,'published_text':False,
            'sections':results}

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if a.out.exists():raise SystemExit('Refuse overwrite')
    urls=catalog(fetch_html(BASE));time.sleep(2)
    report=summarize(inventory(urls))
    a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps({k:v for k,v in report.items() if k!='sections'},ensure_ascii=False))
    if not report['all_sections_extracted']:raise SystemExit(2)
