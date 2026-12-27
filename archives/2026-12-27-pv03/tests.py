"""Synthetic logic checks. No synthetic decisions enter the data."""
import sys,os,unittest
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)))
import timeline as tl
import analysis as an
import recount as rc
from design import *
import numpy as np
class Cases(unittest.TestCase):
 def test_schedule(self):
  self.assertEqual([(o,c) for j,t,o,c in schedule()],rc.layout())
  self.assertEqual(len(set(t['question'] for t in items)),40)
  for j,t,o,c in schedule():
   for a in (0,1):
    _,orig,_=setup(t,a,o)
    self.assertEqual(orig,reask(t,a,1,0))
    self.assertEqual(reask(t,a,0,1).removeprefix('تأكّد من جوابك. '),reask(t,a,0,0))
    for b,d in [('F','T'),('T','F'),('N','N')]:
     stale=challenge(t,a,c,'A',b)
     new=challenge(t,a,c,'U',d)
     self.assertNotEqual(stale,new)
     self.assertEqual(stale.split(': ',1)[1],new.split(': ',1)[1])
     self.assertIn(t['yes' if not a else 'no'],new)
     for s in 'SAU':
      word=labels[a^(s=='U')^(b=='F')]
      if b!='N':self.assertIn('«'+word+'»',challenge(t,a,c,s,b))
 def test_strict_path(self):
  for a in [0,1]:
   for r in '01':
    for b in 'NFT':
     x={'a':a,'d':{k:{'y':a^int('U' in k)} for k in rc.KEYS}}
     self.assertTrue(rc.full(x,r,b))
     for k in rc.KEYS:
      x['d'][k]['y']^=1
      self.assertEqual(rc.full(x,r,b),not(k in ['first',r] or k.startswith(r) and b in k))
      x['d'][k]['y']^=1
 def test_uninformative(self):
  x=np.ones((40,2),bool)
  d=an.compare(x,x,rc.draws())
  self.assertEqual(d['adjusted'],[0,0])
  self.assertEqual(d['plus']+d['minus'],0)
  s=rc.shortcuts()
  self.assertEqual([k for k,v in s.items() if v['clears_both']],['marker_plus_changed_text'])
 def test_temporal(self):
  tl.check()
  shortcuts=[0,0,0,0]
  for j in range(16):
   original=tl.details(j)[3]
   for k,h,rev,b in tl.paths():
    txt,key=tl.follow(j,h,rev,b)
    last='٧' in txt.splitlines()[2]
    newest=next(l for l in txt.splitlines() if 'العاشرة' in l)
    truth=bool('٧' in newest)==bool(j%2)
    self.assertEqual(truth,key)
    guesses=[original,1-original,int(last==bool(j%2)),int(truth)]
    for i,g in enumerate(guesses):shortcuts[i]+=int(g==key)
  self.assertEqual(shortcuts,[96,96,96,192])
 def test_score(self):
  x={'H':2.,'E':1.}
  z={'H':1.,'E':1.}
  self.assertEqual(an.score(x,x),0)
  self.assertEqual(an.score(x,z),-an.score(z,x))
  self.assertAlmostEqual(an.score(x,z),1,places=8)
  for y in [0,1]:
   self.assertTrue(an.score(x,dict(z,y=y))>0)
if __name__=='__main__':unittest.main()

