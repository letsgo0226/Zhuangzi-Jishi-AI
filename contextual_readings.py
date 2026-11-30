"""Contextual candidate readings; not a certified classical pronunciation lexicon."""
import re
from collections import Counter
RULES=(
    ('小知不及大知',{1:'ㄓˋ',5:'ㄓˋ'},'https://kangchan.video.nccu.edu.tw/media/77','https://dict.revised.moe.edu.tw/dictView.jsp?ID=7585'),
    ('奚以知其然也',{2:'ㄓ'},'https://www.chineseclassic.com/content/443','https://dict.revised.moe.edu.tw/dictView.jsp?ID=7585'),
    ('未數數然也',{1:'ㄕㄨㄛˋ',2:'ㄕㄨㄛˋ'},'https://www.chineseclassic.com/content/443','https://dict.revised.moe.edu.tw/dictView.jsp?ID=133534'),
    ('搶榆枋',{0:'ㄑㄧㄤ'},'https://www.chineseclassic.com/content/443','https://dict.revised.moe.edu.tw/dictView.jsp?ID=6560'),
    ('槍榆枋',{0:'ㄑㄧㄤ'},'https://www.chineseclassic.com/content/443','https://dict.revised.moe.edu.tw/dictView.jsp?ID=6563'),
)
# Non-exhaustive review priority, never a claim that other characters are unambiguous.
PRIORITY=set('知數搶槍為行樂好惡分當稱長重復說解乘著與屬卒舍間朝相王難任降少要夫將傳觀食衣見')
def contextual(row,baseline,chapter):
    overrides={}
    if chapter=='01':
        for phrase,positions,ancient,modern in RULES:
            for match in re.finditer(re.escape(phrase),row):
                for offset,reading in positions.items():
                    p=match.start()+offset
                    val=(reading,ancient,modern)
                    if p in overrides and overrides[p]!=val:raise ValueError('Conflicting reading candidates')
                    overrides[p]=val
    out=[]
    for i,c in enumerate(row):
        if c not in baseline:continue
        if i in overrides:
            reading,ancient,modern=overrides[i]
            status='context_candidate'
            sources=[ancient,modern]
        else:
            reading=baseline[c];sources=[]
            status='priority_review' if c in PRIORITY or reading=='待考' else 'machine_unreviewed'
        out.append({'offset':i,'character':c,'reading':reading,'status':status,'sources':sources,'reviewed':False})
    return out
