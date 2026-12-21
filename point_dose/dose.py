"""Point-dose calculations for the assignment's simplified beam model."""
from array import array
from dataclasses import dataclass
from math import fsum, isfinite
from typing import Callable


@dataclass(frozen=True)
class DoseModel:
    gy_per_min: float
    minutes: float
    daf: Callable[[float], float]   # Relative axial response at depth in mm
    rdf: Callable[[float], float]   # Relative radial response at distance in mm

    def __post_init__(self):
        if not all(isfinite(v) and v >= 0 for v in (self.gy_per_min, self.minutes)):
            raise ValueError("Dose rate and time must be finite and nonnegative")


def beam_rate(beam, point, model):
    depth, radial = beam.coordinates(point)
    if depth < 0 or depth > beam.length or not beam.contains(point):
        return 0.
    return model.gy_per_min * model.daf(depth) * model.rdf(radial)


def one_dose(beam, point, active, model):
    return beam_rate(beam, point, model)*model.minutes if active else 0.


def all_dose(beams, point, active_ids, model):
    return fsum(one_dose(b, point, True, model) for b in beams if b.id in active_ids)


def rate_row(beams, point, model):
    """One double per beam in input order. Rate is Gy/min and independent of time."""
    return array("d", (beam_rate(b, point, model) for b in beams))


def masked_dose(row, beams, active_ids, minutes):
    """Evaluate an alternative mask/time from a cached row, using the same beam order."""
    if not isfinite(minutes) or minutes < 0:
        raise ValueError("Time must be finite and nonnegative")
    return minutes * fsum(rate for rate, beam in zip(row, beams, strict=True)
                          if beam.id in active_ids)
