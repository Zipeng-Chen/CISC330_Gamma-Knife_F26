# Beam Safety — Q7

[Study Q&A · Q7](transcript.md) · [Overlap Calculation](safety.py) · [Tests](test_safety.py) · [Ranked Geometry](ranking.csv)

## 1. Objective

The objective of this module is to calculate the geometric intersection volume between each of the 201 Gamma Knife beams and the spherical organ at risk (OAR).

The calculated intersection volumes are used to rank beams from safest to least safe and establish the initial beam blocking configuration.

A geometric intersection-volume approach is adopted rather than a binary centerline intersection test, since a beam has a finite radius and can intersect the OAR even when its centerline does not pass through the organ.

## 2. Geometric Parameters and Assumptions

The beam directions, skin entry points and in-head chord lengths established in the Beam Geometry module are reused for the safety calculations.

The OAR is represented as a sphere, while each beam is represented as a finite cylinder extending from its skin entry point to its exit point.

| Parameter | Value |
|---|---:|
| OAR center | (0, 50, 20) mm |
| OAR radius | 15 mm |
| PTV radius | 15 mm |
| Initial beam diameter | 30 mm |
| Initial beam radius | 15 mm |
| Number of beams | 201 |
| Default integration panels | 2,048 |

The initial beam diameter is derived from the prescribed PTV diameter:

$$
D_{\mathrm{beam}}=2R_{\mathrm{PTV}}
=2(15)=30\ \mathrm{mm}
$$

The corresponding nominal beam radius is:

$$
a=\frac{D_{\mathrm{beam}}}{2}
=15\ \mathrm{mm}
$$

The anatomical parameters are obtained from the written assignment rather than the interactive illustrations.

## 3. Cylinder–Sphere Intersection

### 3.1 OAR Cross-Sectional Geometry

Let $\mathbf{O}$ represent the OAR center, $\mathbf{E}$ represent the skin entry point and $\mathbf{u}$ represent the inward beam unit vector.

Using the calculations established in Beam Geometry, the signed axial position of the OAR center is:

$$
d=(\mathbf{O}-\mathbf{E})\cdot\mathbf{u}
$$

The perpendicular distance between the beam centerline and the OAR center is:

$$
s=\|\mathbf{O}-\mathbf{E}-d\mathbf{u}\|_2
$$

At an axial position $t$ along the beam, the offset from the OAR center is:

$$
z=t-d
$$

For OAR radius $R$, the corresponding spherical cross-section is a disk with radius:

$$
b(z)=\sqrt{R^2-z^2}
$$

The beam cylinder has a constant cross-sectional radius $a$, while the OAR disk radius varies with axial position.

The intersection volume is obtained by integrating the common area of these two disks along the beam.

![Common area of the beam disk and OAR cross-section](overlap.svg)

### 3.2 Circular Disk Intersection

Three geometric cases are considered.

**Case 1 — Disjoint disks or external tangency**

If the separation satisfies:

$$
s\geq a+b
$$

the disks have no positive intersection area:

$$
A=0
$$

**Case 2 — Complete containment**

If:

$$
s\leq|a-b|
$$

one disk is completely contained inside the other. The intersection area is the area of the smaller disk:

$$
A=\pi\min(a,b)^2
$$

**Case 3 — Partial overlap**

When the disks partially intersect, the common region forms a circular lens.

The intersection area is:

$$
\begin{aligned}
A={}&a^2\cos^{-1}
\left(\frac{s^2+a^2-b^2}{2sa}\right)\\
&+b^2\cos^{-1}
\left(\frac{s^2+b^2-a^2}{2sb}\right)\\
&-\frac{1}{2}
\sqrt{(-s+a+b)(s+a-b)(s-a+b)(s+a+b)}
\end{aligned}
$$

The equation calculates the sum of the two circular sectors and subtracts the corresponding triangular areas.

The implementation clamps the inverse cosine arguments to the valid interval $[-1,1]$ and prevents negative square-root arguments caused by floating-point rounding.

The intersection area is expressed in square millimetres.

### 3.3 Finite Integration Interval

The geometric safety calculation considers only the beam segment between skin entry and exit.

Let $L$ represent the in-head beam chord length.

The minimum radial gap between the OAR center and beam cylinder is:

$$
g=\max(0,s-a)
$$

If:

$$
g\geq R
$$

the beam cylinder cannot have a positive-volume intersection with the OAR.

Otherwise, the possible axial extent of the intersection is:

$$
z_{\max}=\sqrt{R^2-g^2}
$$

The integration interval is restricted to:

$$
t_{\mathrm{low}}=
\max(0,d-z_{\max})
$$

$$
t_{\mathrm{high}}=
\min(L,d+z_{\max})
$$

If the upper limit is less than or equal to the lower limit, the intersection volume is zero.

This restriction prevents the integration from including cylinder sections outside the modeled head chord.

## 4. Numerical Integration

The cylinder–sphere intersection volume is:

$$
V=
\int_{t_{\mathrm{low}}}^{t_{\mathrm{high}}}
A(t)\,dt
$$

The integral is approximated using composite Simpson's rule with 2,048 panels.

For an even number of panels $N$, the step size is:

$$
h=
\frac{t_{\mathrm{high}}-t_{\mathrm{low}}}{N}
$$

The numerical volume is estimated by:

$$
V\approx\frac{h}{3}
\left[
A_0+
4\sum_{\substack{i=1\\i\ \mathrm{odd}}}^{N-1}A_i+
2\sum_{\substack{i=2\\i\ \mathrm{even}}}^{N-2}A_i+
A_N
\right]
$$

The resulting intersection volume is expressed in cubic millimetres.

The number of integration panels is configurable, allowing the numerical stability of the calculated volumes and ranking to be evaluated.

## 5. Beam Safety Ranking

The intersection volume is calculated independently for each of the 201 beams.

The beams are sorted in ascending order of intersection volume, with ties resolved using their workbook beam identifiers.

The initial classification is defined as:

| Intersection volume | Initial classification |
|---|---|
| Zero | Active |
| Positive | Blocked |

A tangent with zero intersection volume remains active under the geometric classification.

Positive-overlap beams are ordered from smallest to largest intersection volume so that the least unsafe beams can be reconsidered first if additional PTV coverage is required.

The resulting ranking is exported to [ranking.csv](ranking.csv).

## 6. Analytical Verification

### 6.1 Sphere Completely Inside the Cylinder

Consider an OAR sphere with radius 5 mm completely contained within a coaxial beam cylinder of radius 6 mm.

The intersection volume must equal the full sphere volume:

$$
V=\frac{4}{3}\pi R^3
$$

$$
V=\frac{4}{3}\pi(5)^3
=523.598776\ \mathrm{mm}^3
$$

The numerical result was:

$$
V_{\mathrm{computed}}=
523.598776\ \mathrm{mm}^3
$$

The absolute error was approximately:

$$
4.55\times10^{-13}\ \mathrm{mm}^3
$$

The result agrees with the analytical sphere volume within floating-point precision.

### 6.2 Thin Coaxial Cylinder

Consider a sphere of radius 5 mm and a coaxial cylinder of radius 3 mm.

The analytical intersection volume is:

$$
V=\frac{4\pi}{3}
\left[
R^3-(R^2-a^2)^{3/2}
\right]
$$

Substituting the given radii:

$$
V=\frac{4\pi}{3}
\left[
125-(25-9)^{3/2}
\right]
$$

$$
V=\frac{4\pi}{3}(125-64)
$$

$$
V=255.516202\ \mathrm{mm}^3
$$

Using 4,096 integration panels, the computed volume was:

$$
V_{\mathrm{computed}}=
255.516187\ \mathrm{mm}^3
$$

The absolute error was approximately:

$$
1.60\times10^{-5}\ \mathrm{mm}^3
$$

This satisfies the unit test tolerance of 0.001 mm³.

### 6.3 Tangency and Outside-Beam Cases

For a beam radius of 3 mm and an OAR radius of 5 mm, a centerline separation of 8 mm produces external tangency:

$$
s=a+R=3+5=8\ \mathrm{mm}
$$

The expected intersection volume is zero.

A separate test positions the sphere outside the finite in-head beam segment. Its expected intersection volume is also zero.

Both tests returned exactly 0 mm³.

### 6.4 Intersection Clipped at the Skin Entry

Consider a sphere of radius 5 mm centered on the skin entry plane and enclosed radially by a beam cylinder of radius 6 mm.

Only half of the sphere lies within the forward beam segment.

The expected intersection volume is:

$$
V=\frac{1}{2}\left(\frac{4}{3}\pi R^3\right)
$$

$$
V=\frac{2}{3}\pi(5)^3
=261.799388\ \mathrm{mm}^3
$$

The computed and analytical volumes were both 261.799388 mm³.

This verifies that the numerical integration correctly accounts for clipping at the skin entry plane.

### 6.5 Summary of Analytical Results

| Test case | Analytical volume (mm³) | Computed volume (mm³) | Result |
|---|---:|---:|---|
| Completely enclosed sphere | 523.598776 | 523.598776 | PASS |
| Thin coaxial cylinder | 255.516202 | 255.516187 | PASS |
| External tangency | 0 | 0 | PASS |
| Sphere outside beam segment | 0 | 0 | PASS |
| Half sphere at skin entry | 261.799388 | 261.799388 | PASS |

These tests verify the intersection calculation for containment, partial overlap, tangency and finite beam clipping.

## 7. Numerical Results and Analysis

The complete beam safety ranking is generated by running:

```bash
python -m beam_safety
```

The observed terminal output was:

```text
201 beams, 122 initially active. Saved beam_safety\ranking.csv
```

### 7.1 Initial Beam Classification

| Classification | Number of beams | Percentage |
|---|---:|---:|
| Initially active | 122 | 60.70% |
| Initially blocked | 79 | 39.30% |
| Total | 201 | 100% |

All 122 initially active beams have zero geometric overlap with the nominal OAR sphere.

The remaining 79 beams have positive intersection volumes.

The distribution of active and blocked beams across the five source rings is:

| Ring | Active | Blocked | Total |
|---|---:|---:|---:|
| A | 22 | 22 | 44 |
| B | 24 | 20 | 44 |
| C | 27 | 12 | 39 |
| D | 26 | 13 | 39 |
| E | 23 | 12 | 35 |
| **Total** | **122** | **79** | **201** |

### 7.2 Minimum and Maximum Intersection Volumes

The total theoretical OAR volume is:

$$
V_{\mathrm{OAR}}=
\frac{4}{3}\pi(15)^3
$$

$$
V_{\mathrm{OAR}}=
14137.166941\ \mathrm{mm}^3
$$

The numerical ranking produced the following limiting intersection volumes:

| Rank | Beam ID | Intersection volume (mm³) | Classification |
|---:|---|---:|---|
| 1–122 | Various | 0 | Active |
| 123 | A27 | 2.935878 | Blocked |
| 201 | E06 | 13385.230117 | Blocked |

Beam A27 has the smallest positive intersection volume, corresponding to approximately 0.0208% of the OAR volume.

Beam E06 has the largest intersection volume, corresponding to approximately 94.68% of the OAR volume.

The difference between these two beams demonstrates that intersection-volume ranking distinguishes a near-grazing intersection from a beam that intersects most of the organ.

If additional beams are required for PTV coverage, A27 is therefore the first blocked beam reconsidered according to the specified geometric ranking.

### 7.3 Integration Convergence

For an offset sphere with radius 5 mm, beam radius 3 mm and centerline separation 4 mm, the intersection volume was evaluated at two integration resolutions.

| Integration panels | Intersection volume (mm³) |
|---:|---:|
| 512 | 120.837980 |
| 1,024 | 120.837958 |

The absolute difference was approximately:

$$
2.22\times10^{-5}\ \mathrm{mm}^3
$$

This satisfies the convergence test tolerance of 0.001 mm³.

The complete 201-beam ranking was also evaluated using 2,048 and 4,096 integration panels.

| Validation criterion | Result |
|---|---|
| Ranking order preserved | PASS |
| Active/blocked classification preserved | PASS |
| Number of active beams | 122 |
| Number of blocked beams | 79 |
| Maximum intersection-volume difference | 0.000294220 mm³ |

The maximum observed difference was:

$$
\Delta V_{\max}=
2.94\times10^{-4}\ \mathrm{mm}^3
$$

The small volume discrepancies and unchanged ranking support the use of 2,048 integration panels for the initial safety analysis.

The refined ranking can be generated without overwriting the original CSV:

```bash
python -m beam_safety --diameter-mm 30 --panels 4096 --output beam_safety/ranking_refined.csv
```

The convergence test can also be executed using:

```bash
python -m unittest planning.test_planning.PlanningTests.test_ranking_convergence -v
```

### 7.4 Reproducibility

The locally generated ranking CSV was compared with the ranking CSV stored in the final repository.

| Validation criterion | Result |
|---|---|
| Total beam records | 201/201 |
| Unique beam identifiers | 201/201 |
| Ranking order | Exact match |
| Beam direction components | Exact match |
| Skin entry coordinates | Exact match |
| In-head chord lengths | Exact match |
| Intersection volumes | Exact match |
| Initial beam classifications | Exact match |

All 201 rows and 11 CSV columns matched exactly, demonstrating reproducibility of the beam safety calculations.

## 8. Software Implementation and Testing

### 8.1 Directory Structure

```text
beam_safety/
    __init__.py
    __main__.py
    safety.py
    overlap.svg
    ranking.csv
    test_safety.py
    test_export.py
    transcript.md
    README.md
```

### 8.2 Main Functions and Data Structures

| Function or class | Description |
|---|---|
| `disk_area()` | Calculates the common area of two circular disks. |
| `overlap()` | Integrates the cylinder–sphere intersection volume. |
| `RankedBeam` | Stores the beam identifier, intersection volume and derived initial classification. |
| `rank_beams()` | Calculates and sorts the geometric safety metrics. |
| `export()` | Exports the ranked beam geometry and classifications to CSV. |

The command-line interface supports configurable beam diameters, integration resolutions and output paths.

### 8.3 Unit Testing

From the repository root, execute:

```bash
python -m unittest beam_safety.test_safety beam_safety.test_export -v
```

| Unit test | Validation objective | Result |
|---|---|---|
| `test_sphere_inside_cylinder` | Full sphere intersection volume | PASS |
| `test_thin_coaxial_beam` | Analytical partial sphere intersection | PASS |
| `test_tangent_and_outside` | Zero-volume intersection cases | PASS |
| `test_clip_at_skin` | Finite integration interval | PASS |
| `test_sorted_and_blocked` | Ranking and beam classification | PASS |
| `test_offset_convergence` | Numerical integration convergence | PASS |
| `test_export` | Preservation of ranking order and endpoint classifications in CSV export | PASS |

The observed test results were:

```text
Ran 7 tests
OK
```

All six Beam Safety unit tests and the CSV export test passed successfully.

### 8.4 Full Repository Integration Testing

To verify integration with the remaining assignment modules:

```bash
python -m unittest discover -v
```

The observed results were:

```text
Ran 31 tests in 1.620s

OK
```

All 31 repository tests passed successfully, including the Beam Safety tests.

## 9. Limitations

- The OAR is represented using a simplified spherical model.
- Beam geometry is approximated using finite cylinders with constant nominal radii.
- The intersection volume is a geometric safety metric rather than a direct measure of absorbed radiation dose.
- Numerical integration introduces approximation errors, although the convergence tests demonstrate stable rankings at the evaluated resolutions.
- Zero geometric intersection does not guarantee zero OAR dose. The RDF extends to a radial distance of 22.5 mm, beyond the nominal cylinder radius of 15 mm.
- The actual OAR dose constraint must therefore be independently evaluated during the subsequent dose computation and treatment planning tasks.

## 10. Conclusion

The geometric intersection volumes of all 201 Gamma Knife beams with the spherical OAR were calculated using circular cross-sectional overlap and composite Simpson integration.

The implementation was verified against analytical containment, coaxial intersection, tangency and finite beam clipping cases.

The initial safety ranking classified 122 beams as active and 79 beams as blocked.

Beam A27 produced the smallest positive intersection volume of 2.935878 mm³, while E06 produced the largest intersection volume of 13385.230117 mm³.

Doubling the integration resolution from 2,048 to 4,096 panels preserved the complete ranking and initial beam classifications.

All seven Beam Safety and export tests, as well as all 31 repository integration tests, passed successfully.

The verified geometric safety ranking establishes the initial beam configuration for the subsequent dose computation and iterative treatment planning tasks.

[Assignment Guide](../README.md)
