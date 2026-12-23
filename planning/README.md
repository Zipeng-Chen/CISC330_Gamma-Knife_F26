# Dose Computation and Plan Adjustment: Q12, Q13 and Q14

[Study Q&A · Q12–Q14](transcript.md) · [Field Evaluator](field.py) · [Planning Analysis](analysis.py) · [Verification](verify.py) · [Unit Tests](test_planning.py)

## 1. Objective

The objective of this module is to develop, evaluate and iteratively adjust the three-dimensional Gamma Knife dose distribution using the beam geometry, geometric safety ranking and point-dose model established in the preceding modules.

The module addresses three assignment tasks:

| Task | Objective |
|---|---|
| Q12 — Design Dose Computation | Develop an efficient three-dimensional dose evaluation and sampling strategy. |
| Q13 — Compute and Analyse Dose | Evaluate PTV coverage, OAR protection and dose fall-off. |
| Q14 — Adjust Plan | Iteratively adjust the treatment parameters and determine a feasible final plan. |

The treatment planning strategy prioritizes target coverage, organ protection and dose fall-off while avoiding unnecessary planning complexity.

## 2. Treatment Parameters and Dosimetric Objectives

### 2.1 Geometric and Dose Parameters

The anatomical parameters are obtained from the written assignment, while the beam directions are obtained from the instructor's Excel workbook.

| Parameter | Value |
|---|---|
| Head center | (0, 0, 0) mm |
| Head semiaxes | (80, 100, 80) mm |
| PTV center | (-30, 60, 0) mm |
| PTV radius | 15 mm |
| OAR center | (0, 50, 20) mm |
| OAR radius | 15 mm |
| Number of Gamma Knife beams | 201 |
| Initial nominal beam diameter | 30 mm |
| Effective per-beam dose rate | 0.007587117875 Gy/min |
| Prescription dose | 40 Gy |
| Irradiation time increment | 0.1 minutes |

The initial beam diameter is derived from the prescribed PTV dimensions rather than the interactive illustrations:

$$
D_{\mathrm{beam}}=2R_{\mathrm{PTV}}=30\ \mathrm{mm}
$$

### 2.2 Dosimetric Constraints

The prescribed minimum PTV dose is:

$$
D_{\mathrm{PTV,min}}\geq40\ \mathrm{Gy}
$$

The maximum permitted OAR dose is 40% of the prescription:

$$
D_{\mathrm{OAR,max}}\leq0.4(40)=16\ \mathrm{Gy}
$$

The maximum dose at a distance of 20 mm beyond the PTV surface is 50% of the prescription:

$$
D_{\mathrm{shell,max}}\leq0.5(40)=20\ \mathrm{Gy}
$$

Since the PTV radius is 15 mm, the fall-off evaluation shell is located at:

$$
R_{\mathrm{shell}}=R_{\mathrm{PTV}}+20=35\ \mathrm{mm}
$$

| Dosimetric objective | Assignment requirement |
|---|---:|
| Minimum PTV dose | At least 40 Gy |
| Maximum OAR dose | At most 16 Gy |
| Maximum dose on the 35 mm shell | At most 20 Gy |

The assignment also requires avoiding unnecessary target overdosage, although no numerical upper PTV dose constraint is specified.

## 3. Final Treatment Plan

The selected treatment simulation uses a single isocenter, a single irradiation exposure and the initial zero-overlap beam mask.

| Treatment parameter | Final configuration |
|---|---|
| Number of isocenters | 1 |
| Isocenter | (-30, 60, 0) mm |
| Number of irradiation segments | 1 |
| Nominal beam diameter | 30 mm |
| Active beams | 122 |
| Blocked beams | 79 |
| Exposure time | 103.0 minutes |

The complete beam configuration and exposure time for every workbook beam identifier are available in [mask.csv](results/mask.csv).

### 3.1 Final Dosimetric Results

The final results, including local extremum refinement, are:

| Check | Assignment limit | Final dose (Gy) | Margin (Gy) | Result |
|---|---:|---:|---:|---|
| Minimum PTV dose | ≥ 40 Gy | 40.013711 | 0.013711 | PASS |
| Maximum OAR dose | ≤ 16 Gy | 8.409217 | 7.590783 | PASS |
| Maximum shell dose | ≤ 20 Gy | 19.689639 | 0.310361 | PASS |

All three dosimetric constraints are satisfied at the evaluated and refined positions.

The sampled PTV has 100% prescription coverage. However, the dose distribution is nonuniform.

| Additional PTV metric | Dose (Gy) |
|---|---:|
| Sampled maximum dose | 77.667902 |
| Isocenter dose | 76.041712 |
| Mean dose | 64.602923 |

The selected exposure is the shortest tested 0.1-minute increment satisfying target coverage for the retained beam mask.

This does not establish an optimum over all possible beam masks or treatment configurations.

## 4. Q12: Design of Three-Dimensional Dose Computation

### 4.1 Evaluation Domain

The three-dimensional dose field covers the PTV, OAR, fall-off evaluation sphere and surrounding tissue.

A 5 mm margin is added around the combined bounding region of the OAR and the 35 mm sphere centered on the PTV.

| Axis | Minimum (mm) | Maximum (mm) |
|---|---:|---:|
| X | -70 | 20 |
| Y | 20 | 100 |
| Z | -40 | 40 |

The final display volume uses a regular 1 mm grid.

| Grid property | Value |
|---|---:|
| Grid dimensions | 91 × 81 × 81 |
| Total grid positions | 597,051 |
| In-head voxels | 464,919 |
| Display volume data type | Single precision |

The resulting three-dimensional dose field is stored in [dose_field.npz](results/dose_field.npz).

The arrays `x_mm`, `y_mm` and `z_mm` index the dose array in the order `dose_Gy[x, y, z]`.

Values outside the modeled head are stored as NaN for visualization.

The numerical constraint evaluations use double precision before the display volume is saved in single precision.

### 4.2 Efficient Beam Geometry Reuse

The [field evaluator](field.py) stores the following information for each beam:

- Inward-pointing unit direction vector.
- Signed depth at the common isocenter.
- Finite in-head chord length.
- Corresponding head geometry.

For an evaluated point $P$ and common focus $C$, define:

$$
q=P-C
$$

The axial displacement relative to the focus is:

$$
a_i=q\cdot u_i
$$

The signed depth from the skin entry point is:

$$
d_i=d_{C,i}+a_i
$$

where $d_{C,i}$ is the depth of the focus along beam $i$.

The perpendicular distance from the beam centerline is:

$$
r_i=\sqrt{\max(0,\|q\|^2-a_i^2)}
$$

The maximum operation prevents negative square root arguments caused by floating-point rounding.

This formulation reuses the known isocenter geometry and avoids repeatedly calculating ray–ellipsoid intersections.

The DAF and RDF are obtained from the precomputed response tables using linear interpolation.

### 4.3 Rate Matrix and Dose Summation

For $M$ evaluation points and $N$ beams, define a dose rate matrix $Q$ with elements:

$$
Q_{ji}=D_0\mathrm{DAF}(d_{ji})\mathrm{RDF}(r_{ji})
$$

Geometric restrictions ensure that points outside the modeled head and projections outside the finite beam segment contribute zero.

Each matrix element represents a dose rate in Gy/min.

For a beam exposure vector $T$, the cumulative dose vector is:

$$
D=QT
$$

Blocked beams have zero exposure time, while active beams receive the selected exposure.

This formulation allows the same geometry and response calculations to be reused when evaluating different irradiation times and activation masks.

### 4.4 Computational Efficiency

The beam safety ranking orders beams from smallest to largest geometric OAR overlap.

When screening candidate activation masks, cumulative sums of the rate matrix columns are calculated in this safety order.

Each candidate corresponds to retaining a prefix of the ranked beam inventory.

This avoids calculating the entire dose rate matrix separately for every candidate mask.

The final dose evaluator processes batches of 4,096 spatial positions.

For a double-precision matrix containing 201 beam columns, the approximate memory requirement is:

$$
4096(201)(8)=6586368\ \mathrm{bytes}
$$

This corresponds to approximately 6.3 MiB per rate matrix, excluding intermediate arrays.

Batching reduces memory requirements while allowing vectorized numerical computation.

## 5. Sampling Strategy and Numerical Convergence

### 5.1 Interior and Boundary Sampling

Each spherical anatomical region is sampled using:

- A regular Cartesian interior grid.
- A Fibonacci surface mesh.
- Six additional axial surface points.

The interior grid evaluates the volumetric dose distribution, while the surface points improve the detection of limiting doses near anatomical boundaries.

For a sphere of radius $R$ and nominal spacing $h$, the number of Fibonacci surface samples is:

$$
N=\mathrm{ceil}\left(\frac{4\pi R^2}{h^2}\right)
$$

Six axial points are subsequently added.

The sampling strategy begins at a coarse resolution and progressively refines the evaluation:

- 4 mm.
- 2 mm.
- 1 mm.
- 0.5 mm.

A separate boundary verification is performed at 0.25 mm nominal spacing.

### 5.2 Fall-Off Shell Evaluation

The complete spherical shell with radius 35 mm is generated around the PTV center.

| Fine shell sampling property | Number of points |
|---|---:|
| Total shell points | 61,582 |
| Points inside head ellipsoid | 50,034 |
| Points outside head ellipsoid | 11,548 |

Outside-head points contribute zero under the assignment model and are omitted from the colored shell visualization.

The reported maximum shell dose occurs within the modeled head.

### 5.3 Numerical Convergence Results

The final activation mask and exposure time of 103.0 minutes are held fixed while the evaluation resolution is refined.

| Nominal spacing | PTV points | OAR points | Shell points | Total points |
|---|---:|---:|---:|---:|
| 4 mm | 434 | 434 | 969 | 1,837 |
| 2 mm | 2,504 | 2,504 | 3,855 | 8,863 |
| 1 mm | 16,831 | 16,831 | 15,400 | 49,062 |
| 0.5 mm | 124,247 | 124,247 | 61,582 | 310,076 |

The corresponding dosimetric results are:

| Nominal spacing | PTV minimum (Gy) | OAR maximum (Gy) | Shell maximum (Gy) | Result |
|---|---:|---:|---:|---|
| 4 mm | 40.161853 | 8.182363 | 19.635871 | PASS |
| 2 mm | 40.023177 | 8.373871 | 19.661919 | PASS |
| 1 mm | 40.027226 | 8.381984 | 19.685487 | PASS |
| 0.5 mm | 40.017255 | 8.401531 | 19.683413 | PASS |

The complete convergence results are available in [convergence.csv](results/convergence.csv).

### 5.4 Convergence Analysis

Reducing the sampling spacing from 1 mm to 0.5 mm produces the following absolute differences:

| Dosimetric metric | Absolute difference (Gy) |
|---|---:|
| PTV minimum | 0.009971 |
| OAR maximum | 0.019547 |
| Shell maximum | 0.002074 |

All three changes are smaller than 0.021 Gy.

However, the number of evaluation points increases by a factor of approximately:

$$
\frac{310076}{49062}\approx6.32
$$

This demonstrates the trade-off between computational cost and spatial resolution.

The limiting dose values remain reasonably stable across the finer resolutions, and all evaluated resolutions satisfy the three dose constraints.

The surface meshes are not nested, so the sampled extrema are not necessarily monotonic between resolutions. Earlier limiting samples are retained during final numerical refinement.

The small margin above the prescribed minimum PTV dose warrants additional boundary validation.

### 5.5 Local Extremum Refinement

Local numerical searches are performed to improve the estimates of:

- Minimum PTV dose.
- Maximum OAR dose.
- Maximum dose on the 35 mm shell.

The implementation uses the Nelder–Mead optimization method, initialized from the six most extreme fine-resolution samples for each region.

Candidate search points are projected onto the corresponding spherical surface:

$$
P_s=C+R\frac{v}{\|v\|}
$$

The local search minimizes the PTV dose rate or maximizes the OAR and shell dose rates.

Interior extrema and limiting points found at earlier sampling resolutions are retained.

This approach reduces dependence on the precise placement of the discrete sampling grid, but does not mathematically guarantee global extrema.

## 6. Q13: Three-Dimensional Dose Analysis

### 6.1 Dose Distribution Visualization

The three-dimensional dose distribution is visualized using three representative MRI slices:

- Axial slice at Z = 0 mm through the PTV center.
- Coronal slice at Y = 60 mm through the PTV center.
- Axial slice at Z = 20 mm through the OAR center.

The dose visualization includes:

- PTV boundary.
- OAR boundary.
- The 35 mm fall-off sphere boundary where it intersects the slice.
- The 40 Gy prescription contour.
- A dose color scale in Gy.

![Dose through the PTV and OAR](results/slices.png)

The plots demonstrate concentration of dose around the common isocenter, together with a reduction in dose toward the OAR and surrounding tissue.

The bright interior target region also demonstrates the nonuniformity of the PTV dose distribution.

The displayed slices provide visual support for the numerical results, while the full three-dimensional sampling and refinement determine the evaluated constraint results.

### 6.2 PTV Coverage

Target coverage is evaluated as the percentage of sampled PTV points receiving at least the prescribed dose:

$$
V_{40}=100\frac{N(D\geq40)}{N_{\mathrm{PTV}}}
$$

For the final treatment configuration:

$$
V_{40}=100
$$

Therefore, all evaluated PTV points receive at least 40 Gy, corresponding to 100% sampled prescription coverage.

The refined minimum PTV dose is:

$$
D_{\mathrm{PTV,min}}=40.013711\ \mathrm{Gy}
$$

The sampled maximum PTV dose is:

$$
D_{\mathrm{PTV,max}}=77.667902\ \mathrm{Gy}
$$

The sampled peak corresponds to approximately 194.17% of the prescription dose.

Although the coverage requirement is met, the substantial difference between the minimum and maximum PTV doses demonstrates nonuniform target irradiation.

The elevated interior dose is consistent with the convergence of many beam centerlines near the isocenter and the flat central region of the radial response profiles.

### 6.3 OAR Protection

The refined maximum OAR dose is:

$$
D_{\mathrm{OAR,max}}=8.409217\ \mathrm{Gy}
$$

The margin below the prescribed 16 Gy constraint is:

$$
16-8.409217=7.590783\ \mathrm{Gy}
$$

The OAR receives dose despite the zero geometric overlap classification of the active beams.

This occurs because the radial dose response extends to 22.5 mm, beyond the nominal geometric beam radius of 15 mm.

The geometric overlap metric therefore provides an initial beam classification rather than a complete dosimetric guarantee.

### 6.4 Dose Fall-Off

The refined maximum dose on the 35 mm evaluation shell is:

$$
D_{\mathrm{shell,max}}=19.689639\ \mathrm{Gy}
$$

The remaining margin below the permitted maximum is:

$$
20-19.689639=0.310361\ \mathrm{Gy}
$$

The evaluated shell therefore satisfies the prescribed fall-off requirement.

### 6.5 Refined Limiting Positions

The limiting positions identified during numerical refinement are:

| Quantity | X (mm) | Y (mm) | Z (mm) | Dose (Gy) |
|---|---:|---:|---:|---:|
| PTV minimum | -36.494512 | 63.190344 | -13.139369 | 40.013711 |
| OAR maximum | -11.105587 | 53.942422 | 10.719739 | 8.409217 |
| Shell maximum | -51.244408 | 34.150475 | 10.270210 | 19.689639 |

The complete coordinates are available in [extrema.csv](results/extrema.csv).

These results identify the specific spatial positions governing the final evaluated dose constraints rather than relying exclusively on the isocenter dose.

## 7. Dose–Volume Analysis

### 7.1 Cumulative Dose–Volume Histogram

The cumulative dose–volume curves describe the proportion of each sampled anatomical volume receiving at least a specified dose.

The analysis uses 112,931 equal-volume interior grid points per sphere.

Additional surface samples are excluded from the dose–volume calculation to avoid disproportionately weighting the anatomical boundaries.

![Dose-volume histogram and fall-off shell](results/coverage.png)

The PTV curve is compared against the 40 Gy prescription, while the OAR curve is compared against the 16 Gy constraint.

### 7.2 Volume Statistics

The following metrics are obtained from [volume.csv](results/volume.csv):

| Dose metric | PTV | OAR |
|---|---:|---:|
| Interior evaluation points | 112,931 | 112,931 |
| Mean dose (Gy) | 64.602923 | 0.240511 |
| D95 (Gy) | 49.458759 | 0.000000 |
| D50 (Gy) | 64.851251 | 0.000000 |
| D2 (Gy) | 76.962956 | 2.835649 |
| V40 (%) | 100.00 | 0.00 |

The dose–volume metrics are interpreted as follows:

- D95: Dose reached by approximately 95% of the sampled volume.
- D50: Median sampled dose.
- D2: Dose reached by approximately 2% of the sampled volume.
- V40: Percentage of sampled volume receiving at least 40 Gy.

### 7.3 Interpretation of Dose Distribution

The PTV mean dose of approximately 64.603 Gy and D95 of approximately 49.459 Gy demonstrate that most of the sampled target receives more than the prescribed minimum.

However, the PTV D2 of approximately 76.963 Gy indicates substantial high-dose exposure within a small target volume fraction.

The OAR mean dose of approximately 0.241 Gy is substantially smaller than its maximum observed dose of 8.409 Gy. This indicates that the maximum represents a localized dose concentration rather than uniform OAR exposure.

The OAR median dose of zero indicates that at least half of its sampled volume receives zero modeled dose.

The zero geometric overlap of the active beams supports OAR protection but does not eliminate dose from the radial penumbra.

The grey region in the shell map corresponds to positions outside the modeled head, rather than missing dose calculations within the anatomical model.

The numerical shell maximum determines the constraint evaluation rather than the visualization color scale alone.

## 8. Q14: Iterative Treatment Plan Adjustment

The treatment plan follows the prioritized adjustment sequence specified in the assignment.

### 8.1 Baseline Beam Configuration

The initial nominal beam diameter is set to the PTV diameter of 30 mm.

Using the geometric safety ranking established in the Beam Safety module:

- All 122 beams with zero geometric OAR overlap are initially active.
- All 79 beams with positive geometric OAR overlap are initially blocked.

| Ring | Initially active | Initially blocked | Total |
|---|---:|---:|---:|
| A | 22 | 22 | 44 |
| B | 24 | 20 | 44 |
| C | 27 | 12 | 39 |
| D | 26 | 13 | 39 |
| E | 23 | 12 | 35 |
| Total | 122 | 79 | 201 |

The initial exposure is calculated from the dose rate at the PTV center.

The cumulative isocenter dose rate is approximately:

$$
\dot{D}(C)=0.738269053\ \mathrm{Gy/min}
$$

The initial exposure time is:

$$
T_{\mathrm{center}}=\frac{40}{0.738269053}
$$

$$
T_{\mathrm{center}}\approx54.180789\ \mathrm{min}
$$

Rounding upward to the next 0.1-minute increment gives:

$$
T_{\mathrm{center}}=54.2\ \mathrm{min}
$$

The baseline configuration satisfies the OAR and fall-off constraints but does not provide complete PTV coverage.

### 8.2 Irradiation Time Adjustment

The initial isocenter-based exposure is insufficient because the minimum PTV dose occurs away from the focus.

For a fixed activation mask, dose scales linearly with irradiation time.

The required exposure is therefore determined using the lowest evaluated PTV dose rate:

$$
T_{\mathrm{required}}=\frac{D_{\mathrm{prescription}}}{\dot{D}_{\mathrm{PTV,min}}}
$$

The refined minimum PTV dose rate is approximately:

$$
\dot{D}_{\mathrm{PTV,min}}=0.388482635\ \mathrm{Gy/min}
$$

Therefore:

$$
T_{\mathrm{required}}\approx102.964705\ \mathrm{min}
$$

The exposure is rounded upward to the next 0.1-minute increment:

$$
T_{\mathrm{final}}=0.1\left\lceil\frac{T_{\mathrm{required}}}{0.1}\right\rceil
$$

$$
T_{\mathrm{final}}=103.0\ \mathrm{min}
$$

At 102.9 minutes, the refined cold point would receive:

$$
D_{\mathrm{PTV,min}}(102.9)\approx39.974863\ \mathrm{Gy}
$$

This is below the 40 Gy prescription.

Consequently, 103.0 minutes is the shortest tested exposure increment satisfying the evaluated minimum target dose for the retained beam configuration.

### 8.3 Comparison of Planning Stages

The planning stages evaluated using 0.5 mm nominal spacing are:

| Planning stage | Time (min) | PTV minimum (Gy) | PTV maximum (Gy) | OAR maximum (Gy) | Shell maximum (Gy) |
|---|---:|---:|---:|---:|---:|
| Center-based baseline | 54.2 | 21.058 | 40.870 | 4.421 | 10.358 |
| Irradiation time adjustment | 103.0 | 40.017 | 77.668 | 8.402 | 19.683 |
| Final sampled verification | 103.0 | 40.017 | 77.668 | 8.402 | 19.683 |

| Planning stage | Active beams | Sampled PTV coverage | Result |
|---|---:|---:|---|
| Center-based baseline | 122 | 7.667% | FAIL |
| Irradiation time adjustment | 122 | 100% | PASS |
| Final sampled verification | 122 | 100% | PASS |

The baseline PTV minimum of 21.058 Gy demonstrates that prescribing dose using only the isocenter is insufficient.

Increasing the exposure time by 48.8 minutes improves complete sampled target coverage without changing the isocenter, beam diameter or activation mask.

The increased exposure also raises the OAR and shell doses, making it necessary to reevaluate both constraints rather than considering target coverage alone.

The complete stage results are available in [stages.csv](results/stages.csv).

### 8.4 Beam Mask Sensitivity Analysis

The assignment permits progressively reopening blocked beams in increasing order of geometric OAR overlap.

To examine the effect of this adjustment, 80 candidate beam configurations, including the initial mask, are evaluated using a 2 mm nominal sampling grid.

Each candidate is assigned an exposure time based on its minimum sampled PTV dose rate.

Representative results are:

| Active beams | Time (min) | PTV minimum (Gy) | PTV maximum (Gy) | OAR maximum (Gy) | Shell maximum (Gy) | Result |
|---|---:|---:|---:|---:|---:|---|
| 122 | 103.0 | 40.023 | 77.666 | 8.374 | 19.662 | PASS |
| 123 | 101.9 | 40.015 | 77.599 | 8.508 | 19.452 | PASS |
| 124 | 101.0 | 40.032 | 77.605 | 8.668 | 19.405 | PASS |
| 170 | 74.5 | 40.031 | 75.376 | 15.947 | 14.681 | PASS |
| 171 | 74.0 | 40.052 | 75.290 | 16.174 | 14.583 | FAIL |
| 201 | 64.3 | 40.016 | 73.633 | 23.328 | 13.399 | FAIL |

The first reopened beam, A27, has the smallest positive geometric OAR overlap.

Reopening A27 reduces the estimated exposure from 103.0 to 101.9 minutes, while increasing the estimated OAR maximum from 8.374 to 8.508 Gy.

The complete screening results show:

| Screening result | Number of configurations |
|---|---:|
| Total evaluated | 80 |
| Passing constraints | 49 |
| Failing constraints | 31 |

Configurations containing 122–170 active beams satisfy the three constraints on the coarse screening grid.

The first failing configuration contains 171 active beams, for which the OAR maximum exceeds 16 Gy.

Using all 201 beams reduces the required exposure time further, but the estimated OAR maximum rises to 23.328 Gy, violating the permitted limit.

The complete candidate results are available in [mask_screen.csv](results/mask_screen.csv).

### 8.5 Final Beam Mask Selection

The original 122-beam configuration satisfies all evaluated constraints after exposure time adjustment alone.

Although reopening beams can reduce exposure time and improve some other metrics, it also introduces additional geometric OAR overlap and increases the estimated maximum OAR dose.

For example, the 170-beam configuration has a shorter estimated exposure of 74.5 minutes but an OAR maximum of 15.947 Gy, leaving only approximately 0.053 Gy of margin below the OAR constraint.

The original 122-beam configuration is retained because it is the first feasible configuration in increasing overlap order and provides substantially more OAR dose margin.

This decision prioritizes organ protection and the assignment's adjustment sequence rather than globally minimizing exposure time or maximum PTV dose.

The final beam mask remains identical to the initial geometric safety classification:

| Beam classification | Initial | Final |
|---|---:|---:|
| Active | 122 | 122 |
| Blocked | 79 | 79 |
| Reopened | — | 0 |

The complete configuration is recorded in [mask.csv](results/mask.csv).

The elevated target dose remains a limitation of the selected configuration. The alternative masks were screened for comparison but were not all subjected to the same fine-resolution refinement as the selected plan.

**Final Beam Diameter Justification.** Although the initial beam diameter of 30 mm was derived from the prescribed PTV radius of 15 mm, a numerical sensitivity analysis was performed using [compare_diameters.py](../compare_diameters.py) to compare diameters of 28, 30 and 32 mm. For each diameter, the geometric OAR overlap ranking, beam activation mask, radial dose response and required irradiation time were recalculated. All three selected configurations satisfied the refined dosimetric constraints and passed the 0.25 mm boundary verification. The 28 mm configuration increased the maximum PTV dose to 88.618 Gy, whereas the 32 mm configuration reduced the maximum PTV dose to 69.911 Gy but increased the maximum OAR dose to 13.291 Gy and required reopening eight initially blocked beams. The 30 mm configuration retained a maximum PTV dose of 77.668 Gy and a maximum OAR dose of 8.409 Gy without reopening any blocked beams. Consequently, the 30 mm diameter was retained as a compromise between reducing target overdosage, preserving OAR protection and satisfying the dose fall-off requirement. This numerical comparison supports the final diameter selection rather than relying solely on the anatomical PTV dimensions.

### 8.6 Justification for Avoiding Additional Adjustments

The assignment identifies several progressively more complex adjustment options.

| Adjustment option | Applied to final plan? | Justification |
|---|---|---|
| Irradiation time adjustment | Yes | Achieved complete sampled PTV coverage. |
| Additional beam reopening | No | The initial 122-beam mask satisfies all refined constraints. |
| Multiple irradiation segments | No | A single exposure satisfies the evaluated constraints. |
| Multiple isocenters | No | The prescribed single isocenter satisfies the constraints. |
| Beam diameter adjustments in 2 mm increments | Evaluated; 30 mm retained | Numerical comparison demonstrates a favorable compromise between target overdosage, OAR protection and dose fall-off. |

Alternative beam diameters of 28 mm and 32 mm were evaluated using [compare_diameters.py](../compare_diameters.py), with the geometric safety ranking, radial dose response and irradiation time recalculated for each diameter.

Based on the dosimetric comparison presented in Section 8.5, the original 30 mm diameter is retained. The final single-shot configuration satisfies all evaluated constraints without requiring additional irradiation segments or isocenters.

## 9. Final Numerical Verification

### 9.1 Refined Results

Local extremum refinement produces:

| Constraint | 0.5 mm fine-grid result (Gy) | Refined result (Gy) |
|---|---:|---:|
| Minimum PTV dose | 40.017255 | 40.013711 |
| Maximum OAR dose | 8.401531 | 8.409217 |
| Maximum shell dose | 19.683413 | 19.689639 |

The refined results provide more conservative estimates of the limiting doses while preserving the same pass/fail decisions.

The refinement procedure successfully verifies the first candidate containing 122 active beams. Therefore, no further candidate masks require refinement under the implemented selection strategy.

The complete refinement results are available in [refinement.csv](results/refinement.csv).

### 9.2 Independent Boundary Resampling

The saved final beam mask is additionally evaluated using a separately generated boundary mesh with 0.25 mm nominal spacing.

From the repository root, execute:

```bash
python -m planning.verify
```

The observed verification results were:

```text
Beams 201, active 122
Maximum ellipsoid equation residual 1.01e-14
Maximum distance from beam axis to isocenter 4.26e-14 mm
Boundary resampling at 0.25 mm nominal spacing
PTV 45245 points, min 40.014557 Gy
OAR 45245 points, max 8.407453 Gy
Shell 246307 points, max 19.688653 Gy
```

| Region | Boundary points | Verified dose (Gy) | Result |
|---|---:|---:|---|
| PTV | 45,245 | 40.014557 minimum | PASS |
| OAR | 45,245 | 8.407453 maximum | PASS |
| Shell | 246,307 | 19.688653 maximum | PASS |

The dense boundary resampling confirms the same dosimetric pass/fail decisions as the fine-grid analysis and local extremum refinement.

This verification uses a separately generated set of boundary points but retains the same underlying dose computation model.

The refined PTV margin is only approximately 0.014 Gy, so numerical uncertainty remains particularly relevant for the target coverage requirement.

Discrete boundary sampling and local numerical searches cannot prove that every continuous point satisfies the constraints.

The complete verification output is available in [validation.txt](../validation.txt).

## 10. Software Implementation

### 10.1 Directory Structure

```text
planning/
├── __init__.py
├── __main__.py
├── analysis.py
├── field.py
├── plots.py
├── test_planning.py
├── transcript.md
├── verify.py
├── README.md
└── results/
    ├── convergence.csv
    ├── coverage.png
    ├── dose_field.npz
    ├── extrema.csv
    ├── mask.csv
    ├── mask_screen.csv
    ├── refinement.csv
    ├── slices.png
    ├── stages.csv
    └── volume.csv
```

### 10.2 Main Functions and Data Structures

| Function or class | Description |
|---|---|
| `Field` | Stores beam geometry and performs vectorized dose rate and dose calculations. |
| `in_head()` | Determines whether evaluation points lie within the modeled head. |
| `surface()` | Generates spherical boundary samples. |
| `ball()` | Generates spherical interior and boundary samples. |
| `regions()` | Constructs the PTV, OAR and fall-off evaluation regions. |
| `rounded()` | Rounds irradiation time upward to the next 0.1-minute increment. |
| `screen()` | Evaluates candidate activation masks in geometric safety order. |
| `refine()` | Performs local searches for limiting dose values. |
| `evaluate()` | Evaluates sampling convergence and determines the required exposure time. |
| `metrics()` | Calculates dosimetric metrics and evaluates the constraints. |
| `grid()` | Generates the three-dimensional display dose field. |
| `run()` | Executes the complete planning analysis and exports results. |
| `draw()` | Generates dose slices, cumulative dose–volume curves and shell visualization. |
| `verify()` | Performs denser boundary verification of the saved plan. |

### 10.3 Generated Results

| Result file | Contents |
|---|---|
| [mask.csv](results/mask.csv) | Final beam classifications and exposure times |
| [stages.csv](results/stages.csv) | Baseline and adjusted dose metrics |
| [mask_screen.csv](results/mask_screen.csv) | Comparison of 80 candidate beam configurations |
| [convergence.csv](results/convergence.csv) | Dose metrics across four sampling resolutions |
| [extrema.csv](results/extrema.csv) | Coordinates and doses of limiting positions |
| [refinement.csv](results/refinement.csv) | Final refined constraint evaluations |
| [volume.csv](results/volume.csv) | PTV and OAR dose–volume statistics |
| [dose_field.npz](results/dose_field.npz) | Three-dimensional dose field |
| [slices.png](results/slices.png) | Representative dose distribution slices |
| [coverage.png](results/coverage.png) | Cumulative dose–volume curves and fall-off shell map |

### 10.4 Reproducing the Final Treatment Plan

From the repository root, execute:

```bash
python -m planning
```

This command executes the candidate mask screening, dose evaluation and refinement workflow. It regenerates the planning CSV results, dose volume and visualization figures.

To independently resample the boundaries of the saved treatment configuration:

```bash
python -m planning.verify
```

## 11. Unit Testing

### 11.1 Planning Unit Tests

From the repository root, execute:

```bash
python -m unittest planning.test_planning -v
```

| Unit test | Validation objective | Result |
|---|---|---|
| `test_hand_doses` | Agreement with analytical single-beam and cumulative dose calculations | PASS |
| `test_vectorized_matches_scalar` | Agreement between scalar and vectorized dose evaluation | PASS |
| `test_ranking_convergence` | Preservation of beam ranking at increased overlap integration resolution | PASS |
| `test_saved_plan` | Verification of the saved activation mask, dose constraints and refined extrema | PASS |
| `test_saved_volume` | Correct three-dimensional array dimensions and saved isocenter dose | PASS |

The saved-plan test also verifies that reducing the exposure from 103.0 to 102.9 minutes would cause the refined minimum PTV dose to fall below the prescription.

The observed planning unit test results were:

```text
Ran 5 tests
OK
```

All five planning unit tests passed successfully.

### 11.2 Full Repository Integration Testing

To verify integration across all assignment modules:

```bash
python -m unittest discover -v
```

The previously observed results were:

```text
Ran 31 tests
OK
```

All 31 repository tests passed successfully.

## 12. Limitations

- Anatomical structures are approximated using simplified ellipsoidal and spherical models.
- The dose model uses the prescribed DAF and RDF rather than a patient-specific radiation transport calculation.
- The sampled PTV maximum of 77.668 Gy demonstrates substantial target dose nonuniformity.
- The selected mask prioritizes OAR protection but does not establish a global optimum for target dose uniformity or exposure time.
- Alternative masks are screened at 2 mm spacing and are not all independently evaluated at the final refinement resolution.
- The refined minimum PTV dose has a small margin above the 40 Gy prescription.
- Floating-point rounding near exact beam entry and exit boundaries can affect numerical dose eligibility comparisons.
- Discrete sampling and local optimization cannot mathematically guarantee compliance at every continuous point.
- The numerical results validate the simplified assignment model rather than establish clinical treatment suitability.

## 13. Conclusion

A three-dimensional Gamma Knife dose computation and iterative forward planning workflow was successfully implemented using the instructor's beam geometry and the prescribed anatomical and dose response parameters.

The initial 122-beam configuration with a 54.2-minute exposure failed to provide adequate PTV coverage, producing a minimum sampled target dose of approximately 21.058 Gy.

Increasing the exposure to 103.0 minutes allowed the evaluated PTV coverage requirement to be satisfied while retaining the initial zero-geometric-overlap activation mask.

The final refined dosimetric results were:

- Minimum PTV dose: 40.013711 Gy.
- Maximum OAR dose: 8.409217 Gy.
- Maximum dose 20 mm beyond the PTV surface: 19.689639 Gy.
- Sampled PTV coverage: 100%.

All three evaluated dose constraints were satisfied using one isocenter, one irradiation segment, a 30 mm nominal beam diameter and 122 active beams.

Coarse-to-fine sampling, local extremum refinement and separate 0.25 mm boundary resampling produced consistent constraint evaluations.

All five planning unit tests and all 31 repository tests passed successfully.

The selected configuration provides a feasible and reproducible solution under the assignment's simplified model, while the observed target dose nonuniformity, small coverage margin and absence of global optimization remain important limitations.

[Assignment Guide](../README.md#assignment-guide)
