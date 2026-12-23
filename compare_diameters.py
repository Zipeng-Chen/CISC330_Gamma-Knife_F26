# Beam diameter sensitivity analysis (28, 30 and 32 mm).
# Recomputes geometric OAR overlap, beam activation, radial dose profiles,
# irradiation time and dosimetric constraints for each diameter.
# Provides numerical justification for the final 30 mm beam diameter
# by evaluating the trade-offs between PTV coverage, target overdosage,
# OAR protection and dose fall-off.
import numpy as np

from beam_geometry.directions import load_beams
from beam_geometry.geometry import ISOCENTER, PTV_RADIUS
from beam_safety.safety import rank_beams, OAR_CENTER, OAR_RADIUS
from planning.field import (
    Field, regions, surface,
    RX, OAR_LIMIT, SHELL_LIMIT, SHELL_RADIUS
)
from planning.analysis import rounded, refine, STEPS


DIAMETERS = (28.0, 30.0, 32.0)


def passes(ptv_min, oar_max, shell_max):
    return (
        ptv_min >= RX
        and oar_max <= OAR_LIMIT
        and shell_max <= SHELL_LIMIT
    )


def compare(diameter):

    # Recomputes geometric safety ranking.
    beams = load_beams()
    by_id = {b.id: b for b in beams}

    ranking = rank_beams(beams, diameter / 2)

    ordered = [by_id[r.beam_id] for r in ranking]
    safe_count = sum(r.initially_active for r in ranking)

    # Uses diameter-specific radial dose profile.
    field = Field(ordered, diameter=diameter)

    # Screens candidate masks at 2 mm spacing.
    coarse_points = regions(2.0)

    cumulative = [
        field.rates(p).cumsum(axis=1)
        for p in coarse_points
    ]

    for n in range(safe_count, len(ordered) + 1):

        rates = [v[:, n - 1] for v in cumulative]

        if rates[0].min() <= 0:
            continue

        time = rounded(RX / rates[0].min())

        if not passes(
            rates[0].min() * time,
            rates[1].max() * time,
            rates[2].max() * time
        ):
            continue

        # Refines first passing candidate.
        candidate = Field(ordered[:n], diameter=diameter)

        evaluations = []

        for spacing in STEPS:
            points = regions(spacing)

            values = [
                candidate.dose(p, np.ones(n))
                for p in points
            ]

            evaluations.append((points, values))

        points, values = evaluations[-1]

        centers = (ISOCENTER, OAR_CENTER, ISOCENTER)
        radii = (PTV_RADIUS, OAR_RADIUS, SHELL_RADIUS)

        extrema = [
            refine(
                candidate, p, v, c, r,
                minimum=(i == 0)
            )
            for i, (p, v, c, r) in enumerate(
                zip(points, values, centers, radii)
            )
        ]

        # Retains more extreme samples from coarser grids.
        for old_points, old_values in evaluations[:-1]:
            for i, (p, v) in enumerate(
                zip(old_points, old_values)
            ):
                j = np.argmin(v) if i == 0 else np.argmax(v)

                better = (
                    v[j] < extrema[i][0]
                    if i == 0
                    else v[j] > extrema[i][0]
                )

                if better:
                    extrema[i] = (v[j], p[j])

        time = rounded(RX / extrema[0][0])

        ptv_min = extrema[0][0] * time
        ptv_max = values[0].max() * time
        oar_max = extrema[1][0] * time
        shell_max = extrema[2][0] * time

        if not passes(ptv_min, oar_max, shell_max):
            continue

        # Additional 0.25 mm boundary verification.
        boundary_values = [
            candidate.dose(
                surface(c, r, 0.25),
                np.full(n, time)
            )
            for c, r in zip(centers, radii)
        ]

        boundary_pass = passes(
            boundary_values[0].min(),
            boundary_values[1].max(),
            boundary_values[2].max()
        )

        print(f"\nBeam diameter: {diameter:.0f} mm")
        print(f"Initially active beams: {safe_count}")
        print(f"Finally active beams: {n}")
        print(f"Reopened beams: {n - safe_count}")
        print(f"Exposure time: {time:.1f} minutes")
        print(f"Minimum PTV dose: {ptv_min:.6f} Gy")
        print(f"Maximum PTV dose: {ptv_max:.6f} Gy")
        print(f"Maximum OAR dose: {oar_max:.6f} Gy")
        print(f"Maximum shell dose: {shell_max:.6f} Gy")
        print("Refined constraints: PASS")
        print(
            "Boundary verification:",
            "PASS" if boundary_pass else "FAIL"
        )

        return

    print(f"\n{diameter:.0f} mm: No feasible candidate found.")


if __name__ == "__main__":

    for diameter in DIAMETERS:
        print(f"\nEvaluating {diameter:.0f} mm...")
        compare(diameter)