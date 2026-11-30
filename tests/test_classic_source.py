import unittest
from classic_source import catalog, text_rows, check_url, PREFACES, TITLES, NUM, KEYS
class ClassicTests(unittest.TestCase):
    def test_catalog(self):
        names=PREFACES+[t+'第'+n for t,n in zip(TITLES,NUM)]
        names=[x.replace('徐無鬼','徐无鬼').replace('列御寇','列禦寇') for x in names]
        html=''.join(f'<a href="/content/{i+100}">{n}</a>' for i,n in enumerate(names))
        self.assertEqual(set(catalog(html)),set(KEYS))
        with self.assertRaises(ValueError):catalog(html+'<a href="/content/999">天下第三十三</a>')
    def test_url(self):
        for u in ['https://evil.example/content/1','https://www.chineseclassic.com/content/1?x=2','http://www.chineseclassic.com/content/1']:
            with self.assertRaises(ValueError):check_url(u)
    def test_body_only(self):
        body='天地玄黃。'*25
        rows=text_rows('<body>網站導覽<div class="field-name-body"><div class="field-item"><p>'+body+'</p><p>〖注〗古注。</p></div></div>頁尾</body>')
        self.assertEqual(''.join(rows),body+'〖注〗古注。')
    def test_fail_closed(self):
        with self.assertRaises(ValueError):text_rows('<body>'+'天地玄黃。'*40+'</body>')
