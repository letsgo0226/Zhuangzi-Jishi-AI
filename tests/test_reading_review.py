import unittest
from reading_review import validate_decisions,ancient_clues
class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.e=dict(chapter='01',source_row=1,offset=2,character='知',source_row_sha256='a'*64,
                    reading='ㄓ',status='priority_review',reviewed=False)
        self.d=dict(self.e,reading='ㄓˋ',reviewer='external-reviewer',reason='文義為智慧',
                    evidence=[{'locator':'古注位置','reason':'古義'},{'locator':'辭典位置','reason':'現代字音'}])
    def test_decision_never_self_certifies(self):
        r=validate_decisions([self.e],[dict(self.d,reviewed=True)])[0]
        self.assertEqual(r['reading'],'ㄓˋ')
        self.assertFalse(r['reviewed'])
    def test_stale_or_duplicate(self):
        for d in ([dict(self.d,source_row_sha256='b'*64)],[self.d,self.d]):
            with self.assertRaises(ValueError):validate_decisions([self.e],d)
    def test_invalid_reading_or_evidence(self):
        for d in (dict(self.d,reading='zhi'),dict(self.d,evidence=[]),dict(self.d,reviewer='')):
            with self.assertRaises(ValueError):validate_decisions([self.e],[d])
    def test_clues_not_modern_decisions(self):
        r=ancient_clues({'segments':[dict(id='test',layer='lu_deming_candidate',text='音智。居良反。',source_row=2,source_offset=3)]})
            self.assertEqual(len(r),2)
        self.assertTrue(all(x['modern_reading'] is None for x in r))
