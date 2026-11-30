"""Conservative marker-based candidate layers. No attribution is certified."""
import re
from collections import Counter
LABELS={'注':'guo_xiang_candidate','註':'guo_xiang_candidate','疏':'cheng_xuanying_candidate',
        '釋文':'lu_deming_candidate','释文':'lu_deming_candidate','校':'editorial_candidate'}
DISPLAY={'guo_xiang_candidate':'郭象注候選','cheng_xuanying_candidate':'成玄英疏候選',
         'lu_deming_candidate':'陸德明釋文候選','guo_qingfan_candidate':'郭慶藩案語候選',
         'editorial_candidate':'校記候選','unclassified':'原文／歸屬待辨'}
MARK=re.compile(r'[〖〔【［\[]\s*(注|註|疏|釋\s*文|释\s*文|校)\s*[〗〕】］\]]|◎\s*(?:慶|庆)\s*藩\s*[案按]|◎\s*又\s*[案按]')
def split_row(row):
    out=[]; cursor=0; layer='unclassified'
    for m in MARK.finditer(row):
        if m.start()>cursor:out.append({'text':row[cursor:m.start()],'layer':layer,'start':cursor,'end':m.start()})
        label=m.group(1)
        # An explicit 又案 may refer to the previous editor; do not infer its author.
        layer=LABELS[re.sub(r'\s+','',label)] if label else ('guo_qingfan_candidate' if '藩' in m.group() else 'editorial_candidate')
        cursor=m.start()
    if cursor<len(row):out.append({'text':row[cursor:],'layer':layer,'start':cursor,'end':len(row)})
    if ''.join(x['text'] for x in out)!=row:raise ValueError('Layer reconstruction failed')
    return out

def diagnostics(rows):
    counts=Counter(); spans=Counter()
    for row in rows:
        for m in MARK.finditer(row):
            label=m.group(1)
            counts[LABELS[re.sub(r'\s+','',label)] if label else ('guo_qingfan_candidate' if '藩' in m.group() else 'editorial_candidate')]+=1
        for x in split_row(row):spans[x['layer']]+=1
    return {'rows':len(rows),'characters':sum(map(len,rows)),'marker_counts':dict(counts),
            'candidate_spans':dict(spans),'attribution_verified':False}
