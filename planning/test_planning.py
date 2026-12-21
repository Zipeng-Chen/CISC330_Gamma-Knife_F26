import csv
import unittest
import numpy as np
from beam_geometry.geometry import ISOCENTER, ORIGIN, prepare_beam
from beam_geometry.directions import load_beams
from beam_safety.safety import PANELS, rank_beams
from dose_tables.tables import effective_rate, tables, DIAMETER
from point_dose.dose import DoseModel, one_dose, all_dose
from .analysis import OUT
from .field import Field, RX, SHELL_LIMIT, OAR_LIMIT, regions, SHELL_RADIUS


class PlanningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.beams = load_beams()
        cls.ranking = rank_beams(cls.beams,DIAMETER/2)
        cls.active = {r.beam_id for r in cls.ranking if r.initially_active}

    def test_hand_doses(self):
        top = prepare_beam(1,(0,0,200),ORIGIN)
        right = prepare_beam(2,(200,0,0),ORIGIN)
        model = DoseModel(effective_rate(),10,*tables())
        self.assertAlmostEqual(one_dose(top,ORIGIN,True,model),.053109825126)
        self.assertAlmostEqual(one_dose(top,(15,0,20),True,model),.030348471501)
        self.assertAlmostEqual(all_dose([top,right],ORIGIN,{1,2},model),.106219650252)
        self.assertEqual(one_dose(top,(15,0,80),True,model),0)

    def test_vectorized_matches_scalar(self):
        points = [ISOCENTER,(-30,65,10),(0,50,20),(-44,50,1),(-60,90,12)]
        model = DoseModel(effective_rate(),10,*tables())
        f = Field(self.beams)
        for ids in (self.active, {b.id for b in self.beams}, set()):
            minutes = np.array([10 if b.id in ids else 0 for b in self.beams])
            actual = f.dose(points,minutes,batch=2)
            expected = [all_dose(self.beams,p,ids,model) for p in points]
            np.testing.assert_allclose(actual, expected, atol=1e-11)

    def test_ranking_convergence(self):
        finer = rank_beams(self.beams, DIAMETER/2, panels=2*PANELS)
        self.assertEqual(len(self.active),122)
        self.assertEqual([r.beam_id for r in self.ranking],[r.beam_id for r in finer])
        self.assertLess(max(abs(a.overlap_mm3-b.overlap_mm3) for a,b in zip(self.ranking,finer)),.01)

    def test_saved_plan(self):
        with (OUT/"mask.csv").open() as file:
            mask = {r["beam_id"]:float(r["minutes"]) for r in csv.DictReader(file)}
        self.assertEqual({b for b,m in mask.items() if m},self.active)
        times = np.array([mask[b.id] for b in self.beams])
        f = Field(self.beams)
        p,o,s = regions(2.)
        np.testing.assert_allclose(np.linalg.norm(s-ISOCENTER,axis=1),SHELL_RADIUS)
        self.assertGreaterEqual(f.dose(p,times).min(),RX)
        self.assertLessEqual(f.dose(o,times).max(),OAR_LIMIT)
        self.assertLessEqual(f.dose(s,times).max(),SHELL_LIMIT)
        with (OUT/"extrema.csv").open() as file:
            for row in csv.DictReader(file):
                pos = [float(row[k+"_mm"]) for k in "xyz"]
                value = f.dose(pos,times)[0]
                self.assertAlmostEqual(value,float(row["dose_Gy"]),places=6)
                if row["quantity"]=="PTV_min":
                    self.assertGreaterEqual(value,RX)
                    self.assertLess(value*102.9/103.,RX)
                else:
                    self.assertLessEqual(value,OAR_LIMIT if row["quantity"]=="OAR_max" else SHELL_LIMIT)

    def test_saved_volume(self):
        with np.load(OUT/"dose_field.npz") as archive:
            axes = [archive[k+"_mm"] for k in "xyz"]
            grid = archive["dose_Gy"]
        self.assertEqual(grid.shape,tuple(map(len,axes)))
        loc = tuple(np.argmin(abs(a-x)) for a,x in zip(axes,ISOCENTER))
        self.assertAlmostEqual(grid[loc],76.041712,places=4)