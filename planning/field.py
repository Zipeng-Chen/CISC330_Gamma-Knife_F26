"""Rate matrices for arbitrary MRI points and a fixed isocenter."""
import numpy as np

from beam_geometry.geometry import HEAD_AXES, ISOCENTER, PTV_RADIUS
from beam_safety.safety import OAR_CENTER, OAR_RADIUS
from dose_tables.tables import DIAMETER, effective_rate, tables

RX = 40.
OAR_LIMIT, SHELL_LIMIT = .4*RX, .5*RX
SHELL_RADIUS = PTV_RADIUS+20.
BATCH = 4096


def in_head(points, axes=HEAD_AXES, center=(0.,0.,0.)):
    return np.sum(((np.asarray(points)-center)/axes)**2, axis=-1) <= 1.+1e-12


class Field:
    def __init__(self, beams, focus=ISOCENTER, diameter=DIAMETER, spacing=1.):
        self.beams = beams
        self.axes, self.center = beams[0].axes, beams[0].center
        if any(b.axes != self.axes or b.center != self.center for b in beams):
            raise ValueError("Inconsistent head geometry")
        self.focus = np.array(focus)
        self.u = np.array([b.direction for b in beams]).T
        self.length = np.array([b.length for b in beams])
        depths, radii = np.array([b.coordinates(focus) for b in beams]).T
        if max(radii) > 1e-8 or np.any(depths <= 0) or np.any(depths >= self.length):
            raise ValueError("Beams must pass through the selected in-head focus")
        self.depths = depths
        self.daf, self.rdf = tables(diameter, spacing)
        self.rate = effective_rate()

    def rates(self, points):
        # With a common focus C, ||P-C||^2 = axial^2 + radial^2 for each beam.
        offset = np.atleast_2d(points) - self.focus
        axial = offset @ self.u
        radial = np.sqrt(np.maximum((offset**2).sum(1)[:,None] - axial**2, 0.))
        depth = self.depths + axial
        rates = self.rate*self.daf(depth)*self.rdf(radial)
        rates[depth > self.length] = 0.
        rates[~in_head(points, self.axes, self.center).reshape(-1)] = 0.
        return rates

    def dose(self, points, minutes, batch=BATCH):
        # One vector of minutes per configuration, in the same order as self.beams.
        points = np.atleast_2d(points)
        return np.concatenate([self.rates(points[i:i+batch]) @ minutes
                               for i in range(0, len(points), batch)])


def surface(center, radius, step):
    n = int(np.ceil(4*np.pi*radius**2/step**2))
    i = np.arange(n)+.5
    z = 1-2*i/n
    phi = np.pi*(3-np.sqrt(5))*i
    r = np.sqrt(1-z*z)
    unit = np.column_stack((r*np.cos(phi), r*np.sin(phi), z))
    return center + radius*np.vstack((unit, np.eye(3), -np.eye(3)))


def ball(center, radius, step):
    a = np.arange(-int(radius/step), int(radius/step)+1)*step
    grid = np.stack(np.meshgrid(a,a,a,indexing="ij"), axis=-1).reshape(-1,3)
    return np.vstack((center+grid[(grid**2).sum(1)<radius**2], surface(center, radius, step)))


def regions(step):
    return (ball(ISOCENTER, PTV_RADIUS, step), ball(OAR_CENTER, OAR_RADIUS, step),
            surface(ISOCENTER, SHELL_RADIUS, step))