"""公版古籍注音草稿；不宣稱校勘或翻譯完成。"""
import argparse, hashlib, json, re, subprocess, time
from pathlib import Path
from urllib.parse import urljoin, urlparse
from html import escape
from bs4 import BeautifulSoup
import requests
import classic_source
from layers import split_row, DISPLAY, diagnostics
BASE='https://ancient-china-books.github.io/zhuangzijishi/'
TITLES='逍遙遊 齊物論 養生主 人間世 德充符 大宗師 應帝王 駢拇 馬蹄 胠篋 在宥 天地 天道 天運 刻意 繕性 秋水 至樂 達生 山木 田子方 知北遊 庚桑楚 徐無鬼 則陽 外物 寓言 讓王 盜跖 說劍 漁父 列御寇 天下'.split()
NUM='一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 十六 十七 十八 十九 二十 二十一 二十二 二十三 二十四 二十五 二十六 二十七 二十八 二十九 三十 三十一 三十二 三十三'.split()
PREFACES=['莊子集釋序','郭象莊子序','經典釋文序錄','成玄英莊子序']
KEYS=[f'序{i+1}' for i in range(4)]+[f'{i+1:02}' for i in range(33)]
LABELS=dict(zip(KEYS,PREFACES+TITLES))
VOLUMES={'all':KEYS,'inner':KEYS[:11],'outer':KEYS[11:26],'misc':KEYS[26:]}
VOLUME_LABELS={'all':'全本合訂','inner':'上冊・序錄及內篇','outer':'中冊・外篇','misc':'下冊・雜篇'}
HAN=re.compile(r'[\u3400-\u9fff\U00020000-\U000323af]')
BPM=re.compile(r'[ㄅ-ㄩˊˇˋ˙]+')
def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def save(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def load(p): return json.loads(p.read_text(encoding='utf8'))
def fetch(url):
 u=urlparse(url)
 if u.scheme!='https' or u.netloc!=urlparse(BASE).netloc or not u.path.startswith('/zhuangzijishi/'): raise ValueError('非預期來源網址')
 r=requests.get(url,timeout=40,allow_redirects=False,headers={'User-Agent':'Zhuangzi-study-edition/0.1 (single-page scholarly draft)'})
 r.raise_for_status()
 if r.status_code!=200 or len(r.content)>12_000_000: raise ValueError('來源回應異常')
 return r.content.decode('utf-8-sig')
def index(html):
 out={}
 for a in BeautifulSoup(html,'html.parser').find_all('a',href=True):
  s=re.sub(r'\s+','',a.get_text())
  k=next((KEYS[i] for i,t in enumerate(PREFACES) if s==t),None)
  m=re.search(r'第([一二三四五六七八九十]+)$',s)
  if m and m[1] in NUM:k=f'{NUM.index(m[1])+1:02}'
  if k:
   u=urljoin(BASE,a['href']);
   if k in out and out[k]!=u:raise ValueError('重複篇章 '+k)
   out[k]=u
 if set(out)!=set(KEYS):raise ValueError(f'目錄缺項：{set(KEYS)-set(out)}')
 if len(set(out.values()))!=37:raise ValueError('目錄網址重複')
 return out
def extract(html):
 s=BeautifulSoup(html,'html.parser'); b=s.body
 if not b:raise ValueError('無正文')
 for t in b.select('script,style,nav,header,footer'):t.decompose()
 # 保留正文與古注疏順序及文字，不將現代校記誤認為古注。
 for t in b.select('br,hr'):t.replace_with('\n')
 for t in b.select('p,h1,h2,h3,div,li,blockquote,section'):t.append('\n')
 rows=[re.sub(r'\s+',' ',r).strip() for r in b.get_text().splitlines() if r.strip()]
 if sum(map(len,rows))<100:raise ValueError('內容異常短，停止匯入')
 return rows
def segment(rows):
 out=[]
 for row in rows:
  while len(row)>420:
   cut=max(row.rfind(c,0,421) for c in '。！？；')+1
   if cut<80:cut=420
   out.append(row[:cut]);row=row[cut:]
  if row:out.append(row)
 return out
def make_record(k,url,html):
 rows=extract(html); parts=segment(rows)
 assert ''.join(parts)==''.join(rows)
 return {'key':k,'title':LABELS[k],'source':url,'source_sha256':digest(html),'segments':[{'id':f'{k}-{i:04}-{digest(t)[:12]}','text':t} for i,t in enumerate(parts,1)]}
def make_classic_record(k,url,html):
 if k not in KEYS:raise ValueError('未知篇章')
 classic_source.check_url(url)
 rows=classic_source.text_rows(html);info=diagnostics(rows)
 if k.isdigit() and not info['marker_counts']:raise ValueError('篇章缺少古注標記；停止保存')
 parts=[]
 for row_no,row in enumerate(rows,1):
  for span in split_row(row):
   cursor=span['start']
   for t in segment([span['text']]):
    parts.append({'text':t,'layer':span['layer'],'source_row':row_no,'source_offset':cursor})
    cursor+=len(t)
  if ''.join(x['text'] for x in parts if x['source_row']==row_no)!=row:
   raise ValueError('原文列還原失敗')
 if ''.join(x['text'] for x in parts)!=''.join(rows):raise ValueError('段落文字不一致')
 return {'key':k,'title':LABELS[k],'source':url,'source_sha256':digest(html),
         'source_rows_sha256':digest('\n'.join(rows)),'source_row_count':len(rows),
         'source_rights_statement':classic_source.RIGHTS,'source_status':'內容未經校對；底本版本及古注疏待影像核對',
         'layer_diagnostics':info,'segments':[dict(p,id=f'{k}-{i:04}-{digest(p["text"])[:12]}') for i,p in enumerate(parts,1)]}
def readings(text):
 chars=sorted(set(HAN.findall(text)))
 if not chars:return {}
 raw=subprocess.check_output(['uconv','-x','Han-Latin; Latin-Bopomofo'],input=('\n'.join(chars)+'\n').encode()).decode().splitlines()
 if len(raw)!=len(chars):raise ValueError('字音對齊失敗')
 return {c:b if BPM.fullmatch(b) else '待考' for c,b in zip(chars,raw)}
def run(state, out, fixture=False, offline=False, volume='all'):
 if volume not in VOLUMES: raise ValueError('未知分冊')
 if fixture and (offline or volume!='all'): raise ValueError('fixture 必須使用獨立測試資料夾')
 if volume!='all' and not offline: raise ValueError('分冊輸出只允許離線建置')
 selected=VOLUMES[volume]
 state.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
 src=state/'sources'; src.mkdir(exist_ok=True)
 if fixture:
  for p in src.glob('*.json'):
   old=load(p)
   if not str(old.get('source','')).startswith('fixture:'): raise ValueError('拒絕覆蓋非測試底本')
  h='<html><body><h1>逍遙遊第一</h1><p>北冥有魚，其名為鯤。鯤之大，不知其幾千里也。</p><p>化而為鳥，其名為鵬。鵬之背，不知其幾千里也；怒而飛，其翼若垂天之雲。</p><p>是鳥也，海運則將徙於南冥。南冥者，天池也。齊諧者，志怪者也。至人無己，神人無功，聖人無名。</p></body></html>'
  save(src/'01.json',make_record('01','fixture:局部測試非全篇',h))
 elif not offline:
  missing=[k for k in KEYS if not (src/f'{k}.json').exists()]
  if missing:
   urls=classic_source.catalog(classic_source.fetch_html(classic_source.BASE));time.sleep(2);k=missing[0]
   rec=make_classic_record(k,urls[k],classic_source.fetch_html(urls[k]))
   save(src/f'{k}.json',rec)
 records=[]
 for k in selected:
  p=src/f'{k}.json'
  if not p.exists(): continue
  rec=load(p)
  if rec.get('key')!=k or rec.get('title')!=LABELS[k]: raise ValueError('底本篇章標識不一致：'+k)
  if not fixture and str(rec.get('source','')).startswith('fixture:'): raise ValueError('測試底本不可進入正式分冊')
  if not rec.get('segments'): raise ValueError('底本無段落：'+k)
  for i,seg in enumerate(rec['segments'],1):
   if not isinstance(seg.get('text'),str) or not seg['text'].strip() or seg.get('id')!=f'{k}-{i:04}-{digest(seg["text"])[:12]}':
    raise ValueError('底本段落識別碼不一致：'+k)
  records.append(rec)
 missing_sections=[k for k in selected if k not in {r['key'] for r in records}]
 trans=state/'translations'; trans.mkdir(exist_ok=True)
 queue=[]; unknown={}; layer_counts={}; approved=0; drafted=0; total=0
 css='''@page{size:A4;margin:19mm 17mm 19mm}body{font-family:"Noto Serif CJK TC",serif;color:#202b28;font-size:12pt;line-height:1.7}h1,h2{color:#31584e}h1{break-before:page;font-size:22pt}h1:first-of-type{break-before:auto}.meta{font-size:9pt;color:#52615d;overflow-wrap:anywhere}p{margin:0.4em 0}ruby{ruby-position:over}rt{font-size:8pt;color:#46665d} .source{line-height:2.6;overflow-wrap:anywhere}.note{border-left:2px solid #96aaa2;padding-left:10px;font-size:11pt}.pending{color:#80582f;font-size:9pt}'''
 body=['<h1>莊子集釋｜'+VOLUME_LABELS[volume]+'｜自動注音研讀初稿</h1>'+('<p class="pending">局部測試樣本，非全篇。</p>' if fixture else '')+'<p>尚未完成校勘。所有機器注音均待人工覆核；未填寫的今譯或註釋不以生成文字冒充。古注及校記依電子來源原次序保留，尚未獨立核對。序錄及三十三篇分別計算。</p>']
 body.append('<h2>篇目與收錄狀態</h2><ul>'+''.join('<li>'+escape(LABELS[k])+('（未收錄）' if k in missing_sections else '（已有底本，待校）')+'</li>' for k in selected)+'</ul>')
 for rec in records:
  body.append(f'<h1>{escape(rec["title"])}</h1><p class="meta">來源：{escape(rec["source"])}<br>SHA-256：{rec["source_sha256"]}</p>')
  if rec.get('source_rights_statement'):
   body.append('<p class="meta">來源聲明：'+escape(rec['source_rights_statement'])+'；'+escape(rec.get('source_status','待校'))+'</p>')
  r=readings(''.join(s['text'] for s in rec['segments']))
  for s in rec['segments']:
   total+=1; sid=s['id']; text=s['text']; a=trans/f'{sid}.json'; d=load(a) if a.exists() else {}
   layer=s.get('layer','unclassified');layer_counts[layer]=layer_counts.get(layer,0)+1
   valid=d.get('source_text_sha256')==digest(text) and all(isinstance(d.get(x),str) and d[x].strip() for x in ('translation','notes'))
   if valid:drafted+=1
   reviewed=valid and d.get('reviewed') is True and isinstance(d.get('reviewer'),str) and d['reviewer'].strip()
   if reviewed:approved+=1
   if not reviewed:queue.append({'id':sid,'source_text_sha256':digest(text),'text':text,'layer':layer,'status':'待覆核' if valid else '待今譯及註釋'})
   tokens=[]
   for c in text:
    if c in r:
     b=r[c];tokens.append(f'<ruby>{escape(c)}<rt>{escape(b)}</rt></ruby>')
     if b=='待考':unknown[c]=unknown.get(c,0)+1
    else:tokens.append(escape(c))
   body.append(f'<p class="meta">段落 {sid}｜{escape(DISPLAY.get(layer,"歸屬待辨"))}</p><p class="source">{"".join(tokens)}</p>')
   if valid:body.append(f'<div class="note"><p>白話今譯（{"已標記覆核" if reviewed else "初稿"}）：{escape(d["translation"])}</p><p>註釋：{escape(d["notes"])}</p></div>')
   else:body.append('<p class="pending">白話今譯與現代註釋：尚待編寫。</p>')
 report={'source_sections':len(records),'chapters':0 if fixture else sum(x['key'].isdigit() for x in records),'expected_chapters':sum(k.isdigit() for k in selected),'volume':volume,'missing_sections':missing_sections,'source_coverage_complete':not fixture and not missing_sections,'segments':total,'candidate_layer_counts':layer_counts,'attribution_verified':False,'translation_drafts':drafted,'translation_review_marked':approved,'unresolved_readings':unknown,'all_readings_reviewed':False,'collation_verified':False,'final_edition':False,'fixture':fixture}
 save(out/'progress.json',report);save(out/'translation-queue.json',queue)
 (out/'draft.html').write_text('<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>莊子集釋｜注音初稿</title><style>'+css+'</style><body>'+''.join(body)+'</body></html>',encoding='utf8')
 print(json.dumps(report,ensure_ascii=False))
 return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--state',type=Path,default=Path('state'));p.add_argument('--out',type=Path,default=Path('out'));p.add_argument('--fixture',action='store_true');p.add_argument('--offline',action='store_true');p.add_argument('--volume',choices=VOLUMES,default='all');a=p.parse_args();run(a.state,a.out,a.fixture,a.offline,a.volume)
