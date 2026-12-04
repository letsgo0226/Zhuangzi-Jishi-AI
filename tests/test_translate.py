import json
import tempfile
import unittest
from pathlib import Path
from translate import draft, run, sha

MODEL='a'*64
def item(text='北冥有魚。',idx=1):
    h=sha(text)
    return dict(id=f'01-{idx:04}-{h[:12]}',text=text,source_text_sha256=h)
def infer(system,user):
    return json.dumps(dict(translation='北方大海有魚。',notes='冥：大海。'),ensure_ascii=False)

class TranslateTests(unittest.TestCase):
    def test_draft_provenance(self):
        i=item()
        d=draft(i,infer,MODEL)
        self.assertEqual(d['source_text_sha256'],i['source_text_sha256'])
        self.assertEqual(d['model_sha256'],MODEL)
        self.assertFalse(d['reviewed'])
    def test_hash_mismatch(self):
        i=item();i['text']='異文'
        with self.assertRaises(ValueError):draft(i,infer,MODEL)
    def test_review_injection(self):
        with self.assertRaises(ValueError):
            draft(item(),lambda s,u:'{"translation":"譯","notes":"注","reviewed":true}',MODEL)
    def test_invalid_json(self):
        with self.assertRaises(ValueError):
            draft(item(),lambda s,u:'不是 JSON',MODEL)
    def test_no_overwrite_and_limit(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);i=item();j=item('化而為鳥。',2)
            target=p/(i['id']+'.json')
            target.write_text('previous review',encoding='utf8')
            r=run([i,j],p,infer,MODEL,1)
            self.assertEqual(r['created'],[j['id']])
            self.assertEqual(target.read_text(encoding='utf8'),'previous review')
    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError):run([item(),item()],Path(t),infer,MODEL,1)
    def test_bad_model_hash(self):
        with self.assertRaises(ValueError):draft(item(),infer,'invalid')
if __name__=='__main__':unittest.main()
