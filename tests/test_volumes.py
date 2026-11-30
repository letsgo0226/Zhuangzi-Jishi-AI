import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from build import VOLUMES, KEYS, LABELS, make_record, save
from export_volumes import export

class VolumeTests(unittest.TestCase):
    def test_partition(self):
        self.assertEqual(VOLUMES['inner']+VOLUMES['outer']+VOLUMES['misc'],KEYS)
        self.assertEqual([sum(k.isdigit() for k in VOLUMES[v]) for v in ('inner','outer','misc')],[7,15,11])
    def test_offline_export_and_missing(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t); state=root/'state'; out=root/'out'
            for k in ('01','08','23'):
                save(state/'sources'/f'{k}.json',make_record(k,'synthetic:nonfixture-test','<body><p>'+'天地玄黃。'*25+'</p></body>'))
            with patch('build.fetch',side_effect=AssertionError('network forbidden')), patch('build.readings',return_value={}):
                reports=export(state,out,render=False)
            self.assertEqual([reports[k]['chapters'] for k in ('inner','outer','misc','all')],[1,1,1,3])
            for r in reports.values():
                self.assertFalse(r['source_coverage_complete'])
                self.assertFalse(r['final_edition'])
                self.assertTrue(r['missing_sections'])
            self.assertNotIn(LABELS['08'],(out/'inner'/'draft.html').read_text())
            self.assertIn(LABELS['08'],(out/'outer'/'draft.html').read_text())
    def test_fixture_rejection(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);state=root/'state'
            save(state/'sources'/'01.json',make_record('01','fixture:test','<body><p>'+'天地玄黃。'*25+'</p></body>'))
            with self.assertRaisesRegex(ValueError,'測試底本'):
                export(state,root/'out',render=False)
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);(root/'state'/'sources').mkdir(parents=True);(root/'out').mkdir();(root/'out'/'old.txt').write_text('keep')
            with self.assertRaises(ValueError):export(root/'state',root/'out',render=False)
            self.assertEqual((root/'out'/'old.txt').read_text(),'keep')
