import csv
import tempfile
import unittest
from pathlib import Path

from beam_geometry.directions import load_beams
from beam_geometry.geometry import PTV_RADIUS
from .__main__ import export
from .safety import rank_beams


class ExportTests(unittest.TestCase):
    def test_export(self):
        beams = load_beams()
        ranking = rank_beams(beams, PTV_RADIUS)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"rank.csv"
            export(beams, ranking, path)
            with path.open() as f:
                rows = list(csv.DictReader(f))
        self.assertEqual([r["beam_id"] for r in rows], [r.beam_id for r in ranking])
        self.assertEqual(rows[0]["initially_active"], "1")
        self.assertEqual(rows[-1]["initially_active"], "0")