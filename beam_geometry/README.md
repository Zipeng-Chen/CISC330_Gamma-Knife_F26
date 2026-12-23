# Beam Geometry — Q5, Q6, Q8 and Q9

[Study Q&A](transcript.md) · [Workbook Importer](directions.py) · [Beam Directions](directions.csv) · [Geometry](geometry.py) · [Unit Tests](test_geometry.py)

## 1. Objective

The objective of this module is to develop and numerically validate the geometry of the 201 Gamma Knife radiation beams in the MRI coordinate system.

The module addresses four assignment tasks:

| Task | Objective |
|---|---|
| Q5 — Beam Directions | Calculate inward-pointing unit direction vectors. |
| Q6 — Skin Entry Points | Calculate the intersection of each beam with the head ellipsoid. |
| Q8 — Radial Distance | Determine the perpendicular distance from a point to a beam centerline. |
| Q9 — Beam Depth | Calculate the signed axial distance from the skin entry point. |

The calculated geometry is subsequently used in the beam safety and dose computation modules.

## 2. Geometric Parameters and Assumptions

All coordinates are expressed in millimetres in the MRI RAS coordinate system. The Gamma Knife and MRI frames are assumed to coincide for the planning scan.

The anatomical parameters are obtained from the written assignment rather than the interactive HTML illustrations.

| Parameter | Value |
|---|---:|
| Head center | (0, 0, 0) mm |
| Head semiaxes | (80, 100, 80) mm |
| PTV center / isocenter | (-30, 60, 0) mm |
| PTV radius | 15 mm |
| Number of beams | 201 |
| Source distance from helmet focus | 401 mm |

The head surface is represented by the ellipsoid:

$$
\frac{x^2}{80^2}+\frac{y^2}{100^2}+\frac{z^2}{80^2}=1
$$

The prescribed treatment isocenter is:

$$
\mathbf{C}=(-30,60,0)\ \mathrm{mm}
$$

Each beam is represented by an ideal straight centerline converging at the treatment isocenter.

## 3. Q5 — Beam Direction Calculation

### 3.1 Beam Data and Workbook Verification

The instructor's Excel workbook, `Gamma_Knife_201_Beam_Directions_Longitude_Latitude.xlsx`, provides the authoritative beam geometry.

The importer reads two worksheets:

- **Beam angles:** beam identifiers, ring and slot numbers, longitude and latitude.
- **Source XYZ:** Cartesian source offsets, source distances and independent unit-vector components.

The extracted data are stored in [directions.csv](directions.csv).

| Ring | Number of beams | Source polar angle |
|---|---:|---:|
| A | 44 | 84° |
| B | 44 | 76.5° |
| C | 39 | 69° |
| D | 39 | 61.5° |
| E | 35 | 54° |
| **Total** | **201** | — |

The importer validates beam identifiers, ring counts, angular ranges, source distances and consistency between the spherical and Cartesian coordinates.

Regenerating the CSV from the instructor's workbook produced an exact match for all 201 beam records.

No numerical parameters are extracted from either interactive HTML plot, in accordance with the instructor's clarification.

### 3.2 Spherical-to-Cartesian Conversion

Let $\lambda$ represent longitude and $\phi$ represent latitude.

After converting the supplied angles from degrees to radians, the inward-pointing unit vector is:

$$
\mathbf{u}=
\begin{bmatrix}
\cos\phi\cos\lambda\\
\cos\phi\sin\lambda\\
\sin\phi
\end{bmatrix}
$$

The theoretical vector magnitude is:

$$
\|\mathbf{u}\|^2=
\cos^2\phi(\cos^2\lambda+\sin^2\lambda)
+\sin^2\phi=1
$$

The calculated direction is independently compared against the normalized inward source offset:

$$
\mathbf{u}_{\mathrm{offset}}=
-\frac{\mathbf{q}}{\|\mathbf{q}\|}
$$

The direction comparison uses a numerical tolerance of $10^{-9}$.

This verifies both normalization and the correct inward direction of beam travel.

### 3.3 Translation to the Treatment Isocenter

The workbook places the helmet focus at the origin. To reposition the focus at the prescribed PTV center, the source geometry is translated without changing the supplied beam orientations.

For source distance:

$$
R=\|\mathbf{q}\|
$$

The translated source position is:

$$
\mathbf{S}=\mathbf{C}-R\mathbf{u}
$$

The resulting beam centerline is:

$$
\mathbf{L}(t)=\mathbf{S}+t\mathbf{u}
$$

At $t=R$:

$$
\mathbf{L}(R)=\mathbf{C}
$$

Translating the entire source configuration preserves the instructor's specified beam directions while ensuring convergence at the treatment isocenter.

### 3.4 Analytical Verification

Beam C29 has longitude 0° and latitude -21°.

Its expected direction is:

$$
\mathbf{u}_{C29}=
(\cos21^\circ,0,-\sin21^\circ)
$$

$$
\mathbf{u}_{C29}=
(0.933580,0,-0.358368)
$$

Four representative beam directions were verified analytically:

| Beam | Longitude | Latitude | Expected unit vector | Result |
|---|---:|---:|---|---|
| C09 | 180° | -21° | (-0.933580, 0, -0.358368) | PASS |
| C19 | 270° | -21° | (0, -0.933580, -0.358368) | PASS |
| C29 | 0° | -21° | (0.933580, 0, -0.358368) | PASS |
| C39 | 90° | -21° | (0, 0.933580, -0.358368) | PASS |

All four comparisons satisfied the unit test tolerance of $10^{-12}$, confirming the expected beam orientations.

## 4. Q6 — Skin Entry Points

### 4.1 Line–Ellipsoid Intersection

Let $\mathbf{H}$ denote the head center and $h_x,h_y,h_z$ represent the ellipsoid semiaxes.

The beam centerline is:

$$
\mathbf{P}(t)=\mathbf{S}+t\mathbf{u},
\qquad t\geq0
$$

Define the scaled vectors:

$$
v_i=\frac{S_i-H_i}{h_i},
\qquad
w_i=\frac{u_i}{h_i}
$$

Substitution into the ellipsoid equation gives:

$$
\|\mathbf{v}+t\mathbf{w}\|^2=1
$$

Expanding produces the quadratic equation:

$$
at^2+2bt+c=0
$$

where:

$$
a=\mathbf{w}\cdot\mathbf{w}
$$

$$
b=\mathbf{v}\cdot\mathbf{w}
$$

$$
c=\mathbf{v}\cdot\mathbf{v}-1
$$

The reduced discriminant is:

$$
\Delta=b^2-ac
$$

The entry and exit parameters are:

$$
t_{\mathrm{entry}}=
\frac{-b-\sqrt{\Delta}}{a}
$$

$$
t_{\mathrm{exit}}=
\frac{-b+\sqrt{\Delta}}{a}
$$

The implementation uses the equivalent, numerically stable entry-root expression:

$$
t_{\mathrm{entry}}=
\frac{c}{-b+\sqrt{\Delta}}
$$

The skin entry point and in-head chord length are then calculated as:

$$
\mathbf{E}=
\mathbf{S}+t_{\mathrm{entry}}\mathbf{u}
$$

$$
L=t_{\mathrm{exit}}-t_{\mathrm{entry}}
$$

The smaller forward root represents the skin entry, while the larger represents the exit.

The implementation rejects invalid source configurations and handles missed intersections, tangents and rays pointing away from the head.

### 4.2 Axial Beam Verification

For the analytical tests, the focus is temporarily placed at the origin.

Consider a superior beam with source:

$$
\mathbf{S}=(0,0,200)\ \mathrm{mm}
$$

and direction:

$$
\mathbf{u}=(0,0,-1)
$$

The intersection equation becomes:

$$
\frac{(200-t)^2}{80^2}=1
$$

This gives:

$$
t_{\mathrm{entry}}=120\ \mathrm{mm}
$$

$$
t_{\mathrm{exit}}=280\ \mathrm{mm}
$$

Therefore, the expected entry point is $(0,0,80)$ mm and the in-head chord length is 160 mm.

| Synthetic source (mm) | Expected entry (mm) | Expected chord (mm) | Result |
|---|---|---:|---|
| (200, 0, 0) | (80, 0, 0) | 160 | PASS |
| (0, 200, 0) | (0, 100, 0) | 200 | PASS |
| (0, 0, 200) | (0, 0, 80) | 160 | PASS |

The calculated results agree with the analytical intersections for all three principal axes.

### 4.3 Oblique Beam Verification

For a synthetic source at $(200,0,200)$ mm travelling toward the origin:

$$
\mathbf{u}=
\left(
-\frac{1}{\sqrt{2}},
0,
-\frac{1}{\sqrt{2}}
\right)
$$

Since the X and Z semiaxes are equal and the beam follows $x=z$:

$$
\frac{2x^2}{80^2}=1
$$

The expected skin entry is:

$$
\mathbf{E}=
\left(
\frac{80}{\sqrt{2}},
0,
\frac{80}{\sqrt{2}}
\right)
$$

$$
\mathbf{E}=
(56.568542,0,56.568542)\ \mathrm{mm}
$$

The oblique test passed, confirming agreement with the analytical solution and demonstrating that the method also supports non-axis-aligned beam intersections.

## 5. Q8 — Radial Distance from the Beam

For an arbitrary point $\mathbf{P}$, the displacement from the skin entry point is:

$$
\mathbf{q}=\mathbf{P}-\mathbf{E}
$$

The axial projection onto the unit direction is:

$$
d=\mathbf{q}\cdot\mathbf{u}
$$

Removing the axial component gives the perpendicular displacement:

$$
\mathbf{q}_{\perp}=\mathbf{q}-d\mathbf{u}
$$

The radial distance is therefore:

$$
r=\|\mathbf{P}-\mathbf{E}-d\mathbf{u}\|_2
$$

This distance is subsequently used in the radial dose function (RDF).

### 5.1 Analytical Verification

For the superior beam entering at $(0,0,80)$ mm, consider:

$$
\mathbf{P}=(3,4,20)\ \mathrm{mm}
$$

The displacement from entry is:

$$
\mathbf{q}=(3,4,-60)\ \mathrm{mm}
$$

The axial depth is 60 mm, leaving the perpendicular displacement:

$$
\mathbf{q}_{\perp}=(3,4,0)\ \mathrm{mm}
$$

The expected radial distance is:

$$
r=\sqrt{3^2+4^2}=5\ \mathrm{mm}
$$

| Test case | Expected radial distance (mm) | Result |
|---|---:|---|
| Point on beam centerline | 0 | PASS |
| Orthogonal offset (3, 4, 20) | 5 | PASS |
| Oblique beam, point (3, 0, -3) | 4.242641 | PASS |

The calculated results agree with the hand-calculated perpendicular distances for both axial and oblique beams.

## 6. Q9 — Beam Depth from Skin

The signed axial depth is calculated using:

$$
d=(\mathbf{P}-\mathbf{E})\cdot\mathbf{u}
$$

The sign convention is:

- $d<0$: upstream of the skin entry.
- $d=0$: in the entry plane.
- $0<d<L$: axial projection between entry and exit.
- $d>L$: beyond the exit plane.

For the superior synthetic beam, the depth simplifies to:

$$
d=80-P_z
$$

The following analytical cases were verified:

| Point (mm) | Expected depth (mm) | Expected radial distance (mm) | Result |
|---|---:|---:|---|
| (0, 0, 80) | 0 | 0 | PASS |
| (0, 0, 90) | -10 | 0 | PASS |
| (3, 4, 20) | 60 | 5 | PASS |

The off-axis example confirms that depth is the axial projection rather than the Euclidean distance from the entry point.

The negative-depth example confirms that the implementation preserves the correct sign.

The calculated depth is subsequently used in the dose absorption function (DAF).

## 7. Software Implementation

### 7.1 Directory Structure

```text
beam_geometry/
    __init__.py
    directions.py
    directions.csv
    geometry.py
    test_geometry.py
    transcript.md
    README.md
```

### 7.2 Main Functions

| Function | Description |
|---|---|
| `inward()` | Converts longitude and latitude into an inward unit vector. |
| `validate()` | Validates beam inventory and numerical direction data. |
| `extract()` | Imports and validates the Excel workbook. |
| `load_beams()` | Loads the CSV and prepares the translated beam geometry. |
| `prepare_beam()` | Computes the direction, skin entry and in-head chord length. |
| `Beam.contains()` | Determines whether a point lies inside the head ellipsoid. |
| `Beam.coordinates()` | Calculates signed depth and perpendicular radial distance. |

### 7.3 Workbook Import

To regenerate the checked CSV using the instructor's original Excel workbook:

```bash
python -m beam_geometry.directions "Gamma_Knife_201_Beam_Directions_Longitude_Latitude.xlsx"
```

The command should be executed from the repository root with the original workbook present.

## 8. Unit Testing

From the repository root, execute:

```bash
python -m unittest beam_geometry.test_geometry -v
```

| Unit test | Validation objective | Result |
|---|---|---|
| `test_axes_and_skin` | Principal-axis intersections and chord lengths | PASS |
| `test_signed_depth_and_radius` | Signed depth and perpendicular distance | PASS |
| `test_oblique` | Oblique beam geometry | PASS |
| `test_misses` | Missed intersections and tangents | PASS |
| `test_invalid_geometry` | Invalid source configurations | PASS |
| `test_workbook` | Normalization, convergence and skin entries of all 201 CSV beams | PASS |
| `test_cardinal` | Analytical cardinal beam directions | PASS |
| `test_incomplete` | Rejection of incomplete beam datasets | PASS |

The observed results were:

```text
Ran 8 tests
OK
```

All eight geometry unit tests passed successfully.

The original Excel workbook comparison was performed separately from `test_workbook`, which loads the checked CSV.

## 9. Numerical Validation and Analysis

The complete beam geometry was additionally verified by executing:

```bash
python -m planning.verify
```

The geometry-related terminal output was:

```text
Beams 201, active 122
Maximum ellipsoid equation residual 1.01e-14
Maximum distance from beam axis to isocenter 4.26e-14 mm
```

Although 122 beams are active in the final treatment plan, the geometric verification considers all 201 beam centerlines.

### 9.1 Skin Entry Validation

The ellipsoid equation residual for each calculated skin entry is:

$$
e_{\mathrm{surface},i}=
\left|
\frac{E_{i,x}^2}{80^2}
+\frac{E_{i,y}^2}{100^2}
+\frac{E_{i,z}^2}{80^2}-1
\right|
$$

The maximum observed residual was:

$$
e_{\mathrm{surface,max}}=
1.01\times10^{-14}
$$

This dimensionless residual confirms that the calculated skin entry points satisfy the ellipsoid surface equation within floating-point numerical precision.

### 9.2 Isocenter Convergence Validation

The maximum perpendicular distance between the prescribed isocenter and the beam centerlines was:

$$
e_{\mathrm{focus,max}}=
4.26\times10^{-14}\ \mathrm{mm}
$$

This negligible residual confirms that all 201 beam centerlines converge at the intended PTV center within numerical precision.

The results therefore validate the translation of the source configuration without altering the prescribed beam directions.

### 9.3 Summary of Numerical Results

Additional diagnostics evaluated the normalization of the beam direction vectors and the residuals at the reconstructed exit points.

| Validation criterion | Expected | Observed | Result |
|---|---|---:|---|
| Beam count | 201 | 201 | PASS |
| Excel workbook correspondence | Exact match | 201/201 | PASS |
| Maximum unit-vector magnitude error | Approximately 0 | 2.22 × 10⁻¹⁶ | PASS |
| Maximum skin entry equation residual | Approximately 0 | 1.01 × 10⁻¹⁴ | PASS |
| Maximum exit equation residual | Approximately 0 | 1.32 × 10⁻¹⁴ | PASS |
| Maximum beam-axis distance from isocenter | Approximately 0 mm | 4.26 × 10⁻¹⁴ mm | PASS |
| Geometry unit tests | All pass | 8/8 | PASS |

The observed residuals are consistent with floating-point rounding errors.

Combined with the analytical test cases, these results validate the beam directions, skin entry calculations, radial distances and signed beam depths under the simplified geometric model.

The complete verification results are available in:

[Validation Results](../validation.txt)

## 10. Full Repository Integration Testing

To verify integration with the remaining assignment modules, execute:

```bash
python -m unittest discover -v
```

The observed results were:

```text
Ran 31 tests in 1.620s

OK
```

All 31 repository tests passed successfully, including the eight beam geometry tests.

## 11. Limitations

- The head and PTV are represented using simplified ellipsoidal and spherical anatomical models.
- Beam centerlines are assumed to follow ideal straight trajectories.
- The Gamma Knife and MRI coordinate frames are assumed coincident for the planning scan.
- Floating-point rounding near the skin entry or exit may require consistent boundary tolerances in downstream dose calculations.
- Numerical agreement does not establish physical or clinical accuracy.

## 12. Conclusion

The geometry of all 201 Gamma Knife beams was successfully calculated using the instructor's Excel workbook and the anatomical parameters specified in the written assignment.

The sources were translated to the prescribed PTV center while preserving the supplied beam directions. Skin entry points, in-head chord lengths, radial distances and signed beam depths were calculated and verified using analytical test cases.

The maximum ellipsoid equation residual was $1.01\times10^{-14}$, while the maximum beam-axis distance from the isocenter was $4.26\times10^{-14}$ mm.

These negligible residuals confirm geometric consistency within floating-point numerical precision.

All eight geometry unit tests and all 31 repository integration tests passed successfully.

The verified beam geometry provides the foundation for beam safety ranking and dose computation modules.

[Assignment Guide](../README.md)

