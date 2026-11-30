import unittest
from layers import split_row,diagnostics
class LayerTests(unittest.TestCase):
    def test_reconstruct_and_nested_markers(self):
        text='北冥有魚。〖一〗〖 注 〗注曰。◎ 慶 藩 案考證。〖疏〗疏曰。'
        spans=split_row(text)
        self.assertEqual(''.join(s['text'] for s in spans),text)
        self.assertEqual([s['layer'] for s in spans],['unclassified','guo_xiang_candidate','guo_qingfan_candidate','cheng_xuanying_candidate'])
        for s in spans:self.assertEqual(text[s['start']:s['end']],s['text'])
    def test_unmarked_is_not_claimed_body(self):
        self.assertEqual(split_row('未標記文字')[0]['layer'],'unclassified')
    def test_markers_with_spaces(self):
        d=diagnostics(['〖釋 文〗音義','◎又案某說','〖校〗異字'])
        self.assertEqual(d['marker_counts'],{'lu_deming_candidate':1,'editorial_candidate':2})
        self.assertFalse(d['attribution_verified'])
    def test_empty(self):
        self.assertEqual(split_row(''),[])
