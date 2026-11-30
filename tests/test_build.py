import unittest
from build import index, KEYS, PREFACES, NUM, make_record, segment, readings
class Test(unittest.TestCase):
 def test_index(self):
  html=''.join(f'<a href="p{i}.html">{s}</a>' for i,s in enumerate(PREFACES+[f'篇第{n}' for n in NUM]))
  self.assertEqual(set(index(html)),set(KEYS))
  with self.assertRaises(ValueError):index('<a href="foo">天下第三十三</a>')
 def test_segment(self):
  row='天地玄黃。'*200
  p=segment([row]);self.assertEqual(''.join(p),row);self.assertTrue(all(len(x)<=420 for x in p))
 def test_record(self):
  s='北冥有魚。'*30
  r=make_record('01','fixture','<body><p>'+s+'</p></body>');self.assertEqual(''.join(x['text'] for x in r['segments']),s)
 def test_readings(self):
  self.assertEqual(readings('魚')['魚'],'ㄩˊ')
if __name__=='__main__':unittest.main()
