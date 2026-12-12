# Beam safety

[Overlap calculation](safety.py) · [Tests](test_safety.py) · [CSV export](__main__.py)

![Cross-section perpendicular to the beam showing the overlapping circular lens](overlap.svg)

At axial offset z from the OAR centre, the sphere cuts a disk of radius √(R² − z²). Its centre is a fixed perpendicular distance from the beam axis. Intersect this disk with the beam disk of the chosen collimator radius. Integrate the common area along the finite in-head beam segment using composite Simpson quadrature (512 panels by default).

A zero-volume contact stays active. Positive-volume intersections start blocked. Sort by increasing volume, using beam ID to break ties. The first positive row is the first candidate to unblock. Repeat with `--panels 1024` to assess the numerical stability of closely spaced overlap estimates.

**Hand checks.** A radius-5 sphere completely inside the beam has volume 4π·125/3 ≈ 523.599 mm³. For a coaxial radius-3 beam the analytic volume is 4π(125 − 64)/3 ≈ 255.516 mm³. A tangent beam has zero volume. A beam whose entry plane passes through the centre of an enclosed sphere includes half its volume.
