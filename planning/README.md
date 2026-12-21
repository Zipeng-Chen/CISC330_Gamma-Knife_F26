# Dose computation and plan adjustment

[Study Q&A · Q12–Q14](transcript.md)

## Final shot

Use one isocentre at (−30, 60, 0) mm, one exposure of **103.0 minutes**, and a **30 mm** nominal beam diameter. [The mask](results/mask.csv) specifies the exposure for each workbook ID. The 122 beams with zero geometric OAR overlap remain active. The other 79 stay blocked.

| Check | Assignment limit | Final result including local refinement | Margin |
|---|---:|---:|---:|
| Minimum PTV dose | ≥ 40 Gy | 40.014 Gy | 0.014 Gy |
| Maximum OAR dose | ≤ 16 Gy | 8.409 Gy | 7.591 Gy |
| Maximum dose 20 mm beyond the PTV | ≤ 20 Gy | 19.690 Gy | 0.310 Gy |

The sampled PTV has 100% coverage, but the distribution is uneven. Its sampled maximum is 77.668 Gy and the isocentre receives 76.042 Gy. A wide plateau in each beam profile and convergence of many beams near the centre explain the high interior dose. The model gives no upper target limit. The selected exposure is the shortest tested 0.1-minute increment meeting coverage with the initial mask. This does not establish an optimum over all possible masks.

![Dose through the PTV and OAR](results/slices.png)

## Adjustment sequence

1. Start with a geometric cylinder diameter of 2 × 15 = 30 mm to match the PTV cross-section. Block every positive OAR overlap. Setting time from the dose rate at the isocentre alone gives 54.2 minutes after upward rounding. The outer PTV is underdosed.
2. Divide the prescription by the lowest sampled PTV rate and round up to the next 0.1 minute. For this mask, 102.9 minutes would give about 39.975 Gy at the refined cold point. At 103.0 minutes the three checks pass.
3. As a sensitivity check, open the remaining beams in order of increasing overlap and retime each mask on the 2 mm grid. The first reopening (A27) shortens exposure to 101.9 minutes, while raising the estimated OAR maximum from 8.374 to 8.508 Gy. Using all 201 beams would raise it to 23.328 Gy, beyond the limit. Keep the first feasible mask to prioritize organ protection.
4. The initial mask meets the sampled constraints through timing alone. Additional segments, shifted isocentres and 2 mm diameter adjustments were unnecessary. A different diameter would require both a new safety ranking and a new radial profile.

| 0.5 mm evaluation | Minutes | PTV minimum | PTV maximum | OAR maximum | Shell maximum |
|---|---:|---:|---:|---:|---:|
| Centre-based baseline | 54.2 | 21.058 | 40.870 | 4.421 | 10.358 |
| Time adjustment | 103.0 | 40.017 | 77.668 | 8.402 | 19.683 |

Doses are in Gy. [Stages](results/stages.csv) count all samples including extra surface points. [Mask sweep](results/mask_screen.csv) covers 80 alternatives including the initial mask. [Refined extrema](results/extrema.csv) record the limiting positions. [Verification](results/refinement.csv) gives the final comparison after the surface searches.

## Sampling and computation

The [field evaluator](field.py) stores each beam's unit direction and depth at the common focus. For displacement q from that focus, the axial offset is q · u and radial distance is √(‖q‖² − (q · u)²). Add the offset to the focus depth and interpolate the two response tables. For each set of points this gives a matrix of rates in Gy/min. Multiplying by beam exposure times yields total Gy. Cumulative sums in safety order reuse the rates across all candidate masks. The final computation uses batches of 4,096 positions, about 6.3 MiB per double-precision matrix of 201 columns, plus intermediate arrays.

The [3D field](results/dose_field.npz) spans X = −70 to 20, Y = 20 to 100 and Z = −40 to 40 mm. A 5 mm margin around the union of the OAR and test sphere includes surrounding tissue. The 1 mm field contains 464,919 in-head voxels. Values outside the head are stored as NaN for display. The arrays `x_mm`, `y_mm` and `z_mm` index `dose_Gy[x, y, z]` in that order. Dose checks use double precision before saving the display volume in single precision.

The [analysis](analysis.py) samples each sphere on a regular interior grid plus a Fibonacci surface mesh and six axial points. The fall-off test is at radius 15 + 20 = **35 mm** from the PTV centre. The complete shell is generated. Of 61,582 fine shell points, 50,034 are inside the ellipsoid. Outside-head points contribute zero and are omitted from the coloured shell map. The shell maximum occurs in tissue.

| Nominal spacing | PTV minimum | OAR maximum | Shell maximum | Total evaluation points |
|---|---:|---:|---:|---:|
| 4 mm | 40.162 | 8.182 | 19.636 | 1,837 |
| 2 mm | 40.023 | 8.374 | 19.662 | 8,863 |
| 1 mm | 40.027 | 8.382 | 19.685 | 49,062 |
| 0.5 mm | 40.017 | 8.402 | 19.683 | 310,076 |

The [convergence data](results/convergence.csv) hold time fixed at 103.0 minutes. Moving from 1 to 0.5 mm changes each limiting metric by less than 0.021 Gy at about 6.3 times the point count. The surface grids are not nested. We retain earlier extrema and start local searches from six extreme samples on each sphere. A separate [0.25 mm boundary check](../validation.txt) confirms the same pass/fail decisions. The small target margin warrants caution. Discrete sampling and local searches cannot prove a bound at every point.

![Dose-volume histogram and fall-off shell](results/coverage.png)

The [volume statistics](results/volume.csv) and cumulative curves use 112,931 equal-volume interior points per sphere and exclude extra surface samples. Mean PTV dose is 64.603 Gy. The dose reached by 95% of its volume is 49.459 Gy. The OAR mean is 0.241 Gy. Although geometric overlap is zero for the active set, the penumbra extends to 22.5 mm and deposits dose outside the nominal 15 mm radius. The grey patch in the shell map lies beyond the modelled head.
