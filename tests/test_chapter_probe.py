import unittest
from build import make_classic_record
from chapter_probe import verify_rows,verify_html
from html import escape

class ChapterProbeTests(unittest.TestCase):
    def test_preserve_rows_and_offsets(self):
        text='北冥有魚。'*30+'〖注〗'+'注曰。'*30
        rec=make_classic_record('01','https://www.chineseclassic.com/content/443','<div class="field-name-body"><div class="field-item"><p>'+text+'</p></div></div>')
        verify_rows(rec)
        self.assertEqual(''.join(s['text'] for s in rec['segments']),text)
        rec['segments'][0]['source_offset']=1
        with self.assertRaises(ValueError):verify_rows(rec)
    def test_html_roundtrip(self):
        r={'segments':[{'text':'魚。'}]}
        self.assertEqual(verify_html(r,'<p class="source"><ruby>魚<rt>ㄩˊ</rt></ruby>。</p>'),1)
        with self.assertRaises(ValueError):verify_html(r,'<p class="source"><ruby>鳥<rt>ㄋㄧㄠˇ</rt></ruby>。</p>')
    def test_missing_ruby(self):
        with self.assertRaises(ValueError):verify_html({'segments':[{'text':'魚'}]},'<p class="source">魚</p>')
