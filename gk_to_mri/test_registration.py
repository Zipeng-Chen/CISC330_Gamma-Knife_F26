import unittest
import numpy as np
from scipy.spatial.transform import Rotation
from .registration import fit, register, intersections, transform, OBSERVED


class RegistrationTests(unittest.TestCase):
    def test_annotation(self):
        h = register()
        np.testing.assert_allclose(h[:3,:3], Rotation.from_euler("x",10,degrees=True).as_matrix(),atol=3e-5)
        np.testing.assert_allclose(h[:3,3], 0, atol=.002)
        self.assertAlmostEqual(np.linalg.det(h[:3,:3]),1)
        for key, row in intersections(h).items():
            self.assertLess(np.linalg.norm(row-OBSERVED[key],axis=1).max(),.006)

    def test_translation_and_rotation(self):
        h = np.eye(4)
        h[:3,:3] = Rotation.from_euler("xyz",[4,-5,7],degrees=True).as_matrix()
        h[:3,3] = [1,-2,3]
        np.testing.assert_allclose(register(intersections(h)),h,atol=1e-10)
        p = [1,0,0]
        np.testing.assert_allclose(transform(h,p)-transform(h,p,True), h[:3,3])

    def test_degenerate(self):
        line = np.arange(9).reshape(3,3)
        with self.assertRaises(ValueError):
            fit(line,line)