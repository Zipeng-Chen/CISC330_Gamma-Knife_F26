"""Recheck the saved mask with a denser, independent set of boundary points."""
import csv
from pathlib import Path
import numpy as np
from beam_geometry.directions import load_beams
from beam_geometry.geometry import ISOCENTER, PTV_RADIUS
from beam_safety.safety import OAR_CENTER, OAR_RADIUS
from .analysis import OUT
from .field import Field, RX, OAR_LIMIT, SHELL_LIMIT, SHELL_RADIUS, surface


def verify(spacing=.25):
    beams = load_beams()
    with (OUT/"mask.csv").open() as f:
        times = {r["beam_id"]: float(r["minutes"]) for r in csv.DictReader(f)}
    if set(times) != {b.id for b in beams}:
        raise ValueError("Invalid saved beam IDs")
    minutes = np.array([times[b.id] for b in beams])
    field = Field(beams)
    entry_error = max(abs(sum((x/a)**2 for x,a in zip(b.entry,b.axes))-1) for b in beams)
    convergence = max(b.coordinates(ISOCENTER)[1] for b in beams)
    lines = [f"Beams {len(beams)}, active {np.count_nonzero(minutes)}",
             f"Maximum ellipsoid equation residual {entry_error:.3g}",
             f"Maximum distance from beam axis to isocenter {convergence:.3g} mm",
             f"Boundary resampling at {spacing} mm nominal spacing"]
    for name,center,radius,limit,lower in (
            ("PTV",ISOCENTER,PTV_RADIUS,RX,True),
            ("OAR",OAR_CENTER,OAR_RADIUS,OAR_LIMIT,False),
            ("Shell",ISOCENTER,SHELL_RADIUS,SHELL_LIMIT,False)):
        pts = surface(center,radius,spacing)
        values = field.dose(pts,minutes)
        value = values.min() if lower else values.max()
        lines.append(f"{name} {len(pts)} points, {'min' if lower else 'max'} {value:.6f} Gy")
        if not np.isfinite(value) or (value < limit if lower else value > limit):
            raise ValueError(f"{name} constraint failed")
    return "\n".join(lines)


if __name__ == "__main__":
    report = verify()
    print(report)
    (Path(__file__).resolve().parents[1]/"validation.txt").write_text(report+"\n",encoding="utf-8")