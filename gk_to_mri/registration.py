"""Rigid GK-to-MRI fit from the handout's RAS table, in mm."""
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation

# Endpoints in the direction of increasing interpolation fraction, p. 1.
RODS = {
    "R": ([95,-60,60], [95,60,-60]),
    "L": ([-95,-60,60], [-95,60,-60]),
    "A": ([60,115,60], [-60,115,-60]),
}
# MRI intersections of start-side upright, diagonal, end-side upright, p. 2.
OBSERVED = {
    "R": ([95,-60.93,0], [95,0,0], [95,60.93,0]),
    "L": ([-95,-60.93,0], [-95,0,0], [-95,60.93,0]),
    "A": ([60,116.77,0], [-20.28,116.77,0], [-60,116.77,0]),
}


def fit(gk, mri):
    x, y = np.asarray(gk, float), np.asarray(mri, float)
    if x.shape != y.shape or x.ndim != 2 or x.shape[1] != 3:
        raise ValueError("Matching N by 3 point sets required")
    xc, yc = x-x.mean(0), y-y.mean(0)
    if min(np.linalg.matrix_rank(xc), np.linalg.matrix_rank(yc)) < 2:
        raise ValueError("Noncollinear fiducials required")
    u, _, vt = np.linalg.svd(xc.T @ yc)
    h = np.eye(4)
    h[:3,:3] = vt.T @ np.diag([1,1,np.sign(np.linalg.det(vt.T @ u.T))]) @ u.T
    h[:3,3] = y.mean(0) - h[:3,:3] @ x.mean(0)
    return h


def register(observed=OBSERVED, rods=RODS):
    gk, mri = [], []
    for key, ends in rods.items():
        a, b = np.asarray(ends, float)
        p, q, r = np.asarray(observed[key], float)
        v = r-p
        if v @ v == 0:
            raise ValueError("Coincident uprights")
        fraction = (q-p) @ v / (v @ v)
        if not 0 <= fraction <= 1:
            raise ValueError("Marker outside localizer")
        gk.append(a+fraction*(b-a))
        mri.append(q)
    return fit(gk, mri)


def transform(h, vector, direction=False):
    return (h @ np.r_[vector, 0. if direction else 1.])[:3]


def intersections(h, rods=RODS, slice_z=0.):
    result = {}
    for key, ends in rods.items():
        a, b = np.asarray(ends, float)
        # Uprights run parallel to GK Z. The observed spots lie on MRI z=slice_z.
        lines = [(a, a+[0,0,b[2]-a[2]]), (a,b), (b, b+[0,0,a[2]-b[2]])]
        points = []
        for start, end in lines:
            p = transform(h, start)
            v = transform(h, end-start, direction=True)
            if abs(v[2]) < 1e-12:
                raise ValueError("Rod parallel to slice")
            t = (slice_z-p[2])/v[2]
            if not 0 <= t <= 1:
                raise ValueError("Slice misses rod")
            points.append(p+t*v)
        result[key] = np.array(points)
    return result


def report():
    h = register()
    rot = Rotation.from_matrix(h[:3,:3]).as_rotvec(degrees=True)
    lines = ["GK to MRI (mm)", np.array2string(h, precision=9, suppress_small=True),
             f"Rotation vector (degrees) {rot}", "Rod  fitted MRI (x,y,z) mm  residual mm"]
    errors = []
    for key, points in intersections(h).items():
        order = "123" if key == "A" else "321"
        for index, p, q in zip(order, points, OBSERVED[key]):
            errors.append(np.linalg.norm(p-q))
            lines.append(f"{key}{index}  {p.round(6)}  {errors[-1]:.7f}")
    lines.append(f"RMS {np.sqrt(np.mean(np.square(errors))):.7f} mm, maximum {max(errors):.7f} mm")
    return "\n".join(lines)


if __name__ == "__main__":
    result = report()
    print(result)
    Path(__file__).with_name("verification.txt").write_text(result+"\n", encoding="utf-8")