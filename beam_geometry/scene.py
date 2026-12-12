"""Read numeric coordinates from a Plotly HTML export without running JavaScript."""
import base64
import json
import math
import re
import struct
from pathlib import Path

from .geometry import HEAD_AXES, ISOCENTER, ORIGIN, prepare_beam

CALL = re.compile(r"""Plotly\.newPlot\(\s*["'][^"']+["']\s*,\s*(?=\[)""")
FORMATS = {"f8":"d", "f4":"f", "i4":"i", "u4":"I", "i2":"h", "u2":"H", "i1":"b", "u1":"B"}


def column(values):
    if isinstance(values, list):
        return values
    if not isinstance(values, dict) or values.get("dtype") not in FORMATS:
        raise ValueError("Unsupported Plotly coordinate format")
    raw = base64.b64decode(values["bdata"], validate=True)
    return [v for v, in struct.iter_unpack("<" + FORMATS[values["dtype"]], raw)]


def from_trace(trace, isocenter=ISOCENTER, axes=HEAD_AXES, center=ORIGIN,
               expected=201, tolerance_mm=0.1):
    cols = [column(trace[key]) for key in "xyz"]
    beams, segment = [], []

    def finish_segment():
        if not segment:
            return
        if len(segment) < 2:
            raise ValueError("A beam line needs two or more points")
        source = max(segment, key=lambda p: math.dist(p, isocenter))
        if math.dist(source, segment[0]) == 0 and all(p == source for p in segment):
            raise ValueError("Degenerate beam segment")
        beam = prepare_beam(len(beams) + 1, source, isocenter, axes, center)
        if beam is None or any(beam.coordinates(p)[1] > tolerance_mm for p in segment):
            raise ValueError(f"Beam {len(beams)+1} misses the head or does not pass through the specified focus")
        beams.append(beam)
        segment.clear()

    for p in zip(*cols, strict=True):
        if all(x is not None and math.isfinite(x) for x in p):
            segment.append(p)
        else:
            finish_segment()
    finish_segment()
    if len(beams) != expected:
        raise ValueError(f"Expected {expected} beams, found {len(beams)}")
    return beams


def load_scene(path):
    html = Path(path).read_text(encoding="utf-8-sig")
    toggle = re.search(r"\bbeamTraceIndex\s*=\s*(\d+)", html)
    index = int(toggle.group(1)) if toggle else 21
    decoder = json.JSONDecoder()
    for call in CALL.finditer(html):
        try:
            traces, _ = decoder.raw_decode(html, call.end())
        except ValueError:
            continue
        if len(traces) > index and traces[index].get("type") == "scatter3d":
            return from_trace(traces[index])
    raise ValueError(f"Could not locate the beam trace at Plotly index {index}")
