import unittest
from beam_geometry.geometry import ORIGIN, prepare_beam
from beam_geometry.scene import from_trace
from beam_geometry.test_geometry import fixture_trace
from .dose import DoseModel, all_dose, masked_dose, one_dose, rate_row


class DoseTests(unittest.TestCase):
    def setUp(self):
        self.model = DoseModel(.01,10,
            lambda d: d/20 if d<=20 else max(0,1-(d-20)/200),
            lambda r: max(0,1-r/10))
        self.top = prepare_beam(1,(0,0,200),ORIGIN)
        self.beams = [self.top,prepare_beam(2,(200,0,0),ORIGIN)]

    def test_single(self):
        self.assertAlmostEqual(one_dose(self.top,ORIGIN,True,self.model),.07)
        self.assertAlmostEqual(one_dose(self.top,(3,4,20),True,self.model),.04)

    def test_no_contribution(self):
        self.assertEqual(one_dose(self.top,ORIGIN,False,self.model),0)
        for p in ((0,0,81),(0,0,-81),(20,0,0)):
            self.assertEqual(one_dose(self.top,p,True,self.model),0)

    def test_sum(self):
        for ids,gy in [(set(),0),({1},.07),({2},.07),({1,2},.14)]:
            self.assertAlmostEqual(all_dose(self.beams,ORIGIN,ids,self.model),gy)

    def test_fixture_and_cache(self):
        beams = from_trace(fixture_trace(),ORIGIN,axes=(80,80,80))
        row = rate_row(beams,ORIGIN,self.model)
        for ids in [{b.id for b in beams}, {2,8,9},set()]:
            direct = all_dose(beams,ORIGIN,ids,self.model)
            self.assertAlmostEqual(direct,.07*len(ids))
            self.assertAlmostEqual(masked_dose(row,beams,ids,10),direct)
            self.assertAlmostEqual(masked_dose(row,beams,ids,20),2*direct)
