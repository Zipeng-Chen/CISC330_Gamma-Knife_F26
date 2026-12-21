import math
import unittest
from .geometry import ISOCENTER, ORIGIN, prepare_beam
from .directions import load_beams, validate


class GeometryTests(unittest.TestCase):
    def test_axes_and_skin(self):
        for i, length in enumerate((80,100,80)):
            source = [0,0,0]
            source[i] = 200
            b = prepare_beam(i, source, ORIGIN)
            self.assertEqual(b.direction[i], -1)
            self.assertAlmostEqual(b.entry[i], length)
            self.assertAlmostEqual(b.length, 2*length)

    def test_signed_depth_and_radius(self):
        b = prepare_beam(1,(0,0,200),ORIGIN)
        for p, expected in [(b.entry,(0,0)),((0,0,90),(-10,0)),((3,4,20),(60,5))]:
            depth, radial = b.coordinates(p)
            self.assertAlmostEqual(depth,expected[0])
            self.assertAlmostEqual(radial,expected[1])

    def test_oblique(self):
        b = prepare_beam(1,(200,0,200),ORIGIN)
        self.assertAlmostEqual(b.direction[0],-1/math.sqrt(2))
        self.assertAlmostEqual(b.entry[0],80/math.sqrt(2))
        self.assertAlmostEqual(b.coordinates((3,0,-3))[1],3*math.sqrt(2))

    def test_misses(self):
        for target in ((201,0,0),(200,1,0)):
            self.assertIsNone(prepare_beam(1,(200,0,0),target))
        self.assertIsNone(prepare_beam(1,(1,0,2),(1,0,0),axes=(1,1,1)))

    def test_invalid_geometry(self):
        for src,focus in [(ORIGIN,(0,0,1)),((200,0,0),(200,0,0))]:
            with self.assertRaises(ValueError):
                prepare_beam(1,src,focus)

    def test_workbook(self):
        beams = load_beams()
        self.assertEqual(len(beams), 201)
        for b in beams:
            self.assertAlmostEqual(math.hypot(*b.direction), 1)
            self.assertAlmostEqual(b.coordinates(ISOCENTER)[1], 0)
            self.assertGreater(b.coordinates(ISOCENTER)[0], 0)
            self.assertAlmostEqual(sum((x/a)**2 for x,a in zip(b.entry,(80,100,80))),1)

    def test_cardinal(self):
        beams = {b.id:b for b in load_beams()}
        c, s = math.cos(math.radians(21)), math.sin(math.radians(21))
        for key, u in zip(("C09","C19","C29","C39"),[(-c,0,-s),(0,-c,-s),(c,0,-s),(0,c,-s)]):
            self.assertLess(math.dist(beams[key].direction,u), 1e-12)

    def test_incomplete(self):
        with self.assertRaisesRegex(ValueError, "201"):
            validate([])
