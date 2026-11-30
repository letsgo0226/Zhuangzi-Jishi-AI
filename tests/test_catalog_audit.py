import unittest
from catalog_audit import summarize, inventory
from build import KEYS
class CatalogAuditTests(unittest.TestCase):
    def test_partial_not_complete(self):
        r=summarize([dict(key='01',status='extracted',segments=9,characters=50)])
        self.assertEqual(r['minimum_successful_daily_batches_at_four_segments'],3)
        self.assertFalse(r['all_sections_extracted'])
        self.assertFalse(r['translation_complete'])
    def test_all_keys_required(self):
        items=[dict(key=k,status='extracted',segments=1,characters=10) for k in KEYS]
        self.assertTrue(summarize(items)['all_sections_extracted'])
        self.assertFalse(summarize(items[:-1]+items[:1])['all_sections_extracted'])
    def test_failure_is_recorded(self):
        def fail(url):raise TimeoutError()
        rows=inventory(dict.fromkeys(KEYS,'https://www.chineseclassic.com/content/443'),get=fail,delay=0)
        self.assertEqual(len(rows),37)
        self.assertTrue(all(r['status']=='failed' for r in rows))
