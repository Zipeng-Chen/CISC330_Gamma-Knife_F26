"""MRI RAS coordinates in mm. Unit vectors point from source toward isocenter."""
from dataclasses import dataclass
from math import dist, fsum, hypot, isfinite, sqrt
from typing import Sequence

Vector = tuple[float, float, float]
HEAD_AXES = (80., 100., 80.)
ORIGIN = (0., 0., 0.)
PTV_RADIUS = 15.
ISOCENTER = (-30., 60., 0.)


def vector(values: Sequence[float]) -> Vector:
    x, y, z = map(float, values)
    if not all(map(isfinite, (x, y, z))):
        raise ValueError("Coordinates must be finite")
    return x, y, z


def dot(a, b):
    return fsum(x * y for x, y in zip(a, b, strict=True))


def difference(a, b):
    return tuple(x - y for x, y in zip(a, b, strict=True))


def along(p, u, t):
    return tuple(x + t * v for x, v in zip(p, u, strict=True))


@dataclass(frozen=True)
class Beam:
    id: int | str
    source: Vector
    direction: Vector
    entry: Vector
    length: float  # Entry to exit, in mm
    axes: Vector = HEAD_AXES
    center: Vector = ORIGIN

    def contains(self, point):
        scaled = (x/a for x,a in zip(difference(vector(point),self.center), self.axes))
        return sum(x*x for x in scaled) <= 1.+1e-12

    def coordinates(self, point):
        """Signed depth from entry and perpendicular distance to the centerline."""
        offset = difference(vector(point), self.entry)
        depth = dot(offset, self.direction)
        return depth, hypot(*along(offset, self.direction, -depth))


def prepare_beam(beam_id, source, isocenter, axes=HEAD_AXES, center=ORIGIN):
    """Return None for a miss, a tangent, or a ray pointing away from the head."""
    source, isocenter, axes, center = map(vector, (source, isocenter, axes, center))
    distance = dist(source, isocenter)
    if distance == 0 or min(axes) <= 0:
        raise ValueError("Distinct source and focus and positive semiaxes required")
    u = tuple(x / distance for x in difference(isocenter, source))
    v = tuple(x / a for x, a in zip(difference(source, center), axes))
    w = tuple(x / a for x, a in zip(u, axes))
    a, b, c = dot(w, w), dot(v, w), dot(v, v) - 1
    if c <= 0:
        raise ValueError("Beam source must lie outside the head")
    disc = b*b - a*c
    if disc <= 0 or b >= 0:
        return None
    root = sqrt(disc)
    first = c / (-b + root)
    last = (-b + root) / a
    return Beam(beam_id, source, u, along(source, u, first), last - first, axes, center)
