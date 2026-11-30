"""Candidate public-domain transcription adapter for 數位經典.
Site statement: https://www.chineseclassic.com/about
Ancient books are distinguished from modern site articles. No claim of
independent legal or textual verification; owner approval remains required.
"""
import re
from layers import diagnostics
from urllib.parse import urljoin,urlparse
import requests
from bs4 import BeautifulSoup
BASE='https://www.chineseclassic.com/content/438'
RIGHTS='https://www.chineseclassic.com/about'
PREFACES=['王先謙莊子集釋序','郭象莊子序','經典釋文序錄','成玄英莊子序']
NUM='一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 十六 十七 十八 十九 二十 二十一 二十二 二十三 二十四 二十五 二十六 二十七 二十八 二十九 三十 三十一 三十二 三十三'.split()
TITLES='逍遙遊 齊物論 養生主 人間世 德充符 大宗師 應帝王 駢拇 馬蹄 胠篋 在宥 天地 天道 天運 刻意 繕性 秋水 至樂 達生 山木 田子方 知北遊 庚桑楚 徐無鬼 則陽 外物 寓言 讓王 盜跖 說劍 漁父 列御寇 天下'.split()
KEYS=[f'序{i+1}' for i in range(4)]+[f'{i+1:02}' for i in range(33)]
def check_url(url):
    u=urlparse(url)
    if u.scheme!='https' or u.netloc!='www.chineseclassic.com' or not re.fullmatch(r'/content/\d+',u.path) or u.query or u.fragment:
        raise ValueError('Unexpected source URL')
    return url
def fetch_html(url):
    check_url(url)
    with requests.get(url,timeout=(10,40),allow_redirects=False,stream=True,
                      headers={'User-Agent':'Zhuangzi-study-edition/0.7 (single-page scholarly research)'}) as r:
        r.raise_for_status()
        if r.status_code!=200 or 'text/html' not in r.headers.get('Content-Type','').lower():
            raise ValueError('Unexpected source response')
        data=bytearray()
        for chunk in r.iter_content(65536):
            data.extend(chunk)
            if len(data)>12_000_000:raise ValueError('Source response too large')
    return data.decode('utf-8-sig')
def catalog(html):
    aliases={t:k for k,t in zip(KEYS[:4],PREFACES)}
    for k,t,n in zip(KEYS[4:],TITLES,NUM):
        label=t+'第'+n
        aliases[label]=k
        aliases[label.replace('徐無鬼','徐无鬼').replace('列御寇','列禦寇')]=k
    out={}
    for a in BeautifulSoup(html,'html.parser').find_all('a',href=True):
        label=re.sub(r'\s+','',a.get_text())
        k=aliases.get(label)
        if k is None: continue
        url=check_url(urljoin(BASE,a['href']))
        if k in out and out[k]!=url:raise ValueError('Conflicting chapter URLs: '+k)
        out[k]=url
    if set(out)!=set(KEYS) or len(set(out.values()))!=37:
        raise ValueError('Incomplete or ambiguous catalog: '+str(sorted(set(KEYS)-set(out))))
    return out
def text_rows(html):
    soup=BeautifulSoup(html,'html.parser')
    # Strictly select the Drupal book-body field, never entire website body.
    roots=soup.select('.field-name-body .field-item, .field--name-body .field__item')
    if len(roots)!=1:raise ValueError('Cannot unambiguously locate book body')
    body=roots[0]
    if body.select('script,style,iframe,form'):raise ValueError('Unexpected non-book content in body')
    for t in body.select('br,hr'):t.replace_with('\n')
    for t in body.select('p,h1,h2,h3,div,li,blockquote,section'):t.append('\n')
    rows=[re.sub(r'\s+',' ',x).strip() for x in body.get_text().splitlines() if x.strip()]
    if sum(map(len,rows))<100:raise ValueError('Source section unexpectedly short')
    return rows
if __name__=='__main__':
    import json,time
    urls=catalog(fetch_html(BASE));time.sleep(2)
    rows=text_rows(fetch_html(urls['01']))
    report=diagnostics(rows)
    # Report metadata even on failure; do not print the unapproved source text.
    report.update({'catalog_sections':len(urls),'first_chapter_url':urls['01'],
        'source_status':'uncollated candidate','published_text':False})
    print(json.dumps(report,ensure_ascii=False),flush=True)
    required={'guo_xiang_candidate','cheng_xuanying_candidate','lu_deming_candidate','guo_qingfan_candidate'}
    if not required<=set(report['marker_counts']):
        raise ValueError('Expected annotation markers not found; inspect diagnostic counts')
