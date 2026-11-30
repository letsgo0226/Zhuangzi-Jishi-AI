"""Local research draft: all ancient source layers and provisional Bopomofo.
No AI dependency, no network publication. Refuses to reuse an output directory.
"""
import argparse, hashlib, json, re, subprocess, time
from pathlib import Path
from html import escape
from bs4 import BeautifulSoup
from build import KEYS, LABELS, VOLUMES, readings, HAN, digest, make_classic_record
from classic_source import BASE, RIGHTS, catalog, fetch_html
from chapter_probe import verify_rows
from contextual_readings import contextual

CSS='''@page{size:A4;margin:20mm 17mm}body{font-family:"Noto Serif CJK TC",serif;font-size:12pt;line-height:2.4;color:#202b28}h1{font-size:23pt;line-height:1.4;color:#31584e}p{margin:0 0 0.65em}ruby{ruby-position:over}rt{font-size:8pt;color:#31584e}.meta{font-size:9pt;line-height:1.5;overflow-wrap:anywhere}.source{overflow-wrap:anywhere}.priority_review rt{color:#9A521C}.context_candidate rt{color:#245E86}'''
def source_rows(rec):
    verify_rows(rec)
    rows=[]
    for s in rec['segments']:
        n=s['source_row']
        if n>len(rows):rows.append('')
        rows[n-1]+=s['text']
    return rows

def make_html(rec):
    rows=source_rows(rec)
    table=readings(''.join(rows))
    body=[]; reading_counts={}; review=[]
    for row_no,row in enumerate(rows,1):
        entries=contextual(row,table,rec['key'])
        by_offset={x['offset']:x for x in entries}
        for e in entries:
            status=e['status'];reading_counts[status]=reading_counts.get(status,0)+1
            if status!='machine_unreviewed':review.append(dict(e,source_row=row_no,source_row_sha256=digest(row)))
        body.append('<p class="source">'+''.join(
            '<ruby class="'+by_offset[i]['status']+'">'+escape(c)+'<rt>'+escape(by_offset[i]['reading'])+'</rt></ruby>' if i in by_offset else escape(c)
            for i,c in enumerate(row))+'</p>')
    result=('<!doctype html><html lang="zh-Hant-TW"><meta charset="utf-8"><style>'+CSS+
            '</style><body><h1>莊子集釋｜'+escape(rec['title'])+
            '</h1><p class="meta">全層原文・現代注音初稿。保留底本古注、疏、釋文及校記原次序；機器注音未經人工校訂。藍色為有來源的語境候選，棕色為優先待考；其他字亦未覆核。非白話譯註版。</p>'+
            '<p class="meta">來源：'+escape(rec['source'])+'<br>來源聲明：'+escape(RIGHTS)+
            '<br>原文列 SHA-256：'+rec['source_rows_sha256']+'</p>'+''.join(body)+'</body></html>')
    # The HTML is lossless with respect to the extracted, whitespace-normalized rows.
    soup=BeautifulSoup(result,'html.parser')
    elements=soup.select('p.source')
    if len(elements)!=len(rows):raise ValueError('Row count mismatch')
    n=0
    for el,row in zip(elements,rows):
        rt=el.select('rt');n+=len(rt)
        if len(rt)!=len(HAN.findall(row)):raise ValueError('Missing ruby')
        for x in rt:x.decompose()
        if el.get_text()!=row:raise ValueError('Original text mismatch')
    return result,{'characters':sum(map(len,rows)),'rows':len(rows),'ruby_count':n,
                   'unresolved_reading_types':sum(v=='待考' for v in table.values()),
                   'source_row_sha256':rec['source_rows_sha256'],'reading_status_counts':reading_counts,'review_candidates':review}

def pdf_pages(path):
    info=subprocess.check_output(['pdfinfo',str(path)],text=True)
    m=re.search(r'^Pages:\s+(\d+)',info,re.M)
    if not m or int(m[1])<1:raise ValueError('Invalid PDF')
    return int(m[1])

def merge_checked(paths,dest):
    if not paths or dest.exists():raise ValueError('Merge input or output')
    total=sum(pdf_pages(x) for x in paths)
    subprocess.run(['pdfunite',*[str(x) for x in paths],str(dest)],check=True,timeout=600)
    if pdf_pages(dest)!=total:raise ValueError('Merged page count mismatch')
    return total

def file_sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def write_report(path,results,volumes):
    complete=({r['key'] for r in results if r['status']=='rendered'}==set(KEYS))
    report={'sections_expected':len(KEYS),'sections_rendered':sum(r['status']=='rendered' for r in results),
            'source_coverage_complete':complete,'sections':results,'volumes':volumes,
            'machine_readings_only':True,'readings_reviewed':False,'collation_verified':False,
            'translation_complete':False,'visual_review_completed':False,'final_edition':False,
            'published_text':False}
    path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    return report

def generate(out,summary,html_only=False):
    if out.exists() or summary.exists():raise ValueError('Use new output and summary paths')
    out.mkdir(parents=True)
    (out/'chapters').mkdir()
    results=[];volumes={}
    urls=catalog(fetch_html(BASE));time.sleep(2)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as w:
        browser=None if html_only else w.chromium.launch(args=['--no-sandbox'])
        try:
            for k in KEYS:
                record={'key':k,'title':LABELS[k]}
                try:
                    rec=make_classic_record(k,urls[k],fetch_html(urls[k]))
                    html,metrics=make_html(rec)
                    stem=out/'chapters'/k
                    stem.with_suffix('.reading-review.json').write_text(json.dumps(metrics.pop('review_candidates'),ensure_ascii=False,indent=2),encoding='utf8')
                    stem.with_suffix('.html').write_text(html,encoding='utf8')
                    if browser is not None:
                        page=browser.new_page()
                        try:
                            page.set_content(html,wait_until='load',timeout=60000)
                            page.evaluate('document.fonts.ready')
                            pdf=stem.with_suffix('.pdf')
                            page.pdf(path=str(pdf),prefer_css_page_size=True,display_header_footer=True,
                                     header_template='<span></span>',
                                     footer_template='<div style="width:100%;text-align:center;font-size:9px;color:#555">'+
                                     escape(LABELS[k])+'　<span class="pageNumber"></span> / <span class="totalPages"></span></div>',
                                     print_background=True)
                        finally:page.close()
                        record.update(pages=pdf_pages(pdf),pdf_bytes=pdf.stat().st_size,pdf_sha256=file_sha(pdf))
                    record.update(metrics,status='html_only' if html_only else 'rendered')
                except Exception as e:
                    record.update(status='failed',error_type=type(e).__name__)
                results.append(record)
                write_report(summary,results,volumes)
                time.sleep(2)
        finally:
            if browser is not None:browser.close()
    if not html_only:
        good={r['key'] for r in results if r['status']=='rendered'}
        for v in ('inner','outer','misc','all'):
            keys=VOLUMES[v]
            if not set(keys)<=good:
                volumes[v]={'status':'incomplete','missing':[k for k in keys if k not in good]}
                continue
            dest=out/(v+'.pdf')
            pages=merge_checked([out/'chapters'/(k+'.pdf') for k in keys],dest)
            volumes[v]={'status':'rendered','pages':pages,'bytes':dest.stat().st_size,'sha256':file_sha(dest)}
            if v!='all':
                for n in (1,pages):
                    raster=out/(v+'-sample-'+str(n))
                    subprocess.run(['pdftoppm','-f',str(n),'-l',str(n),'-r','72','-png','-singlefile',str(dest),str(raster)],check=True,timeout=90)
                    if raster.with_suffix('.png').stat().st_size<1000:raise ValueError('Empty raster')
                volumes[v]['raster_endpoints_ok']=True
            write_report(summary,results,volumes)
    return write_report(summary,results,volumes)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--summary',type=Path,required=True)
    p.add_argument('--local-draft-only',action='store_true',required=True,
                   help='No publication; verify source rights independently before sharing.')
    p.add_argument('--html-only',action='store_true')
    a=p.parse_args()
    r=generate(a.out,a.summary,a.html_only)
    print(json.dumps({k:v for k,v in r.items() if k!='sections'},ensure_ascii=False))
    if not a.html_only and not (r['source_coverage_complete'] and all(r['volumes'].get(v,{}).get('status')=='rendered' for v in ('inner','outer','misc','all'))):
        raise SystemExit(2)
