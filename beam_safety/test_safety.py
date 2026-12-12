import math
import unittest
from beam_geometry.geometry import ORIGIN, prepare_beam
from .safety import overlap, rank_beams


class SafetyTests(unittest.TestCase):
    def setUp(self):
        self.top = prepare_beam(1,(0,0,200),ORIGIN)

    def test_sphere_inside_cylinder(self):
        self.assertAlmostEqual(overlap(self.top,6,ORIGIN,5),4*math.pi*125/3)

    def test_thin_coaxial_beam(self):
        expected = 4*math.pi*(125-64)/3
        self.assertAlmostEqual(overlap(self.top,3,ORIGIN,5,4096),expected,delta=.001)

    def test_tangent_and_outside(self):
        for center in ((8,0,0),(0,0,-100)):
            self.assertEqual(overlap(self.top,3,center,5),0)

    def test_clip_at_skin(self):
        self.assertAlmostEqual(overlap(self.top,6,self.top.entry,5),2*math.pi*125/3)

    def test_sorted_and_blocked(self):
        right = prepare_beam(2,(200,0,0),ORIGIN)
        rows = rank_beams([self.top,right],3,(0,0,20),5)
        self.assertEqual([r.beam_id for r in rows],[2,1])
        self.assertEqual([r.initially_active for r in rows],[True,False])

    def test_offset_convergence(self):
        v = overlap(self.top,3,(4,0,0),5,512)
        self.assertGreater(v,0)
        self.assertLess(v,overlap(self.top,3,ORIGIN,5))
        self.assertAlmostEqual(v,overlap(self.top,3,(4,0,0),5,1024),delta=.001)
