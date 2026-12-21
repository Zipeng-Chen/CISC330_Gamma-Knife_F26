# Beam safety

[Study Q&A · Q7](transcript.md)

[Overlap calculation](safety.py) · [Tests](test_safety.py) · [Ranked geometry](ranking.csv)

![Common area of the beam disk and the OAR cross section](overlap.svg)

At axial offset z from the OAR centre, the sphere cuts a disk of radius √(R² − z²). Its centre is a fixed perpendicular distance from the beam axis. For partial overlap, sum the two circular sectors and subtract the two triangles to obtain the lens area. Handle disjoint and contained disks separately. Integrate the common area along the finite skin-to-exit chord using composite Simpson quadrature with 2,048 panels.

The nominal cylinder radius is half the target diameter, 15 mm. Zero volume keeps a beam active, including a tangent. Sort positive overlaps from smallest to largest and break ties by workbook ID. The first 122 rows are active. A27 has the smallest positive overlap (about 2.94 mm³), while E06 crosses nearly the whole OAR (about 13,385 mm³). The radial dose extends beyond the nominal cylinder, so the final OAR check still matters.

A radius-5 sphere completely inside the beam has volume 4π × 125/3 ≈ 523.599 mm³. A coaxial radius-3 beam intersects 4π × (125 − 64)/3 ≈ 255.516 mm³. A beam whose entry plane passes through the centre of an enclosed sphere includes half its volume. The full ranking is checked again at twice the integration resolution.
