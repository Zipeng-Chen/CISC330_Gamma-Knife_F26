"""Screen ordered masks, then refine the single-shot plan for the supplied case."""
import csv
from math import ceil
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

from beam_geometry.directions import load_beams
from beam_geometry.geometry import ISOCENTER, PTV_RADIUS
from beam_safety.safety import OAR_CENTER, OAR_RADIUS, rank_beams
from dose_tables.tables import DIAMETER
from .field import (Field, RX, SHELL_LIMIT, OAR_LIMIT, SHELL_RADIUS,
                    regions, in_head)

OUT = Path(__file__).parent/"results"
STEPS = (4., 2., 1., .5)
TIME_STEP = .1
CSV_HEADER = ["active","minutes","PTV_min_Gy","PTV_max_Gy","PTV_samples_ge_Rx_pct",
              "OAR_max_Gy","shell_max_Gy","pass"]


def write(name, header, rows):
    with (OUT/name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def rounded(t):
    return ceil(t/TIME_STEP)*TIME_STEP


def metrics(n, t, rates):
    p, o, s = [v*t for v in rates]
    ok = p.min() >= RX and o.max() <= OAR_LIMIT and s.max() <= SHELL_LIMIT
    return [n, round(t, 8), p.min(), p.max(), 100*np.mean(p >= RX), o.max(), s.max(), bool(ok)]


def screen(field, safe_count):
    # Prefix k opens the safe beams followed by k - safe_count in increasing overlap order.
    rates = [field.rates(points).cumsum(axis=1) for points in regions(STEPS[1])]
    rows = []
    for k in range(safe_count, len(field.beams)+1):
        r = [values[:,k-1] for values in rates]
        rows.append(metrics(k, rounded(RX/r[0].min()), r))
    write("mask_screen.csv", CSV_HEADER, rows)
    return [row[0] for row in rows if row[-1]]


def refine(field, points, values, center, radius, minimum=False):
    """Local surface search from the six most extreme samples. Keep interior extrema too."""
    sign = 1 if minimum else -1
    best = np.argmin(sign*values)
    rate, pos = values[best], points[best]
    def project(v):
        return center+radius*v/np.linalg.norm(v)
    def objective(v):
        return sign*field.rates(project(v)).sum()
    for i in np.argsort(sign*values)[:6]:
        guess = points[i]-center
        if np.linalg.norm(guess) == 0:
            continue
        opt = minimize(objective, guess, method="Nelder-Mead",
                       options={"xatol": 1e-6, "fatol": 1e-10, "maxiter": 400})
        if opt.fun < sign*rate:
            rate, pos = sign*opt.fun, project(opt.x)
    return rate, pos


def evaluate(beams):
    field = Field(beams)
    results = []
    for step in STEPS:
        points = regions(step)
        rates = [field.dose(p, np.ones(len(beams))) for p in points]
        results.append((step, points, rates))
    centers = (ISOCENTER, OAR_CENTER, ISOCENTER)
    radii = (PTV_RADIUS, OAR_RADIUS, SHELL_RADIUS)
    extrema = [refine(field, p, v, c, r, minimum=i==0)
               for i,(p,v,c,r) in enumerate(zip(points,rates,centers,radii))]
    # Retain points from coarser grids too, since surface meshes are not nested.
    for _, other_points, other_rates in results[:-1]:
        for i,(p,v) in enumerate(zip(other_points,other_rates)):
            j = np.argmin(v) if i==0 else np.argmax(v)
            if (v[j]<extrema[i][0] if i==0 else v[j]>extrema[i][0]):
                extrema[i] = (v[j], p[j])
    t = rounded(RX/extrema[0][0])
    return field, results, extrema, t


def grid(field, t, step=1.):
    # Union of the OAR and the 35 mm test sphere, plus 5 mm on each side.
    low = np.minimum(np.array(ISOCENTER)-SHELL_RADIUS, np.array(OAR_CENTER)-OAR_RADIUS)-5
    high = np.maximum(np.array(ISOCENTER)+SHELL_RADIUS, np.array(OAR_CENTER)+OAR_RADIUS)+5
    axes = [np.arange(a,b+step/2,step) for a,b in zip(low,high)]
    xyz = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1)
    inside = in_head(xyz)
    dose = np.full(inside.shape, np.nan, dtype=np.float32)
    dose[inside] = field.dose(xyz[inside], np.full(len(field.beams), t))
    np.savez_compressed(OUT/"dose_field.npz", x_mm=axes[0], y_mm=axes[1], z_mm=axes[2], dose_Gy=dose)
    return axes, dose


def run():
    OUT.mkdir(exist_ok=True)
    by_id = {b.id:b for b in load_beams()}
    ranking = rank_beams(by_id.values(), DIAMETER/2)
    beams = [by_id[r.beam_id] for r in ranking]
    safe = sum(r.initially_active for r in ranking)
    candidates = screen(Field(beams), safe)
    attempts = []
    for n in candidates:
        field, results, extrema, t = evaluate(beams[:n])
        low, oar, shell = [v for v, _ in extrema]
        ok = low*t >= RX and oar*t <= OAR_LIMIT and shell*t <= SHELL_LIMIT
        attempts.append((n,t,low*t,oar*t,shell*t,ok))
        if ok:
            break
    else:
        raise RuntimeError("No verified single-mask plan. Reconsider segments and geometry.")
    write("refinement.csv", ["active","minutes","PTV_min_Gy","OAR_max_Gy","shell_max_Gy","pass"], attempts)
    write("convergence.csv", ["spacing_mm","PTV_points","OAR_points","shell_points","shell_in_head"]+CSV_HEADER,
          [[step,*map(len,pts),in_head(pts[2]).sum(),*metrics(n,t,values)] for step,pts,values in results])
    write("extrema.csv", ["quantity","x_mm","y_mm","z_mm","dose_Gy"],
          [[name,*p,v*t] for name,(v,p) in zip(("PTV_min","OAR_max","shell_max"),extrema)])
    write("mask.csv", ["beam_id","overlap_mm3","initially_active","final_active","minutes"],
          [[r.beam_id,r.overlap_mm3,int(r.initially_active),int(i<n),round(t,8) if i<n else 0]
           for i,r in enumerate(ranking)])
    _, points, rates = results[-1]
    initial = Field(beams[:safe])
    baseline = rounded(RX/initial.rates(ISOCENTER).sum())
    initial_rates = rates if n==safe else [initial.dose(p,np.ones(safe)) for p in points]
    stages = [["center prescription", *metrics(safe,baseline,initial_rates)],
              ["adjust time", *metrics(safe,rounded(RX/initial_rates[0].min()),initial_rates)],
              ["final verification", *metrics(n,t,rates)]]
    write("stages.csv", ["stage"]+CSV_HEADER, stages)
    # The DVH uses only equal-volume samples, without the extra boundary mesh.
    interior = []
    for region, v, c, r in zip(points[:2], rates[:2], (ISOCENTER,OAR_CENTER), (PTV_RADIUS,OAR_RADIUS)):
        interior.append(v[np.linalg.norm(region-c, axis=1) < r-1e-9]*t)
    write("volume.csv", ["region","voxels","mean_Gy","D95_Gy","D50_Gy","D2_Gy","V40_pct"],
          [[label,len(a),a.mean(),*np.percentile(a,[5,50,98]),100*np.mean(a>=RX)]
           for label,a in zip(("PTV","OAR"),interior)])
    print(*stages, sep="\n")
    print("Refined extrema (Gy)", low*t, oar*t, shell*t)
    print("Shell samples outside head", (~in_head(points[2])).sum())
    print("PTV center dose (Gy)", field.rates(ISOCENTER).sum()*t)
    axes, dose = grid(field,t)
    print("Grid",dose.shape,"in head",np.isfinite(dose).sum())
    return axes, dose, points[2], rates[2]*t, interior, t, n