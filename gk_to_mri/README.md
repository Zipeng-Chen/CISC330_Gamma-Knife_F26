# Gamma Knife to MRI Registration — Q1

[Study Q&A · Q1](transcript.md) · [Implementation](registration.py) · [Nine Marker Residuals](verification.txt) · [Unit Tests](test_registration.py)

## 1. Objective

The objective of this module is to calculate and numerically validate the rigid spatial transformation from the Gamma Knife (GK) stereotactic coordinate system to the MRI coordinate system using three N-shaped localizers and nine observed fiducial markers.

The transformation accounts for:

- Rotational differences between the coordinate systems.
- Translational differences between the coordinate system origins.
- Conversion of beam positions and directions into MRI coordinates.

The calculated transformation is analysed against the rotation annotated in the assignment.

## 2. Geometric Parameters and Coordinate Conventions

The first MRI scan contains nine fiducial markers distributed across three N-shaped localizers: right (R), left (L) and anterior (A).

The localizer geometry is obtained from page 1 of the assignment, while the observed fiducial coordinates are obtained from the labelled MRI RAS coordinate table on page 2.

| Parameter | Value |
|---|---:|
| MRI image dimensions | 500 × 500 pixels |
| Field of view | 250 × 250 mm |
| Pixel spacing | 0.5 mm/pixel |
| Number of localizers | 3 |
| Number of fiducial markers | 9 |
| MRI slice coordinate | Z = 0 mm |
| Coordinate convention | MRI RAS |

The image pixel spacing is:

$$
s=\frac{250}{500}=0.5\ \mathrm{mm/pixel}
$$

The supplied fiducial table already expresses the coordinates in physical millimetres. Therefore, no additional pixel scaling or screen-based coordinate sign reversal is applied.

The signed MRI RAS coordinates determine the marker correspondences rather than the apparent left/right orientation of the displayed image.

### 2.1 Gamma Knife Localizer Geometry

The known diagonal rod endpoints are:

| Localizer | Start point (mm) | End point (mm) |
|---|---|---|
| Right | (95, -60, 60) | (95, 60, -60) |
| Left | (-95, -60, 60) | (-95, 60, -60) |
| Anterior | (60, 115, 60) | (-60, 115, -60) |

### 2.2 Observed MRI Fiducial Coordinates

| Marker | X (mm) | Y (mm) | Z (mm) |
|---|---:|---:|---:|
| R3 | 95.00 | -60.93 | 0 |
| R2 | 95.00 | 0.00 | 0 |
| R1 | 95.00 | 60.93 | 0 |
| L3 | -95.00 | -60.93 | 0 |
| L2 | -95.00 | 0.00 | 0 |
| L1 | -95.00 | 60.93 | 0 |
| A1 | 60.00 | 116.77 | 0 |
| A2 | -20.28 | 116.77 | 0 |
| A3 | -60.00 | 116.77 | 0 |

The marker ordering follows the direction of the corresponding diagonal rod endpoints:

- Right: R3–R2–R1.
- Left: L3–L2–L1.
- Anterior: A1–A2–A3.

## 3. N-Localizer Fiducial Reconstruction

### 3.1 Diagonal Interpolation

For each N-shaped localizer, let:

- $a$ and $b$ represent the known diagonal endpoints in GK coordinates.
- $p$ and $r$ represent the observed MRI intersections of the upright rods.
- $q$ represent the observed MRI intersection of the diagonal rod.

The fractional position of the diagonal intersection is obtained by projecting the middle marker onto the segment between the upright markers:

$$
f=\frac{(q-p)\cdot(r-p)}{\|r-p\|^2}
$$

The corresponding three-dimensional point in GK coordinates is:

$$
X=a+f(b-a)
$$

This establishes a corresponding GK and MRI point for each localizer.

The implementation rejects coincident upright markers and interpolation fractions outside the interval from 0 to 1.

### 3.2 Right and Left Localizers

The middle markers are located halfway between their corresponding upright markers.

Therefore:

$$
f_R=f_L=0.5
$$

The reconstructed GK points are:

$$
X_R=(95,0,0)\ \mathrm{mm}
$$

$$
X_L=(-95,0,0)\ \mathrm{mm}
$$

### 3.3 Anterior Localizer

The anterior diagonal intersection occurs at X = -20.28 mm.

The interpolation fraction is:

$$
f_A=\frac{60+20.28}{120}=0.669
$$

The corresponding GK height is:

$$
Z_A=60-120(0.669)=-20.28\ \mathrm{mm}
$$

Therefore, the reconstructed anterior point is:

$$
X_A=(-20.28,115,-20.28)\ \mathrm{mm}
$$

### 3.4 Reconstructed Point Correspondences

| Localizer | Interpolation fraction | GK point (mm) | Observed MRI point (mm) |
|---|---:|---|---|
| Right | 0.500 | (95, 0, 0) | (95, 0, 0) |
| Left | 0.500 | (-95, 0, 0) | (-95, 0, 0) |
| Anterior | 0.669 | (-20.28, 115, -20.28) | (-20.28, 116.77, 0) |

The two lateral localizers establish correspondences along the GK X-axis, while the anterior localizer provides the additional noncollinear point required to determine the three-dimensional rigid transformation.

## 4. Rigid Transformation Calculation

### 4.1 Transformation Model

A position in GK coordinates is mapped into MRI coordinates using:

$$
P_{\mathrm{MRI}}=RP_{\mathrm{GK}}+t
$$

where:

- $R$ is the 3 × 3 rotation matrix.
- $t$ is the three-dimensional translation vector.

The rigid registration minimizes the sum of squared distances between corresponding GK points and observed MRI points:

$$
\min_{R,t}\sum_{i=1}^{3}\|RX_i+t-Y_i\|^2
$$

subject to:

$$
R^TR=I,\qquad \det(R)=1
$$

These conditions preserve distances and ensure that the transformation represents a proper rotation rather than a reflection.

### 4.2 Singular Value Decomposition

The centroids of the GK and MRI point sets are:

$$
\bar{X}=\frac{1}{3}\sum_{i=1}^{3}X_i
$$

$$
\bar{Y}=\frac{1}{3}\sum_{i=1}^{3}Y_i
$$

The centred point sets are:

$$
X_{c,i}=X_i-\bar{X}
$$

$$
Y_{c,i}=Y_i-\bar{Y}
$$

With the centred points arranged as rows, the cross-covariance matrix is:

$$
M=X_c^TY_c
$$

Singular value decomposition gives:

$$
M=U\Sigma V^T
$$

The proper rotation matrix is calculated using:

$$
R=V\mathrm{diag}(1,1,\mathrm{sign}(\det(VU^T)))U^T
$$

The determinant correction prevents the solution from representing a reflection.

The translation vector is calculated from the original point-set centroids:

$$
t=\bar{Y}-R\bar{X}
$$

The implementation rejects collinear fiducial configurations for which a unique three-dimensional rigid rotation cannot be determined.

### 4.3 Homogeneous Transformation Matrix

The rotation and translation are combined into a 4 × 4 homogeneous transformation matrix.

The calculated GK-to-MRI transformation is:

```text
 1.000000  -0.000002   0.000000   0.000086
 0.000002   0.984804  -0.173668  -0.001477
 0.000000   0.173668   0.984804   0.000000
 0.000000   0.000000   0.000000   1.000000
```

The upper-left 3 × 3 block represents rotation, while the first three elements of the final column represent translation in millimetres.

The complete numerical matrix is available in [verification.txt](verification.txt).

## 5. Transformation Analysis

### 5.1 Rotation

The calculated rotation vector, expressed in degrees, is approximately:

$$
\omega=(10.001158,\ 0.000011,\ 0.000126)^\circ
$$

The rotation is therefore predominantly about the X-axis.

| Rotation vector component | Expected | Calculated |
|---|---:|---:|
| X | +10° | +10.001158° |
| Y | 0° | +0.000011° |
| Z | 0° | +0.000126° |

The difference between the calculated X rotation component and the annotated rotation is approximately:

$$
\Delta\theta=0.001158^\circ
$$

The principal sine and cosine terms of the calculated rotation matrix are approximately 0.173668 and 0.984804, respectively. These values are consistent with a positive 10° rotation about the X-axis.

The negligible Y and Z rotation vector components are consistent with rounding in the supplied fiducial coordinates.

### 5.2 Translation

The calculated translation vector is approximately:

$$
t=(0.000086,-0.001477,0)\ \mathrm{mm}
$$

Its magnitude is:

$$
\|t\|=\sqrt{t_x^2+t_y^2+t_z^2}
$$

$$
\|t\|\approx0.001480\ \mathrm{mm}
$$

The translation magnitude is considerably smaller than the 0.01 mm reporting precision of the supplied fiducial coordinates.

The transformation therefore indicates that the difference between the two coordinate systems in the first scan is predominantly rotational, with negligible calculated translation.

### 5.3 Rotation Matrix Verification

Additional numerical checks were performed on the calculated rotation matrix.

| Validation criterion | Expected | Observed |
|---|---:|---:|
| Rotation determinant | 1 | 1.000000 |
| Maximum orthogonality residual | Approximately 0 | 2.22 × 10⁻¹⁶ |
| Translation magnitude | Approximately 0 mm | 0.001480 mm |

The orthogonality residual is calculated as the maximum absolute element of:

$$
R^TR-I
$$

These results confirm that the calculated matrix represents a proper rotation within floating-point numerical precision.

The orthogonality residual and translation magnitude are additional diagnostics calculated from the transformation matrix.

## 6. Nine-Marker Numerical Validation

### 6.1 Rod–Slice Intersection

The calculated transformation is additionally evaluated by transforming all nine fiducial rods into MRI coordinates and intersecting them with the MRI imaging plane.

For a transformed rod with starting point $P_0$ and endpoint displacement vector $v$:

$$
P(k)=P_0+kv
$$

The intersection with the prescribed MRI slice is determined by:

$$
k=\frac{Z_{\mathrm{slice}}-P_{0,z}}{v_z}
$$

For the supplied scan:

$$
Z_{\mathrm{slice}}=0
$$

The implementation rejects rods parallel to the slice and intersections outside the finite rod segment.

### 6.2 Individual Marker Residuals

For each marker, the residual is the Euclidean distance between the calculated rod–slice intersection and its observed MRI coordinate:

$$
e_i=\|P_{i,\mathrm{calculated}}-P_{i,\mathrm{observed}}\|
$$

The calculated residuals are:

| Marker | Residual (mm) |
|---|---:|
| R3 | 0.0029268 |
| R2 | 0.0012705 |
| R1 | 0.0054539 |
| L3 | 0.0025088 |
| L2 | 0.0016892 |
| L1 | 0.0058733 |
| A1 | 0.0031365 |
| A2 | 0.0029596 |
| A3 | 0.0028720 |

### 6.3 Root Mean Square Error

The root mean square residual across all nine markers is:

$$
e_{\mathrm{RMS}}=\sqrt{\frac{1}{9}\sum_{i=1}^{9}e_i^2}
$$

The numerical result is:

$$
e_{\mathrm{RMS}}=0.0035026\ \mathrm{mm}
$$

The maximum residual is:

$$
e_{\max}=0.0058733\ \mathrm{mm}
$$

| Validation metric | Result |
|---|---:|
| Number of evaluated markers | 9 |
| RMS residual | 0.0035026 mm |
| Maximum residual | 0.0058733 mm |
| Marker with largest residual | L1 |
| Maximum residual test threshold | 0.006 mm |
| Validation result | PASS |

### 6.4 Interpretation of Results

All nine calculated rod intersections agree closely with the supplied MRI coordinates.

The RMS and maximum residuals are small relative to the precision of the supplied coordinates. Furthermore, all nine marker residuals satisfy the unit test threshold of 0.006 mm.

The registration is fitted using the three reconstructed diagonal correspondences. Evaluating all nine markers additionally checks whether the transformation is consistent with the upright rod intersections.

These results support the consistency of the localizer reconstruction and rigid registration under the assignment's geometric model.

The residuals measure agreement with the rounded example coordinates. They do not establish the physical localization accuracy of an actual MRI scanner or Gamma Knife system.

The complete verification results are available in [verification.txt](verification.txt).

## 7. Transformation of Beam Positions and Directions

### 7.1 Position Transformation

For a beam source position or any other spatial point, both rotation and translation must be applied:

$$
P_{\mathrm{MRI}}=RP_{\mathrm{GK}}+t
$$

The corresponding homogeneous coordinate has a final component of 1.

### 7.2 Direction Transformation

For a beam direction vector, only rotation is applied:

$$
u_{\mathrm{MRI}}=Ru_{\mathrm{GK}}
$$

The corresponding homogeneous coordinate has a final component of 0.

Translation must not be applied to direction vectors because they represent orientation rather than spatial position.

### 7.3 Application to the Treatment Planning Scan

The assignment explicitly states that the Gamma Knife and MRI coordinate systems are made coincident before the subsequent treatment planning scan.

Consequently, the registration transformation for that scan is the 4 × 4 identity matrix:

$$
H_{\mathrm{planning}}=I_4
$$

The approximately 10° rotation calculated for the first scan is therefore not reapplied to the beam geometry used in the subsequent treatment planning modules.

## 8. Software Implementation

### 8.1 Directory Structure

```text
gk_to_mri/
├── __init__.py
├── registration.py
├── test_registration.py
├── transcript.md
├── verification.txt
└── README.md
```

### 8.2 Main Functions

| Function | Description |
|---|---|
| `fit()` | Calculates the rigid transformation using singular value decomposition. |
| `register()` | Reconstructs the GK fiducial points and calculates their transformation into MRI coordinates. |
| `transform()` | Transforms positions or directions using homogeneous coordinates. |
| `intersections()` | Calculates the intersections of transformed fiducial rods with the MRI slice. |
| `report()` | Generates the transformation matrix, rotation vector and marker residuals. |

### 8.3 Reproducing the Registration Results

From the repository root, execute:

```bash
python -m gk_to_mri.registration
```

This command calculates the transformation, prints the numerical validation results and generates `gk_to_mri/verification.txt`.

The relevant terminal output is:

```text
Rotation vector (degrees) [1.00011583e+01 1.10399754e-05 1.26172807e-04]

RMS 0.0035026 mm, maximum 0.0058733 mm
```

## 9. Unit Testing

### 9.1 Registration Unit Tests

From the repository root, execute:

```bash
python -m unittest gk_to_mri.test_registration -v
```

| Unit test | Validation objective | Result |
|---|---|---|
| `test_annotation` | Agreement with the annotated rotation, negligible translation, proper rotation determinant and marker residual threshold | PASS |
| `test_translation_and_rotation` | Recovery of a known synthetic rigid transformation and correct handling of positions and directions | PASS |
| `test_degenerate` | Rejection of collinear fiducial configurations | PASS |

### 9.2 Synthetic Transformation Verification

The synthetic transformation test uses XYZ Euler rotations of 4°, -5° and 7°, together with the translation:

$$
t=(1,-2,3)\ \mathrm{mm}
$$

The reconstructed transformation is compared against the known transformation using an absolute comparison tolerance of 10⁻¹⁰.

The test additionally verifies that the difference between transforming a position and transforming a direction equals the translation vector.

The observed registration unit test results were:

```text
Ran 3 tests
OK
```

All three registration unit tests passed successfully.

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

All 31 repository tests passed successfully, including the three registration tests.

## 10. Limitations

- The registration assumes rigid localizer geometry and correctly identified fiducial correspondences.
- The supplied MRI coordinates are rounded to two decimal places, limiting the precision of the reconstructed transformation.
- Three noncollinear diagonal correspondences are used to fit the transformation, rather than directly fitting all nine marker positions.
- The model does not account for MRI distortion or physical fiducial localization uncertainty.
- Numerical agreement with the assignment data does not establish clinical registration accuracy.

## 11. Conclusion

The Gamma Knife-to-MRI rigid transformation was successfully calculated using N-localizer interpolation and singular value decomposition.

The calculated rotation of approximately +10.001° about the X-axis agrees with the +10° annotation in the assignment. The translation magnitude of approximately 0.001480 mm indicates negligible translation between the coordinate system origins in the supplied example.

Validation of all nine fiducial markers produced an RMS residual of 0.0035026 mm and a maximum residual of 0.0058733 mm, demonstrating close numerical agreement with the supplied coordinates.

All three registration unit tests and all 31 repository tests passed successfully.

The subsequent treatment planning scan uses coincident Gamma Knife and MRI coordinate systems, allowing the remaining beam geometry and dose calculations to proceed using the identity registration transformation.

[Assignment Guide](../README.md#assignment-guide)
