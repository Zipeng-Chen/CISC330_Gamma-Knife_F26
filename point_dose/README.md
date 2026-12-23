# Point Dose — Q10 and Q11

[Study Q&A · Q10–Q11](transcript.md) · [Dose Functions](dose.py) · [Hand Checks](test_dose.py) · [Full-Plan Checks](../planning/test_planning.py)

## 1. Objective

The objective of this module is to calculate the radiation dose delivered to an arbitrary point in the MRI coordinate system by one Gamma Knife beam and by the combined contributions of all active beams.

The module addresses two assignment tasks:

| Task | Objective |
|---|---|
| Q10 — Point Dose from One Beam | Calculate the dose contribution from an individual beam using its depth and radial response factors. |
| Q11 — Point Dose from All Beams | Calculate the cumulative dose by summing the contributions of all enabled beams. |

The module combines the geometric calculations, beam safety classifications and dose response functions established in the preceding modules.

## 2. Parameters and Assumptions

The beam geometry is obtained from the Beam Geometry module, while the effective source rate and lookup tables are obtained from the Dose Tables module.

| Parameter | Value |
|---|---:|
| Number of beams | 201 |
| Nominal commissioning rate | 0.01 Gy/min per beam |
| Effective dose rate | 0.007587117875 Gy/min per beam |
| Nominal beam diameter | 30 mm |
| Nominal beam radius | 15 mm |
| Maximum RDF support radius | 22.5 mm |
| Head semiaxes | (80, 100, 80) mm |
| Head center | (0, 0, 0) mm |
| Planning isocenter | (-30, 60, 0) mm |

The DAF and RDF are dimensionless relative dose response factors. Exposure time is expressed in minutes, and the resulting dose is expressed in grays (Gy).

Each beam is modeled using its finite skin-to-exit centerline segment and the prescribed axial and radial response functions.

## 3. Point Dose from One Beam

### 3.1 Geometric Coordinates

For an arbitrary point $P$, let:

- $E_i$ represent the skin entry point of beam $i$.
- $u_i$ represent its inward-pointing unit direction vector.
- $L_i$ represent its in-head chord length.

The signed axial depth from the skin entry point is:

$$
d_i=(P-E_i)\cdot u_i
$$

The perpendicular radial distance from the beam centerline is:

$$
r_i=\|P-E_i-d_iu_i\|
$$

These quantities are calculated using the existing Beam Geometry implementation.

### 3.2 Single-Beam Dose Model

For an active beam and a geometrically valid point, the dose contribution is:

$$
D_i(P)=T_iD_0\mathrm{DAF}(d_i)\mathrm{RDF}(r_i)
$$

where:

- $T_i$ is the beam exposure time in minutes.
- $D_0$ is the effective per-beam dose rate in Gy/min.
- DAF is the relative depth-dependent dose response.
- RDF is the relative radial dose response.

The effective source rate is:

$$
D_0=0.007587117875\ \mathrm{Gy/min}
$$

The units of the calculation are consistent:

$$
\mathrm{min}\times\frac{\mathrm{Gy}}{\mathrm{min}}\times1\times1
=\mathrm{Gy}
$$

The dose rate at an arbitrary point is therefore:

$$
\dot{D}_i(P)=D_0\mathrm{DAF}(d_i)\mathrm{RDF}(r_i)
$$

The exposure time is applied once to convert this rate into absorbed dose.

### 3.3 Geometric and Activation Conditions

The implementation returns zero contribution when:

- The beam is blocked.
- The point lies outside the modeled head ellipsoid.
- The signed axial depth is negative.
- The signed axial depth exceeds the in-head chord length.
- The radial or depth response factor evaluates to zero.

The modeled head interior satisfies:

$$
\frac{x^2}{80^2}+\frac{y^2}{100^2}+\frac{z^2}{80^2}\leq1
$$

The implementation includes a small numerical tolerance of 10⁻¹² in the ellipsoid containment check.

The valid axial interval for a beam is:

$$
0\leq d_i\leq L_i
$$

This ensures that points before skin entry or beyond the exit plane do not receive a contribution.

The beam is not terminated at the isocenter. Valid points beyond the focus remain eligible to receive dose until the end of the modeled in-head segment.

The radial response also extends beyond the nominal 15 mm beam radius, reaching zero at 22.5 mm for the prescribed beam diameter.

## 4. Analytical Verification of Single-Beam Dose

For the analytical verification cases, a synthetic superior beam is directed toward the origin.

Its source position and inward direction are:

$$
S=(0,0,200)\ \mathrm{mm}
$$

$$
u=(0,0,-1)
$$

The corresponding skin entry point is:

$$
E=(0,0,80)\ \mathrm{mm}
$$

The in-head chord length is 160 mm.

An exposure time of 10 minutes is used for these verification cases.

### 4.1 Central Point Dose

Consider the point:

$$
P=(0,0,0)\ \mathrm{mm}
$$

The signed depth and radial distance are:

$$
d=80\ \mathrm{mm}
$$

$$
r=0\ \mathrm{mm}
$$

From the assignment response functions:

$$
\mathrm{DAF}(80)=0.70
$$

$$
\mathrm{RDF}(0)=1.00
$$

The expected dose is:

$$
D(P)=10(0.007587117875)(0.70)(1.00)
$$

$$
D(P)=0.053109825126\ \mathrm{Gy}
$$

The computed result agrees with the hand calculation.

### 4.2 Off-Axis Point Dose

Consider the point:

$$
P=(15,0,20)\ \mathrm{mm}
$$

The axial depth is:

$$
d=80-20=60\ \mathrm{mm}
$$

The perpendicular radial distance is:

$$
r=15\ \mathrm{mm}
$$

The corresponding response factors are:

$$
\mathrm{DAF}(60)=0.80
$$

$$
\mathrm{RDF}(15)=0.50
$$

The expected dose is:

$$
D(P)=10(0.007587117875)(0.80)(0.50)
$$

$$
D(P)=0.030348471501\ \mathrm{Gy}
$$

The computed result agrees with the analytical calculation.

Although the point has a larger depth response factor than the origin, its radial response is reduced to 0.50. Consequently, the resulting dose is lower.

The off-axis dose is approximately 57.14% of the central reference dose, demonstrating the combined effect of the axial and radial response factors.

### 4.3 Dose Beyond the Isocenter

Consider an additional verification point beyond the focus:

$$
P=(0,0,-20)\ \mathrm{mm}
$$

The corresponding depth and radial distance are:

$$
d=100\ \mathrm{mm},\qquad r=0
$$

The response factors are:

$$
\mathrm{DAF}(100)=0.60
$$

$$
\mathrm{RDF}(0)=1.00
$$

Therefore:

$$
D(P)=10(0.007587117875)(0.60)(1.00)
$$

$$
D(P)=0.045522707251\ \mathrm{Gy}
$$

The additional numerical check produced the same result, confirming that valid downstream points are not incorrectly excluded at the isocenter.

### 4.4 Zero-Contribution Cases

The following cases verify the geometric restrictions and radial response limits:

| Test condition | Point (mm) | Expected dose (Gy) |
|---|---|---:|
| Blocked beam | (0, 0, 0) | 0 |
| Before skin entry | (0, 0, 81) | 0 |
| Beyond beam exit | (0, 0, -81) | 0 |
| Outside head ellipsoid | (15, 0, 80) | 0 |
| At the RDF support boundary | (22.5, 0, 0) | 0 |

These conditions prevent contributions from blocked beams, invalid anatomical positions and points outside the modeled response support.

## 5. Q11 — Point Dose from All Beams

### 5.1 Cumulative Dose Calculation

The cumulative dose at a point is calculated by summing the contributions of all active beams.

For 201 beams, define an activation variable $m_i$:

- $m_i=1$ for an active beam.
- $m_i=0$ for a blocked beam.

For a common exposure time $T$, the cumulative dose is:

$$
D_{\mathrm{total}}(P)=T\sum_{i=1}^{201}m_i\dot{D}_i(P)
$$

Equivalently, the dose is the sum of the individual active beam contributions:

$$
D_{\mathrm{total}}(P)=\sum_{i=1}^{201}m_iD_i(P)
$$

The model assumes linear dose superposition. Each beam contributes according to its individual depth and radial response.

The effective rate is applied once per beam before summation.

### 5.2 Orthogonal Beam Verification

Consider two synthetic beams entering from the positive Z and positive X directions and converging at the origin.

| Beam | Source position (mm) | Skin entry point (mm) |
|---|---|---|
| Superior | (0, 0, 200) | (0, 0, 80) |
| Right | (200, 0, 0) | (80, 0, 0) |

At the origin, both beams have:

$$
d=80\ \mathrm{mm},\qquad r=0
$$

Each beam contributes:

$$
D_1=D_2=0.053109825126\ \mathrm{Gy}
$$

When both beams are active:

$$
D_{\mathrm{total}}=D_1+D_2
$$

$$
D_{\mathrm{total}}=0.106219650252\ \mathrm{Gy}
$$

### 5.3 Activation Mask Verification

| Active beams | Expected cumulative dose (Gy) |
|---|---:|
| None | 0 |
| Superior only | 0.053109825126 |
| Right only | 0.053109825126 |
| Both beams | 0.106219650252 |

The symmetrical configuration demonstrates that activating a second beam with an identical contribution doubles the total dose.

Blocking either beam reduces the cumulative dose by half.

For the actual assignment geometry, the isocenter is displaced from the head center. Consequently, different beams may have different depths at the focus, and their individual contributions are not necessarily identical.

The complete cumulative dose must therefore be calculated from the individual beam contributions rather than simply multiplying one beam's dose by the number of active beams.

## 6. Cached and Vectorized Dose Computation

### 6.1 Cached Dose Rates

The `rate_row()` function calculates and stores the dose rate at a point for each beam in the original beam order.

The resulting rate vector is:

$$
q(P)=(\dot{D}_1(P),\dot{D}_2(P),\ldots,\dot{D}_N(P))
$$

Each element is expressed in Gy/min and is independent of exposure time.

The `masked_dose()` function reuses these cached values to evaluate alternative activation masks and exposure times:

$$
D_{\mathrm{total}}(P)=T\sum_{i=1}^{N}m_iq_i(P)
$$

This avoids repeatedly calculating the geometric coordinates and response factors when only the exposure time or activation mask changes.

Changing the focus, beam geometry, effective source rate or response profiles requires recomputing the cached rates.

Beam ordering must remain consistent between the cached rate vector and the activation mask.

### 6.2 Vectorized Dose Evaluation

The [3D evaluator](../planning/field.py) extends the same geometric calculations to batches of spatial points.

For a common isocenter $C$, define the displacement:

$$
w=P-C
$$

The axial displacement relative to the focus for beam $i$ is:

$$
a_i=w\cdot u_i
$$

If $d_{C,i}$ represents the beam depth at the focus, the depth at the evaluated point is:

$$
d_i=d_{C,i}+a_i
$$

The radial distance is:

$$
r_i=\sqrt{\max(0,\|w\|^2-a_i^2)}
$$

The maximum operation prevents small negative square root arguments caused by floating-point rounding.

The resulting rate matrix contains one row per spatial point and one column per beam.

For a vector of beam exposure times $T$, cumulative doses are evaluated using:

$$
D=QT
$$

This formulation supports efficient evaluation of the same point-dose model over batches of points in the treatment planning module.

## 7. Numerical Results and Analysis

### 7.1 Summary of Analytical Hand Checks

Using the assignment's effective rate and prescribed response functions, the following results were obtained for a 10-minute exposure:

| Test case | Analytical dose (Gy) | Computed dose (Gy) | Result |
|---|---:|---:|---|
| Superior beam at origin | 0.053109825126 | 0.053109825126 | PASS |
| Off-axis point (15, 0, 20) | 0.030348471501 | 0.030348471501 | PASS |
| Downstream point (0, 0, -20) | 0.045522707251 | 0.045522707251 | PASS |
| Two orthogonal beams | 0.106219650252 | 0.106219650252 | PASS |
| Point outside head | 0 | 0 | PASS |

The three nonzero hand checks for the origin, off-axis point and two orthogonal beams are covered by `test_hand_doses` in the planning tests. The downstream case was evaluated as an additional numerical check.

These results demonstrate correct combination of the effective dose rate, DAF, RDF and exposure time.

### 7.2 Synthetic Unit Test Model

The isolated Point Dose unit tests use a separate synthetic response model with a fixed dose rate of 0.01 Gy/min.

This differs intentionally from the decayed source rate and prescribed response functions used in the assignment model.

The synthetic model isolates the correctness of the point-dose multiplication, beam masking and summation.

| Test condition | Expected dose (Gy) | Result |
|---|---:|---|
| One beam at origin | 0.070 | PASS |
| One beam at (3, 4, 20) | 0.040 | PASS |
| Two active beams at origin | 0.140 | PASS |
| Empty activation mask | 0.000 | PASS |
| Blocked beam | 0.000 | PASS |

The difference between the synthetic central dose of 0.07 Gy and the assignment central dose of approximately 0.05311 Gy is explained by the different dose rates and response models.

For the central verification point, both models produce a DAF of 0.70 and an RDF of 1.00. The difference in that specific case is therefore due to radioactive decay.

### 7.3 Cached Dose Verification

The cache test loads all 201 workbook beams into a synthetic spherical head with radius 80 mm and places the focus at the origin.

Each beam produces the same central contribution of 0.07 Gy for a 10-minute exposure.

| Activation mask | Dose at 10 min (Gy) | Dose at 20 min (Gy) |
|---|---:|---:|
| All 201 beams | 14.07 | 28.14 |
| Three selected beams | 0.21 | 0.42 |
| No active beams | 0.00 | 0.00 |

The test verifies agreement between direct summation and cached rate evaluation.

Doubling exposure time doubles the cumulative dose while leaving the cached rate vector unchanged.

This confirms the expected linear relationship between dose and exposure time under the assignment model.

### 7.4 Scalar and Vectorized Dose Agreement

The scalar point-dose implementation was additionally compared against the vectorized evaluator using five representative points and three activation masks:

- The 122 initially active beams.
- All 201 beams.
- An empty activation mask.

Using the assignment geometry, effective source rate and a 10-minute exposure, the following representative results were obtained:

| Evaluation point (mm) | 122 active beams (Gy) | 201 active beams (Gy) |
|---|---:|---:|
| (-30, 60, 0) | 7.382691 | 11.290593 |
| (-30, 65, 10) | 6.613869 | 9.830487 |
| (0, 50, 20) | 0.000000 | 1.121625 |
| (-44, 50, 1) | 5.123927 | 7.575879 |
| (-60, 90, 12) | 0.000000 | 0.000000 |

All five evaluated points returned zero dose for the empty activation mask.

Additional numerical diagnostics produced the following maximum absolute discrepancies:

| Validation metric | Observed discrepancy |
|---|---:|
| Scalar versus vectorized, 122 active beams | 1.78 × 10⁻¹⁵ Gy |
| Scalar versus vectorized, all 201 beams | 1.78 × 10⁻¹⁵ Gy |
| Scalar versus vectorized, empty mask | 0 Gy |
| Maximum scalar versus cached dose discrepancy | 8.88 × 10⁻¹⁶ Gy |

The scalar and vectorized results satisfy the absolute tolerance of 10⁻¹¹ Gy specified in the planning comparison test.

The additional discrepancies were calculated separately by evaluating the differences between the numerical results.

### 7.5 Interpretation of Results

The analytical checks confirm that the calculated dose responds correctly to changes in axial depth, radial distance, beam activation and exposure time.

The representative assignment-geometry results also demonstrate that beam masking changes cumulative dose differently at different spatial points.

For example, the OAR center receives zero dose from the initial 122-beam mask but approximately 1.121625 Gy from all 201 beams during the 10-minute verification exposure.

This result applies only to the evaluated OAR center. It does not imply that the entire OAR volume receives zero dose.

The negligible differences between direct, cached and vectorized calculations support their numerical consistency at the tested points.

The 10-minute exposures in this section are verification cases rather than the final treatment plan.

## 8. Software Implementation

### 8.1 Directory Structure

```text
point_dose/
├── __init__.py
├── dose.py
├── test_dose.py
├── transcript.md
└── README.md
```

### 8.2 Main Functions and Data Structures

| Function or class | Description |
|---|---|
| `DoseModel` | Stores the effective rate, exposure time and axial and radial response functions. |
| `beam_rate()` | Calculates the individual beam contribution rate in Gy/min. |
| `one_dose()` | Calculates the dose from one beam while accounting for its activation status. |
| `all_dose()` | Calculates cumulative dose from all enabled beam IDs. |
| `rate_row()` | Computes and caches the per-beam dose rates at a point. |
| `masked_dose()` | Evaluates alternative activation masks and exposure times using cached rates. |

The `DoseModel` validates that the effective dose rate and exposure time are finite and nonnegative.

The `masked_dose()` function also validates the supplied exposure time.

Direct summation uses `math.fsum()` to improve numerical summation accuracy.

## 9. Unit Testing

### 9.1 Point Dose Unit Tests

From the repository root, execute:

```bash
python -m unittest point_dose.test_dose -v
```

| Unit test | Validation objective | Result |
|---|---|---|
| `test_single` | Central and off-axis single-beam dose calculations | PASS |
| `test_no_contribution` | Blocked beams, invalid geometric points and zero radial response | PASS |
| `test_sum` | Cumulative dose and activation masking | PASS |
| `test_fixture_and_cache` | Direct and cached dose agreement for 201 beams, selected beams and an empty mask | PASS |

All four isolated Point Dose unit tests passed.

### 9.2 Assignment Profile and Vectorization Tests

The assignment-specific hand calculations and scalar-to-vectorized comparisons can be verified using:

```bash
python -m unittest planning.test_planning.PlanningTests.test_hand_doses planning.test_planning.PlanningTests.test_vectorized_matches_scalar -v
```

| Integration test | Validation objective | Result |
|---|---|---|
| `test_hand_doses` | Dose calculations using the decayed rate and prescribed assignment profiles | PASS |
| `test_vectorized_matches_scalar` | Agreement between scalar and batched dose calculations across five points and three activation masks | PASS |

The six related tests can also be executed together:

```bash
python -m unittest point_dose.test_dose planning.test_planning.PlanningTests.test_hand_doses planning.test_planning.PlanningTests.test_vectorized_matches_scalar -v
```

The observed results were:

```text
Ran 6 tests
OK
```

### 9.3 Full Repository Integration Testing

To verify integration with the remaining assignment modules:

```bash
python -m unittest discover -v
```

The previously observed results were:

```text
Ran 31 tests
OK
```

All 31 repository tests passed successfully, including the Point Dose and related planning tests.

## 10. Limitations

- The model uses simplified depth and radial response functions prescribed by the assignment.
- Dose contributions are assumed to combine linearly.
- The head is approximated by an ellipsoid rather than patient-specific anatomical geometry.
- Tissue-dependent attenuation and radiation scattering are not explicitly modeled.
- The scalar implementation evaluates one point at a time.
- Floating-point rounding near exact skin-entry or exit boundaries can affect strict axial eligibility comparisons.
- Agreement at the tested points does not establish physical or clinical dosimetric accuracy.

The module provides the point-dose calculation required by the assignment rather than a clinically validated dose calculation engine.

## 11. Conclusion

The single-beam and cumulative point-dose calculations were successfully implemented using the effective cobalt-60 dose rate, signed beam depth and perpendicular radial distance.

For a superior beam and a 10-minute exposure, the calculated central dose was 0.053109825126 Gy, while the off-axis verification point received 0.030348471501 Gy.

Two orthogonal active beams produced a cumulative dose of 0.106219650252 Gy, confirming the expected linear superposition of individual beam contributions.

The direct, cached and vectorized implementations demonstrated close numerical agreement, with discrepancies consistent with floating-point rounding at the tested points.

All four Point Dose unit tests, both related planning tests and all 31 repository tests passed successfully.

The verified point-dose implementation provides the foundation for the subsequent three-dimensional dose computation and treatment planning modules.

[Assignment Guide](../README.md#assignment-guide)
