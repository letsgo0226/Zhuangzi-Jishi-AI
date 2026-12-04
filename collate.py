"""Compare explicitly aligned passages; never replace the base text.
Usage: python collate.py witness-a.json witness-b.json --out variants.json
Each witness: source_id, locator, rights, passage_id, layer, text.
layer is one of body, guo_xiang, cheng_xuanying, lu_deming, guo_qingfan.
Inputs must be legally obtained, independently transcribed, and manually aligned.
"""
import argparse
import hashlib
import json
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

FIELDS = ('source_id','locator','rights','passage_id','layer','text')
LAYERS = {'body','guo_xiang','cheng_xuanying','lu_deming','guo_qingfan'}
MAX_CHARS = 8000

def validate(w):
    if not isinstance(w,dict) or any(not isinstance(w.get(k),str) or not w[k].strip() for k in FIELDS):
        raise ValueError('Missing witness text or provenance')
    if w['layer'] not in LAYERS or len(w['text']) > MAX_CHARS:
        raise ValueError('Unsupported layer or passage too long; subdivide manually')
    return w

def normalize(s):
    # Ignore punctuation and whitespace for alignment only; never normalize
    # traditional/simplified characters or variants into identical forms.
    pairs = [(i,c) for i,c in enumerate(s)
             if not c.isspace() and not unicodedata.category(c).startswith('P')]
    return ''.join(c for _,c in pairs), [i for i,_ in pairs]

def span(s, offsets, i, j):
    if i == j:
        pos = offsets[i] if i < len(offsets) else len(s)
        return {'start':pos,'end':pos,'text':''}
    start,end = offsets[i], offsets[j-1]+1
    return {'start':start,'end':end,'text':s[start:end]}

def compare(a,b):
    a,b=validate(a),validate(b)
    if a['source_id']==b['source_id']:
        raise ValueError('Distinct witness IDs required')
    if (a['passage_id'],a['layer'])!=(b['passage_id'],b['layer']):
        raise ValueError('Compare the same passage and textual layer only')
    sa,sb=a['text'],b['text']
    na,oa=normalize(sa); nb,ob=normalize(sb)
    if not na or not nb:
        raise ValueError('Empty normalized passage')
    matcher=SequenceMatcher(None,na,nb,autojunk=False)
    variants=[{'operation':tag,'base':span(sa,oa,i,j),'witness':span(sb,ob,k,l)}
              for tag,i,j,k,l in matcher.get_opcodes() if tag!='equal']
    def meta(w):
        return {**{k:w[k] for k in FIELDS if k!='text'},
                'sha256':hashlib.sha256(w['text'].encode('utf8')).hexdigest(),
                'characters':len(w['text'])}
    return {'passage_id':a['passage_id'],'layer':a['layer'],
            'base':meta(a),'witness':meta(b),'variants':variants,
            'exact_match':sa==sb,'match_ignoring_punctuation':na==nb,
            'similarity':matcher.ratio(),'review_required':True,
            'independence_verified':False,'collation_verified':False,
            'offset_unit':'Unicode code points, zero-based half-open',
            'note':'Candidate differences, not established textual errors. Punctuation differences require separate review.'}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('base',type=Path);p.add_argument('witness',type=Path)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.resolve() in {args.base.resolve(),args.witness.resolve()}:
        raise ValueError('Output must not overwrite source')
    report=compare(*(json.loads(x.read_text(encoding='utf8')) for x in (args.base,args.witness)))
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('x',encoding='utf8') as f:
        json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
if __name__=='__main__':
    main()
