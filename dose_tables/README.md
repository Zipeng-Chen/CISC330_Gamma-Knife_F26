# Source Decay and Beam Profiles — Q2, Q3 and Q4

[Study Q&A · Q2–Q4](transcript.md) · [Table Generator](tables.py) · [Depth Values](DAF.csv) · [Radial Values](RDF.csv) · [Unit Tests](test_tables.py)

## 1. Objective

The objective of this module is to calculate the effective Gamma Knife dose rate following cobalt-60 radioactive decay and develop lookup tables representing the depth-dependent and radial dose responses.

The module addresses three assignment tasks:

| Task | Objective |
|---|---|
| Q2 — Effective Dose Rate | Calculate the current per-beam dose rate after radioactive decay. |
| Q3 — DAF Table | Generate the relative dose absorption function as a function of depth from the skin. |
| Q4 — RDF Table | Generate the relative radial dose function as a function of distance from the beam centerline. |

The resulting dose rate and lookup tables are subsequently used in the single-beam and cumulative point-dose calculations.

## 2. Parameters and Assumptions

The numerical parameters are obtained from the written assignment and the prescribed dose profile curves.

| Parameter | Value |
|---|---:|
| Nominal commissioning dose rate | 0.01 Gy/min per beam |
| Time since commissioning | 2.1 years |
| Cobalt-60 half-life | 5.2714 years |
| PTV radius | 15 mm |
| Initial beam diameter | 30 mm |
| Maximum possible head chord | 200 mm |
| Default lookup table spacing | 1 mm |

The cobalt-60 half-life is obtained from the [IAEA reference](https://www-pub.iaea.org/MTCD/Publications/PDF/te_1340_web.pdf#page=48).

The initial beam diameter is derived from the prescribed PTV diameter rather than the interactive HTML illustrations.

The DAF and RDF are dimensionless relative dose-response factors.

## 3. Q2 — Effective Dose Rate

### 3.1 Radioactive Decay Model

The nominal per-beam dose rate decreases over time according to the radioactive decay of cobalt-60.

The effective dose rate is calculated as:

$$
D_0=D_{\mathrm{nominal}}
2^{-t/T_{1/2}}
$$

where:

- $D_{\mathrm{nominal}}$ is the commissioning dose rate.
- $t$ is the elapsed service time in years.
- $T_{1/2}$ is the cobalt-60 half-life in years.

Substituting the specified parameters:

$$
D_0=0.01\times2^{-2.1/5.2714}
$$

The effective dose rate is:

$$
D_0=0.007587117875\ \mathrm{Gy/min}
$$

The percentage of the original dose rate remaining is:

$$
\frac{D_0}{D_{\mathrm{nominal}}}\times100=75.8712
$$

The corresponding reduction in dose rate is approximately 24.1288%.

### 3.2 Analytical Verification

At commissioning, the dose rate must equal the nominal rate:

$$
D_0(0)=0.01\ \mathrm{Gy/min}
$$

After one half-life, the dose rate must decrease to half of its original value:

$$
D_0(T_{1/2})=
\frac{0.01}{2}
=0.005\ \mathrm{Gy/min}
$$

| Elapsed time | Expected dose rate (Gy/min) | Calculated dose rate (Gy/min) | Result |
|---|---:|---:|---|
| 0 years | 0.010000 | 0.010000 | PASS |
| 5.2714 years | 0.005000 | 0.005000 | PASS |
| 2.1 years | 0.007587117875 | 0.007587117875 | PASS |

### 3.3 Interpretation

The service interval of 2.1 years is shorter than one cobalt-60 half-life. Consequently, the effective dose rate is expected to remain between 50% and 100% of the commissioning rate.

The calculated remaining fraction of 75.87% is consistent with this expectation.

The effective dose rate is applied once per beam contribution, before summation over the active beams.

## 4. Q3 — Dose Absorption Function (DAF)

### 4.1 Depth-Dependent Dose Model

The DAF curve specified on page 6 of the assignment begins at a relative dose of 0.5 at the skin surface, increases linearly to its maximum at 20 mm depth, and subsequently decreases linearly.

The prescribed anchor points are:

| Depth from skin (mm) | Relative dose |
|---|---:|
| 0 | 0.50 |
| 20 | 1.00 |
| 120 | 0.50 |

Let $d$ represent the signed axial depth from the skin entry point, as calculated in the Beam Geometry module.

The slope of the buildup region is:

$$
m_{\mathrm{build}}=
\frac{1.0-0.5}{20-0}
=0.025\ \mathrm{mm}^{-1}
$$

The slope of the attenuation region is:

$$
m_{\mathrm{attenuation}}=
\frac{0.5-1.0}{120-20}
=-0.005\ \mathrm{mm}^{-1}
$$

The maximum possible chord through the modeled head ellipsoid is:

$$
d_{\max}=2\max(80,100,80)
=200\ \mathrm{mm}
$$

The attenuation slope is continued beyond the 120 mm anchor to the maximum possible chord length of 200 mm.

The resulting piecewise-linear DAF is defined over three regions.

**Buildup region:**

$$
\mathrm{DAF}(d)=0.5+0.025d,
\qquad 0\leq d\leq20
$$

**Attenuation region:**

$$
\mathrm{DAF}(d)=1-0.005(d-20),
\qquad 20<d\leq200
$$

**Outside the supported depth interval:**

$$
\mathrm{DAF}(d)=0,
\qquad d<0\ \text{or}\ d>200
$$

The continuation from 120 mm to 200 mm is a modeling assumption used to cover the complete geometric depth range of the assignment.

### 4.2 Hand-Calculated Verification

At a depth of 10 mm:

$$
\mathrm{DAF}(10)=
0.5+0.025(10)=0.75
$$

At a depth of 80 mm:

$$
\mathrm{DAF}(80)=
1-0.005(80-20)=0.70
$$

At the maximum modeled depth:

$$
\mathrm{DAF}(200)=
1-0.005(200-20)=0.10
$$

The analytical and calculated values are:

| Depth (mm) | Expected DAF | Calculated DAF | Result |
|---:|---:|---:|---|
| 0 | 0.50 | 0.50 | PASS |
| 10 | 0.75 | 0.75 | PASS |
| 20 | 1.00 | 1.00 | PASS |
| 80 | 0.70 | 0.70 | PASS |
| 120 | 0.50 | 0.50 | PASS |
| 200 | 0.10 | 0.10 | PASS |

The lookup table also returns zero for depths outside the supported interval, including points upstream of the skin entry.

### 4.3 Interpretation

The DAF increases from 0.5 to 1.0 over the first 20 mm, correctly reproducing the prescribed buildup region.

Beyond 20 mm, the relative dose decreases linearly with the specified attenuation slope.

The calculated results reproduce all reference anchor points. The nonzero DAF at 200 mm is consistent with the selected extrapolation of the attenuation curve.

The separate beam geometry calculation determines whether a point lies within the valid skin-to-exit interval of an individual beam.

## 5. Q4 — Radial Dose Function (RDF)

### 5.1 Initial Beam Diameter

The initial beam diameter is derived from the prescribed PTV diameter:

$$
D=2R_{\mathrm{PTV}}
$$

$$
D=2(15)=30\ \mathrm{mm}
$$

The diameter is interpreted as the full width at half maximum (FWHM) of the radial dose profile.

The radial curve on page 6 of the assignment is represented using a flat central region followed by a linear decrease to zero.

| Radial position | Relative dose |
|---|---:|
| 0 | 1.00 |
| $D/4$ | 1.00 |
| $D/2$ | 0.50 |
| $3D/4$ | 0.00 |

For the initial 30 mm beam diameter, the breakpoints are:

$$
\frac{D}{4}=7.5\ \mathrm{mm}
$$

$$
\frac{D}{2}=15\ \mathrm{mm}
$$

$$
\frac{3D}{4}=22.5\ \mathrm{mm}
$$

### 5.2 Piecewise Radial Dose Model

Let $r$ represent the nonnegative perpendicular distance from an arbitrary point to the beam centerline.

The descending slope of the radial profile is:

$$
m=
\frac{0-1}{22.5-7.5}
=-\frac{1}{15}\ \mathrm{mm}^{-1}
$$

The RDF for the initial beam diameter is defined over three regions.

**Central plateau:**

$$
\mathrm{RDF}(r)=1,
\qquad 0\leq r\leq7.5
$$

**Linear radial fall-off:**

$$
\mathrm{RDF}(r)=1-\frac{r-7.5}{15},
\qquad 7.5<r\leq22.5
$$

**Outside the supported radial interval:**

$$
\mathrm{RDF}(r)=0,
\qquad r>22.5
$$

For a configurable beam diameter $D$, the generalized radial dose function becomes:

**Central plateau:**

$$
\mathrm{RDF}(r)=1,
\qquad 0\leq r\leq\frac{D}{4}
$$

**Linear radial fall-off:**

$$
\mathrm{RDF}(r)=1-\frac{2(r-D/4)}{D},
\qquad \frac{D}{4}<r\leq\frac{3D}{4}
$$

**Outside the supported radial interval:**

$$
\mathrm{RDF}(r)=0,
\qquad r>\frac{3D}{4}
$$

Scaling these breakpoints proportionally for a changed beam diameter is a modeling assumption.

### 5.3 Hand-Calculated Verification

At a radial distance of 11.25 mm:

$$
\mathrm{RDF}(11.25)=
1-\frac{11.25-7.5}{15}
=0.75
$$

At the nominal beam radius of 15 mm:

$$
\mathrm{RDF}(15)=
1-\frac{15-7.5}{15}
=0.50
$$

At a radial distance of 22.5 mm:

$$
\mathrm{RDF}(22.5)=
1-\frac{22.5-7.5}{15}
=0
$$

| Radial distance (mm) | Expected RDF | Calculated RDF | Result |
|---:|---:|---:|---|
| 0 | 1.00 | 1.00 | PASS |
| 7.5 | 1.00 | 1.00 | PASS |
| 11.25 | 0.75 | 0.75 | PASS |
| 15 | 0.50 | 0.50 | PASS |
| 22.5 | 0.00 | 0.00 | PASS |
| 25 | 0.00 | 0.00 | PASS |

### 5.4 Interpretation

The RDF remains constant at 1.0 within the central 7.5 mm radius.

The relative dose then decreases linearly, reaching half intensity at the nominal beam radius of 15 mm and zero at 22.5 mm.

The half-maximum positions occur at signed transverse offsets of -15 mm and +15 mm, confirming the intended FWHM of 30 mm.

The radial dose response extends beyond the nominal beam cylinder used in the Beam Safety module. Consequently, zero geometric intersection with the OAR does not necessarily imply zero radiation dose to the organ.

Any adjustment to the beam diameter requires recalculation of both the radial dose profile and the beam safety ranking.

## 6. Lookup Table Generation and Interpolation

The DAF and RDF are stored as numerical lookup tables containing distances and corresponding relative dose responses.

The default sampling interval is 1 mm.

The generator incorporates the exact profile breakpoints alongside the regularly spaced samples. This ensures that important transitions are preserved even when the requested sampling interval does not coincide with an anchor point.

For a distance $x$ between consecutive table entries, linear interpolation is performed using:

$$
f(x)=f_i+
\frac{x-x_i}{x_{i+1}-x_i}
(f_{i+1}-f_i)
$$

Since the prescribed dose profiles are piecewise linear, retaining their breakpoints allows the lookup tables to reproduce each straight-line segment within floating-point numerical precision.

Lookups outside the tabulated intervals return zero.

### 6.1 Generated Table Properties

| Table | Distance interval | Number of entries |
|---|---|---:|
| DAF.csv | 0–200 mm | 201 |
| RDF.csv | 0–22.5 mm | 25 |

The RDF contains 25 entries because its noninteger breakpoints at 7.5 mm and 22.5 mm are included alongside the regularly spaced samples.

The complete generated lookup tables are available in:

- [DAF Lookup Table](DAF.csv)
- [RDF Lookup Table](RDF.csv)

## 7. Dose Profile Visualization

![Depth and radial responses](profiles.png)

The DAF plot illustrates the linear buildup region, maximum relative dose at 20 mm depth and subsequent attenuation.

The RDF plot illustrates the symmetric central plateau, half-maximum positions and linear fall-off to zero at signed transverse offsets of ±22.5 mm.

The dashed vertical lines at ±15 mm identify the half-maximum positions.

The plotted RDF is mirrored around the beam centerline for visualization, while the computational lookup uses nonnegative radial distances.

Both profiles reproduce the prescribed reference shapes and analytical anchor points.

## 8. Numerical Validation and Analysis

### 8.1 DAF Sampling Resolution

The DAF was independently evaluated against the analytical piecewise-linear function at 20,001 positions across the supported depth interval.

| Sampling interval (mm) | Maximum absolute response discrepancy |
|---:|---:|
| 1.0 | 1.11 × 10⁻¹⁶ |
| 3.7 | 1.11 × 10⁻¹⁶ |
| 25.0 | 1.11 × 10⁻¹⁶ |

The discrepancies are consistent with floating-point numerical precision.

These results demonstrate that explicitly retaining the exact profile breakpoints preserves the intended linear dose response, even when the sampling interval does not coincide with the 20 mm peak.

### 8.2 Configurable Beam Diameter

The RDF was independently evaluated at 10,001 radial positions for three beam diameters using a lookup spacing of 2.3 mm.

| Beam diameter (mm) | Maximum absolute response discrepancy |
|---:|---:|
| 28 | 1.11 × 10⁻¹⁶ |
| 30 | 1.11 × 10⁻¹⁶ |
| 32 | 0 |

The results confirm that scaling the radial breakpoints preserves the intended piecewise-linear profile.

This supports the assignment's provision for changing beam diameters in 2 mm increments if required.

The final treatment plan retains the initial 30 mm diameter.

### 8.3 Exported Lookup Table Verification

The saved CSV tables were compared against the numerical lookup tables generated directly by the implementation.

| Validation criterion | Observed result |
|---|---|
| DAF distance samples | Exact match |
| RDF distance samples | Exact match |
| Maximum DAF response discrepancy | 1.11 × 10⁻¹⁶ |
| Maximum RDF response discrepancy | 3.33 × 10⁻¹³ |

The small discrepancies are consistent with floating-point precision and CSV rounding during export.

The results confirm that the exported lookup tables accurately represent the generated dose profiles.

## 9. Software Implementation

### 9.1 Directory Structure

```text
dose_tables/
    __init__.py
    __main__.py
    tables.py
    test_tables.py
    DAF.csv
    RDF.csv
    profiles.png
    transcript.md
    README.md
```

### 9.2 Main Functions and Data Structures

| Function or class | Description |
|---|---|
| `effective_rate()` | Calculates the cobalt-60 decay-adjusted dose rate. |
| `Table` | Stores lookup distances and relative responses. |
| `Table.__call__()` | Evaluates the lookup table using linear interpolation. |
| `sample()` | Generates samples while retaining exact profile breakpoints. |
| `tables()` | Constructs the DAF and RDF lookup tables. |
| `generate()` | Exports both CSV files and generates the profile visualization. |

The implementation uses NumPy for numerical operations and interpolation, and Matplotlib for visualization.

### 9.3 Running the Table Generator

From the repository root, execute:

```bash
python -m dose_tables
```

The command prints the effective dose rate and both lookup tables, exports the CSV files and generates `profiles.png`.

The observed effective dose rate was:

```text
Effective rate per beam 0.007587117875 Gy/min
```

The sampling interval and beam diameter are configurable:

```bash
python -m dose_tables --spacing 1 --diameter 30
```

The default sampling interval is 1 mm and the default beam diameter is 30 mm.

Changing these parameters regenerates the existing lookup tables and visualization.

## 10. Unit Testing

From the repository root, execute:

```bash
python -m unittest dose_tables.test_tables -v
```

| Unit test | Validation objective | Result |
|---|---|---|
| `test_decay` | Commissioning rate, half-life decay and effective dose rate | PASS |
| `test_depth` | DAF anchor values, interpolation, spacing and out-of-range behavior | PASS |
| `test_radius` | RDF anchor values and configurable beam diameters | PASS |
| `test_invalid` | Rejection of invalid sampling intervals | PASS |

The observed results were:

```text
Ran 4 tests
OK
```

All four Dose Tables unit tests passed successfully.

### 10.1 Full Repository Integration Testing

To verify integration with the remaining assignment modules, execute:

```bash
python -m unittest discover -v
```

The observed local results were:

```text
Ran 31 tests in 1.620s

OK
```

All 31 repository tests passed successfully, including the four Dose Tables tests.

## 11. Limitations

- The DAF and RDF represent the simplified dose profiles specified in the assignment rather than experimentally measured clinical beam profiles.
- The attenuation slope beyond 120 mm is extrapolated to the maximum possible head chord of 200 mm.
- The nominal beam diameter is interpreted as the full width at half maximum of the radial profile.
- Changing the beam diameter proportionally scales the RDF breakpoints.
- The relative dose functions do not independently represent tissue heterogeneity.
- Numerical validation establishes consistency with the simplified assignment model rather than clinical dosimetric accuracy.

## 12. Conclusion

The effective cobalt-60 dose rate was calculated following 2.1 years of radioactive decay.

The resulting effective per-beam dose rate was:

$$
D_0=
0.007587117875\ \mathrm{Gy/min}
$$

This corresponds to approximately 75.87% of the commissioning dose rate.

The DAF and RDF lookup tables were generated from the prescribed dose profile anchor points using configurable spatial sampling and linear interpolation.

Analytical verification confirmed the expected buildup, attenuation and radial fall-off values.

The numerical validation results demonstrated that retaining exact profile breakpoints preserves the intended piecewise-linear functions across different sampling intervals and beam diameters.

All four Dose Tables unit tests and all 31 repository integration tests passed successfully.

The verified effective dose rate and relative response tables provide the foundation for the subsequent single-beam and cumulative dose computations.

[Assignment Guide](../README.md)
