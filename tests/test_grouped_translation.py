import unittest,json
from grouped_translation import groups,group_drafts
from translate import sha
def item(i,text):
    h=sha(text)
    return dict(id=f'01-{i:04}-{h[:12]}',text=text,source_text_sha256=h)
def fake(s,u,sc):
    return json.dumps({k:{'translation':'今譯','notes':'註釋'} for k in json.loads(u)})
class GroupedTests(unittest.TestCase):
    def test_limits(self):
        q=[item(i,'魚'*70) for i in range(1,7)]
        self.assertEqual([len(g) for g in groups(q)],[3,3])
    def test_hash_and_review(self):
        q=[item(1,'魚。'),item(2,'鳥。')]
        r=group_drafts(q,fake,'a'*64)
        self.assertEqual([x['segment_id'] for x in r],[x['id'] for x in q])
        self.assertEqual([x['source_text_sha256'] for x in r],[x['source_text_sha256'] for x in q])
        self.assertTrue(all(not x['reviewed'] for x in r))
    def test_reject_missing_and_extra(self):
        q=[item(1,'魚。'),item(2,'鳥。')]
        for obj in [{},{'1':{'translation':'今譯','notes':'註'}},{'1':{},'2':{},'3':{}}]:
            with self.assertRaises(ValueError):group_drafts(q,lambda *a:json.dumps(obj),'a'*64)
    def test_reject_injected_review(self):
        q=[item(1,'魚。')]
        with self.assertRaises(ValueError):
            group_drafts(q,lambda *a:'{"1":{"translation":"今譯","notes":"註","reviewed":true}}','a'*64)
    def test_no_duplicate(self):
        q=item(1,'魚。')
        with self.assertRaises(ValueError):list(groups([q,q]))
