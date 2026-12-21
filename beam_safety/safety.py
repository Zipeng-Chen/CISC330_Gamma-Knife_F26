"""Geometric overlap of a finite in-head beam cylinder with a spherical OAR."""
from dataclasses import dataclass
from math import acos, isfinite, pi, sqrt

OAR_CENTER = (0., 50., 20.)
OAR_RADIUS = 15.
PANELS = 2048


def disk_area(a, b, separation):
    """Common area of two disks, in square mm."""
    s = separation
    if s >= a + b:
        return 0.
    if s <= abs(a - b):
        return pi * min(a, b)**2
    def angle(cosine):
        return acos(max(-1., min(1., cosine)))
    radicand = (-s+a+b)*(s+a-b)*(s-a+b)*(s+a+b)
    area = (a*a * angle((s*s+a*a-b*b)/(2*s*a))
            + b*b * angle((s*s+b*b-a*a)/(2*s*b))
            - sqrt(max(0., radicand))/2)
    return max(0., min(pi*min(a,b)**2, area))


def overlap(beam, beam_radius, center=OAR_CENTER, radius=OAR_RADIUS, panels=PANELS):
    """Volume in cubic mm by composite Simpson integration along the beam."""
    if not all(isfinite(x) and x > 0 for x in (beam_radius, radius)):
        raise ValueError("Radii must be positive and finite")
    if not isinstance(panels, int) or panels < 2 or panels % 2:
        raise ValueError("An even number of at least two panels is required")
    depth, separation = beam.coordinates(center)
    gap = max(0., separation - beam_radius)
    if gap >= radius:
        return 0.
    reach = sqrt((radius-gap)*(radius+gap))
    lo, hi = max(0., depth-reach), min(beam.length, depth+reach)
    if hi <= lo:
        return 0.
    step = (hi-lo)/panels
    total = 0.
    for i in range(panels+1):
        offset = lo+i*step-depth
        section = sqrt(max(0., radius**2-offset**2))
        weight = 1 if i in (0, panels) else 4 if i % 2 else 2
        total += weight * disk_area(beam_radius, section, separation)
    return total*step/3


@dataclass(frozen=True)
class RankedBeam:
    beam_id: int | str
    overlap_mm3: float

    @property
    def initially_active(self):
        return self.overlap_mm3 == 0.


def rank_beams(beams, beam_radius, center=OAR_CENTER, radius=OAR_RADIUS, panels=PANELS):
    rows = [RankedBeam(b.id, overlap(b, beam_radius, center, radius, panels)) for b in beams]
    return sorted(rows, key=lambda r: (r.overlap_mm3, r.beam_id))
