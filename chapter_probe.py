"""End-to-end real chapter probe in ephemeral storage; public summary only."""
import argparse, json, re, subprocess, sys, time
from pathlib import Path
from bs4 import BeautifulSoup
from build import make_classic_record, run, save, load, digest, HAN
from classic_source import BASE, catalog, fetch_html

def verify_rows(record):
    rows={}
    for s in record['segments']:
        n=s['source_row'];row=rows.setdefault(n,[])
        if sum(map(len,row))!=s['source_offset']:
            raise ValueError('Source offset mismatch')
        row.append(s['text'])
    if list(rows)!=list(range(1,record['source_row_count']+1)):
        raise ValueError('Source row sequence mismatch')
    if digest('\n'.join(''.join(x) for x in rows.values()))!=record['source_rows_sha256']:
        raise ValueError('Source row digest mismatch')

def verify_html(record,html):
    p=BeautifulSoup(html,'html.parser')
    source=p.select('p.source')
    expected=record['segments']
    if len(source)!=len(expected):raise ValueError('HTML segment count mismatch')
    readings=0
    for el,s in zip(source,expected):
        rts=el.select('rt')
        readings+=len(rts)
        if len(rts)!=len(HAN.findall(s['text'])):raise ValueError('HTML reading coverage mismatch')
        for rt in rts:rt.decompose()
        if el.get_text()!=s['text']:raise ValueError('HTML source text round-trip mismatch')
    return readings

def prepare(root):
    if root.exists():raise ValueError('Use an unused temporary directory')
    root.mkdir(parents=True)
    urls=catalog(fetch_html(BASE));time.sleep(2)
    rec=make_classic_record('01',urls['01'],fetch_html(urls['01']))
    verify_rows(rec)
    if sum(len(s['text']) for s in rec['segments'])<20000:
        raise ValueError('First chapter source unexpectedly short')
    save(root/'state/sources/01.json',rec)
    run(root/'state',root/'out',offline=True)
    q=load(root/'out/translation-queue.json')
    # One unclassified passage and one clearly marked commentary span.
    picked=[]
    for condition in (lambda x:x['layer']=='unclassified',lambda x:x['layer']=='guo_xiang_candidate'):
        picked.append(next(x for x in q if condition(x) and 15<=len(x['text'])<=100))
    save(root/'out/probe-input.json',picked)

def finish(root,summary):
    rec=load(root/'state/sources/01.json')
    verify_rows(rec)
    progress=run(root/'state',root/'out',offline=True)
    n=verify_html(rec,(root/'out/draft.html').read_text(encoding='utf8'))
    subprocess.run([sys.executable,str(Path(__file__).with_name('render.py')),str(root/'out')],check=True,timeout=240)
    pdf=root/'out/draft.pdf'
    meta=subprocess.check_output(['pdfinfo',str(pdf)],text=True)
    pages=int(re.search(r'^Pages:\s+(\d+)',meta,re.M)[1])
    if pages<2 or pdf.stat().st_size<1000:raise ValueError('Invalid PDF')
    # Rasterize two endpoints for structural render sanity; not a visual review.
    for page in (1,pages):
        subprocess.run(['pdftoppm','-f',str(page),'-l',str(page),'-r','72','-png','-singlefile',str(pdf),str(root/f'page-{page}')],check=True,timeout=60)
        if (root/f'page-{page}.png').stat().st_size<1000:raise ValueError('Empty raster')
    result={'source':rec['source'],'source_rows':rec['source_row_count'],'source_chars':sum(len(s['text']) for s in rec['segments']),
        'segments':len(rec['segments']),'candidate_layer_counts':progress['candidate_layer_counts'],
        'source_rows_sha256':rec['source_rows_sha256'],'html_exact_roundtrip':True,
        'ruby_readings':n,'unresolved_reading_types':len(progress['unresolved_readings']),
        'translation_drafts':progress['translation_drafts'],'translation_review_marked':progress['translation_review_marked'],
        'pdf_pages':pages,'pdf_bytes':pdf.stat().st_size,'pdf_raster_endpoints_ok':True,
        'visual_review_completed':False,'collation_verified':False,'attribution_verified':False,
        'full_chapter_translation_complete':False,'final_edition':False,'published_text':False}
    save(summary,result);print(json.dumps(result,ensure_ascii=False),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['prepare','finish'])
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--summary',type=Path,default=Path('chapter-probe-summary.json'))
    a=p.parse_args()
    if a.mode=='prepare':prepare(a.root)
    else:finish(a.root,a.summary)
