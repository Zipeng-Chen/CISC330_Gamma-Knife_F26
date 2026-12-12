import base64
import json
import math
import struct
import tempfile
import unittest
from pathlib import Path

from .geometry import ISOCENTER, ORIGIN, prepare_beam
from .scene import from_trace, load_scene


def fixture_trace(focus=ORIGIN):
    """Independent synthetic lines. The real scene is a separate acceptance check."""
    cols = {a:[] for a in "xyz"}
    for i in range(201):
        phi, theta = i*2.4, (i+.5)*math.pi/402
        outward = (math.sin(theta)*math.cos(phi), math.sin(theta)*math.sin(phi), math.cos(theta))
        for axis, p, v in zip("xyz", focus, outward):
            cols[axis].extend((p+200*v, p, None))
    return dict(type="scatter3d", **cols)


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

    def test_fixture_convergence(self):
        beams = from_trace(fixture_trace(),ORIGIN,axes=(80,80,80))
        for b in beams:
            self.assertAlmostEqual(math.hypot(*b.direction),1)
            self.assertAlmostEqual(math.hypot(*b.entry),80)
            self.assertAlmostEqual(b.coordinates(ORIGIN)[1],0)

    def test_html_and_encoded_array(self):
        trace = fixture_trace(ISOCENTER)
        raw = b"".join(struct.pack("<d", math.nan if x is None else x) for x in trace["x"])
        trace["x"] = {"bdata":base64.b64encode(raw).decode(), "dtype":"f8"}
        html = '<script>Plotly.newPlot("plot",'+json.dumps([{}]*21+[trace])+',{});</script>'
        with tempfile.TemporaryDirectory(dir=".") as tmp:
            path = Path(tmp)/"scene.html"
            path.write_text(html,encoding="utf-8")
            beams = load_scene(path)
            self.assertEqual([b.id for b in beams],list(range(1,202)))
            for b in beams:
                self.assertAlmostEqual(b.coordinates(ISOCENTER)[1],0)
                self.assertAlmostEqual(sum((x/a)**2 for x,a in zip(b.entry,(80,100,80))),1)

    def test_incomplete_trace(self):
        with self.assertRaisesRegex(ValueError,"201"):
            from_trace(dict.fromkeys("xyz",[]))
