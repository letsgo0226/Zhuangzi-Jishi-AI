"""Occurrence-level local pronunciation review. Never self-certifies human review."""
import argparse, json, re
from pathlib import Path
from collections import Counter
from build import digest, readings, HAN, load
from phonetic_edition import source_rows
from contextual_readings import contextual

BPM=re.compile(r'[ㄅ-ㄩ]{1,3}[ˊˇˋ]?|˙[ㄅ-ㄩ]{1,3}')
def make_ledger(rec):
    rows=source_rows(rec)
    baseline=readings(''.join(rows))
    entries=[]
    for n,row in enumerate(rows,1):
        for e in contextual(row,baseline,rec['key']):
            entries.append(dict(e,chapter=rec['key'],source_row=n,
                source_row_sha256=digest(row),reviewed=False))
    return entries

def key(e):
    return (e['chapter'],e['source_row'],e['offset'],e['character'],e['source_row_sha256'])

def validate_decisions(entries, decisions):
    """Validate an externally supplied decision, not the reviewer's actual identity."""
    index={key(e):e for e in entries}
    if len(index)!=len(entries):raise ValueError('Duplicate source occurrences')
    seen=set(); output=[]
    for d in decisions:
        k=key(d)
        if k not in index or k in seen:raise ValueError('Unknown, stale, or duplicate occurrence')
        seen.add(k)
        if not isinstance(d.get('reading'),str) or not BPM.fullmatch(d['reading']):
            raise ValueError('Invalid Bopomofo syntax')
        if not isinstance(d.get('reviewer'),str) or not d['reviewer'].strip():
            raise ValueError('Missing reviewer declaration')
        ev=d.get('evidence')
        if not isinstance(ev,list) or len(ev)<2 or not all(isinstance(x,dict) and
            isinstance(x.get('locator'),str) and x['locator'].strip() and
            isinstance(x.get('reason'),str) and x['reason'].strip() for x in ev):
            raise ValueError('Two documented evidence entries required')
        if len({x['locator'] for x in ev})<2:raise ValueError('Distinct source locators required')
        if not isinstance(d.get('reason'),str) or not d['reason'].strip():
            raise ValueError('Missing contextual justification')
        output.append(dict(index[k],reading=d['reading'],status='external_decision_candidate',
                           reviewer=d['reviewer'],evidence=ev,reason=d['reason'],reviewed=False))
    return output

def ancient_clues(rec):
    """Extract local candidate evidence from explicitly marked historical commentary.
    Regex hits do not resolve the headword, historical phonology, or modern reading.
    """
    result=[]
    for s in rec['segments']:
        if s.get('layer')!='lu_deming_candidate':continue
        for m in re.finditer(r'(?:音[\u3400-\u9fff]|[\u3400-\u9fff]{2}[反切])',s['text']):
            result.append({'segment_id':s['id'],'source_row':s['source_row'],
                'source_offset':s['source_offset']+m.start(),'clue':m.group(),
                'status':'historical_evidence_candidate','modern_reading':None})
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--record',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--decisions',type=Path)
    a=p.parse_args()
    if a.out.exists():raise ValueError('Refuse overwrite')
    rec=load(a.record); entries=make_ledger(rec)
    decisions=validate_decisions(entries,load(a.decisions)) if a.decisions else []
    report={'chapter':rec['key'],'source_rows_sha256':rec['source_rows_sha256'],
            'reading_occurrences':len(entries),'statuses':dict(Counter(e['status'] for e in entries)),
            'externally_supplied_decisions':len(decisions),'independent_review_verified':False,
            'entries':entries,'decision_candidates':decisions,'historical_clues':ancient_clues(rec)}
    with a.out.open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
    print(json.dumps({k:v for k,v in report.items() if k not in ('entries','decision_candidates','historical_clues')},ensure_ascii=False))
if __name__=='__main__':main()
