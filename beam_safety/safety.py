"""Geometric overlap of a finite in-head beam cylinder with a spherical OAR."""
from dataclasses import dataclass
from math import acos, isfinite, pi, sqrt

OAR_CENTER = (0., 50., 20.)
OAR_RADIUS = 15.
PANELS = 2048


def disk_area(a, b, separation):
    """Common area of two disks, in square mm."""
    s = separation
    # Disjoint or externally tangent disks 0 intersection area.
    if s >= a + b:
        return 0.
    # If one disk is completely contained, use smaller disk's area.
    if s <= abs(a - b):
        return pi * min(a, b)**2
    # Clamp inverse cosine arguments to stop floating-point domain errors.
    def angle(cosine):
        return acos(max(-1., min(1., cosine)))
    # Partial overlap: sum both circular sector areas and subtract
    # corresponding triangular areas to obtain common lens.
    radicand = (-s+a+b)*(s+a-b)*(s-a+b)*(s+a+b)
    area = (a*a * angle((s*s+a*a-b*b)/(2*s*a))
            + b*b * angle((s*s+b*b-a*a)/(2*s*b))
            - sqrt(max(0., radicand))/2)
    # Enforce physical bounds of intersection area.
    return max(0., min(pi*min(a,b)**2, area))


def overlap(beam, beam_radius, center=OAR_CENTER, radius=OAR_RADIUS, panels=PANELS):
    """Volume in cubic mm by composite Simpson integration along the beam."""
    if not all(isfinite(x) and x > 0 for x in (beam_radius, radius)):
        raise ValueError("Radii must be positive and finite")
    # Composite Simpson's rule requires even number of panels.
    if not isinstance(panels, int) or panels < 2 or panels % 2:
        raise ValueError("An even number of at least two panels is required")
    # Determine OAR center's axial depth and perpendicular separation
    # from beam centerline using existing beam geometry.
    depth, separation = beam.coordinates(center)
    # Calculate minimum radial gap between OAR center
    # and beam cylinder. Tangency produces 0 volume.
    gap = max(0., separation - beam_radius)
    if gap >= radius:
        return 0.
    # Restricts integration to axial region of possible overlap
    # and clip it to finite skin-to-exit beam segment.
    reach = sqrt((radius-gap)*(radius+gap))
    lo, hi = max(0., depth-reach), min(beam.length, depth+reach)
    if hi <= lo:
        return 0.
    step = (hi-lo)/panels
    total = 0.
    # Integrates common cross-sectional disk areas along beam.
    for i in range(panels+1):
        offset = lo+i*step-depth
        # Spherical OAR cross-sectional radius at current axial offset.
        section = sqrt(max(0., radius**2-offset**2))
        # Composite Simpson weights: 1 at endpoints,
        # alternating 4 and 2 at interior samples.
        weight = 1 if i in (0, panels) else 4 if i % 2 else 2
        total += weight * disk_area(beam_radius, section, separation)
    # Area (mm²) integrated over axial distance (mm) gives volume (mm³).
    return total*step/3


@dataclass(frozen=True)
class RankedBeam:
    beam_id: int | str
    overlap_mm3: float

    @property
    def initially_active(self):
        # Initially enables only beams with zero geometric OAR overlap.
        return self.overlap_mm3 == 0.


def rank_beams(beams, beam_radius, center=OAR_CENTER, radius=OAR_RADIUS, panels=PANELS):
    # Calculates intersection volume independently for every beam.
    rows = [RankedBeam(b.id, overlap(b, beam_radius, center, radius, panels)) for b in beams]
    # Ranks from safest to least safe, breaking equal-overlap ties by beam ID.
    # Blocked beams with smallest overlap are reconsidered first.
    return sorted(rows, key=lambda r: (r.overlap_mm3, r.beam_id))
