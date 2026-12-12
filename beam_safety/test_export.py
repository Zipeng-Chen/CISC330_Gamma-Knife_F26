"""End-to-end check from a 201-line Plotly scene to a ranked CSV."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from beam_geometry.geometry import ISOCENTER
from beam_geometry.test_geometry import fixture_trace


class ExportTests(unittest.TestCase):
    def test_ranking_csv(self):
        with tempfile.TemporaryDirectory(dir=".") as tmp:
            scene = Path(tmp) / "scene.html"
            output = Path(tmp) / "ranking.csv"
            scene.write_text('Plotly.newPlot("scene",' + json.dumps(
                [{}]*21 + [fixture_trace(ISOCENTER)]) + ',{})', encoding="utf-8")
            subprocess.run([sys.executable, "-B", "-m", "beam_safety", str(scene),
                            "--radius-mm", "3", "--output", str(output)], check=True,
                           capture_output=True, text=True)
            with output.open(newline="", encoding="utf-8") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 201)
            self.assertEqual({int(r["beam_id"]) for r in rows}, set(range(1, 202)))
            volumes = [float(r["overlap_mm3"]) for r in rows]
            self.assertEqual(volumes, sorted(volumes))
            self.assertEqual({r["active"] for r in rows}, {"0", "1"})
            for row, volume in zip(rows, volumes):
                self.assertEqual(row["active"] == "1", volume == 0)
