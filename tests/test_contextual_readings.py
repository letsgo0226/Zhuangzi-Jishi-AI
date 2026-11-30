import unittest
from contextual_readings import contextual
class ContextTests(unittest.TestCase):
    def test_distinguish_knowledge_from_wisdom(self):
        row='小知不及大知。奚以知其然也'
        results=[x for x in contextual(row,{'知':'ㄓ'},'01')]
        self.assertEqual([x['reading'] for x in results],['ㄓˋ','ㄓˋ','ㄓ'])
        self.assertTrue(all(not x['reviewed'] for x in results))
    def test_no_global_replacement(self):
        self.assertEqual(contextual('知道',{'知':'ㄓ'},'01')[0]['status'],'priority_review')
        self.assertEqual(contextual('小知不及大知',{'知':'ㄓ'},'02')[0]['reading'],'ㄓ')
    def test_count_and_evidence(self):
        r=contextual('未數數然也',{'數':'ㄕㄨˋ'},'01')
        self.assertEqual([x['reading'] for x in r],['ㄕㄨㄛˋ','ㄕㄨㄛˋ'])
        self.assertTrue(all(len(x['sources'])==2 for x in r))
    def test_unreviewed_default(self):
        self.assertEqual(contextual('魚',{'魚':'ㄩˊ'},'01')[0]['status'],'machine_unreviewed')
