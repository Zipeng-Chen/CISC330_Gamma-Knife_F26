import unittest
import numpy as np
from .tables import DIAMETER, HALF_LIFE_YEARS, effective_rate, tables


class ProfileTests(unittest.TestCase):
    def test_decay(self):
        self.assertEqual(effective_rate(years=0), .01)
        self.assertAlmostEqual(effective_rate(years=HALF_LIFE_YEARS), .005)
        self.assertAlmostEqual(effective_rate(), .007587117875, places=11)

    def test_depth(self):
        for step in (1,3.7,25):
            daf, _ = tables(spacing=step)
            np.testing.assert_allclose(daf([-1,0,10,20,80,120,200,201]),[0,.5,.75,1,.7,.5,.1,0])
            self.assertLessEqual(np.diff(daf.mm).max(), step+1e-10)

    def test_radius(self):
        self.assertEqual(DIAMETER,30)
        for diameter in (28,30,32):
            _, rdf = tables(diameter,spacing=2.3)
            np.testing.assert_allclose(rdf(np.array([0,.25,.375,.5,.75,1])*diameter),[1,1,.75,.5,0,0])

    def test_invalid(self):
        for spacing in [0,-1,np.nan]:
            with self.assertRaises(ValueError):
                tables(spacing=spacing)