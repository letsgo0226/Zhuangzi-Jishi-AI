import unittest
from batch import plan,record
from translate import sha

def entry(i,status='待今譯及註釋'):
    t='北冥有魚。'+str(i);h=sha(t)
    return dict(id=f'01-{i:04}-{h[:12]}',text=t,source_text_sha256=h,status=status)
class BatchTests(unittest.TestCase):
    def test_skip_review_and_blocked(self):
        a,b,c=entry(1),entry(2),entry(3,'待覆核')
        selected,r=plan([a,b,c],{a['id']:3})
        self.assertEqual(selected,[b]);self.assertEqual(r['blocked'],[a['id']])
        self.assertEqual(r['review_pending'],1);self.assertFalse(r['final_edition'])
    def test_fair_order_and_limit(self):
        q=[entry(i) for i in range(1,7)]
        selected,_=plan(q,{q[0]['id']:1},limit=4)
        self.assertEqual(selected,q[1:5])
    def test_record_partial(self):
        a,b=entry(1),entry(2)
        self.assertEqual(record([a,b],{'created':[a['id']],'failed':[{'id':b['id']}]},{a['id']:2}),{b['id']:1})
    def test_foreign_result(self):
        with self.assertRaises(ValueError):record([entry(1)],{'created':[entry(2)['id']]},{})
    def test_review_is_not_final(self):
        _,r=plan([entry(1,'待覆核')],{})
        self.assertTrue(r['draft_generation_done']);self.assertFalse(r['final_edition'])
