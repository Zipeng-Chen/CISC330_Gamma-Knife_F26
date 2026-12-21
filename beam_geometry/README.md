# Beam geometry

[Study Q&A · Q5, Q6, Q8, Q9](transcript.md)

[Workbook importer](directions.py) · [201 directions](directions.csv) · [Geometry](geometry.py) · [Tests](test_geometry.py)

The instructor's Excel workbook provides the beam travel angles on **Beam angles** and independent columns for checking the calculation on **Source XYZ**. The CSV preserves the workbook IDs and source offsets. No parameters come from either interactive illustration.

With longitude λ and latitude φ in radians, the inward vector is

$$u=(\cos\phi\cos\lambda,\cos\phi\sin\lambda,\sin\phi).$$

The importer checks the angles against both the beam unit columns and the negative normalized source vector. It checks the listed source radii, ring counts (44, 44, 39, 39, 35) and slot order. The workbook origin is the helmet focus. To place it at C = (−30, 60, 0) mm, set S = C − ‖offset‖u. Aiming the original unshifted sources at C would change the supplied angles.

For a ray S + tu, divide S minus the head centre and u componentwise by the semiaxes to obtain v and w. The surface equation is

$$(w\cdot w)t^2 + 2(v\cdot w)t + v\cdot v - 1 = 0.$$

The smaller forward root gives the skin entry E and the larger gives the exit. A tangent has zero in-head length. For point P the signed depth is d = (P − E) · u and the radial distance is ‖P − E − du‖. Depth is negative upstream of entry.

## Checks

- C29 travels at longitude 0° and latitude −21°, giving (cos 21°, 0, −sin 21°). C09 reverses the X component. C19 and C39 are the corresponding −Y and +Y cases.
- With the focus at the origin, a superior beam enters at (0, 0, 80) mm. Point (3, 4, 20) has radius 5 mm and depth 60 mm. A beam from (200, 0, 200) enters at (80/√2, 0, 80/√2).
- The tests verify unit length, convergence at the translated target and the ellipsoid equation for all 201 entries.
