import unittest
from unittest.mock import patch
from build import make_classic_record,HAN
from phonetic_edition import make_html,source_rows
class PhoneticEditionTests(unittest.TestCase):
    def record(self):
        rows=['北冥有魚。'*30,'〖注〗郭象曰。']
        rec=make_classic_record('01','https://www.chineseclassic.com/content/443',
            '<div class="field-name-body"><div class="field-item">'+''.join('<p>'+x+'</p>' for x in rows)+'</div></div>')
        return rec,rows
    def test_source_rows_and_ruby(self):
        rec,rows=self.record()
        self.assertEqual(source_rows(rec),rows)
        with patch('phonetic_edition.readings',return_value={c:'待考' for c in HAN.findall(''.join(rows))}):
            html,r=make_html(rec)
        self.assertEqual(r['ruby_count'],len(HAN.findall(''.join(rows))))
        self.assertEqual(r['rows'],2)
        self.assertIn('非白話譯註版',html)
    def test_bad_offset_rejected(self):
        rec,_=self.record()
        rec['segments'][0]['source_offset']=1
        with self.assertRaises(ValueError):source_rows(rec)
