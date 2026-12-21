from dataclasses import dataclass
import numpy as np
from beam_geometry.geometry import HEAD_AXES, PTV_RADIUS

HALF_LIFE_YEARS = 5.2714
AGE_YEARS = 2.1
NOMINAL_GY_MIN = 0.01
DIAMETER = 2*PTV_RADIUS
PEAK_MM, HALF_MM = 20., 120.


def effective_rate(nominal=NOMINAL_GY_MIN, years=AGE_YEARS, half_life=HALF_LIFE_YEARS):
    if not np.all(np.isfinite([nominal, years, half_life])) or min(nominal, years) < 0 or half_life <= 0:
        raise ValueError("Invalid rate, service interval or half-life")
    return nominal * 2**(-years/half_life)


@dataclass(frozen=True)
class Table:
    mm: np.ndarray
    response: np.ndarray

    def __call__(self, x):
        return np.interp(x, self.mm, self.response, left=0., right=0.)


def sample(knots, values, spacing):
    if not np.isfinite(spacing) or spacing <= 0:
        raise ValueError("Positive finite spacing required")
    mm = np.unique(np.r_[np.arange(0, knots[-1], spacing), knots])
    return Table(mm, np.interp(mm, knots, values))


def tables(diameter=DIAMETER, spacing=1.):
    if not np.isfinite(diameter) or diameter <= 0:
        raise ValueError("Positive finite diameter required")
    # Continue the specified attenuation slope to the longest possible head chord.
    limit = 2*max(HEAD_AXES)
    end = max(0., 1.-.5*(limit-PEAK_MM)/(HALF_MM-PEAK_MM))
    daf = sample([0., PEAK_MM, HALF_MM, limit], [.5, 1., .5, end], spacing)
    # FWHM = diameter. Retain both penumbra corners even on a coarse grid.
    rdf = sample([0., diameter/4, diameter/2, 3*diameter/4], [1., 1., .5, 0.], spacing)
    return daf, rdf