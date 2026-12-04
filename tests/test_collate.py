import unittest
from collate import compare

def witness(source, text, layer='body', passage='01-test'):
    return dict(source_id=source, locator='synthetic test only', rights='synthetic fixture', passage_id=passage, layer=layer, text=text)

class CollationTests(unittest.TestCase):
    def test_variant_and_offsets(self):
        a=witness('A','北冥有魚。')
        b=witness('B','北溟有魚。')
        r=compare(a,b)
        self.assertEqual(len(r['variants']),1)
        v=r['variants'][0]
        self.assertEqual(v['base'],dict(start=1,end=2,text='冥'))
        self.assertEqual(v['witness']['text'],'溟')
        self.assertFalse(r['collation_verified'])
        self.assertTrue(r['review_required'])
    def test_punctuation(self):
        r=compare(witness('A','北冥，有魚。'),witness('B','北冥有魚！'))
        self.assertTrue(r['match_ignoring_punctuation'])
        self.assertFalse(r['exact_match'])
    def test_insertion(self):
        r=compare(witness('A','有魚'),witness('B','有大魚'))
        self.assertEqual(r['variants'][0]['operation'],'insert')
        self.assertEqual(r['variants'][0]['witness']['text'],'大')
    def test_layers(self):
        with self.assertRaises(ValueError):
            compare(witness('A','有魚'),witness('B','有魚','guo_xiang'))
    def test_distinct_sources(self):
        with self.assertRaises(ValueError):
            compare(witness('A','有魚'),witness('A','有魚'))
    def test_no_missing_provenance(self):
        a=witness('A','有魚')
        del a['rights']
        with self.assertRaises(ValueError):
            compare(a,witness('B','有魚'))
    def test_passage_mismatch(self):
        with self.assertRaises(ValueError):
            compare(witness('A','有魚'),witness('B','有魚',passage='02-test'))
if __name__=='__main__':
    unittest.main()
