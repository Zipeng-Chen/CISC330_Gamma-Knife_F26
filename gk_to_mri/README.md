# Gamma Knife to MRI registration

[Study Q&A · Q1](transcript.md)

[Implementation](registration.py) · [Nine marker residuals](verification.txt) · [Tests](test_registration.py)

The first scan uses the rod endpoints on page 1 and the labelled **RAS millimetre table** on page 2. The field of view implies 0.5 mm/pixel. The table already gives physical coordinates, so no further scaling or screen-based sign change is applied. The displayed left/right labels and the radiological viewing description can be confusing. The signed table determines the correspondences.

For each N, p and r are the two upright intersections in the order of the listed diagonal endpoints a and b. The middle spot q is the diagonal intersection. Project q onto the segment from p to r and interpolate the same fraction along the known diagonal.

$$f=\frac{(q-p)\cdot(r-p)}{\|r-p\|^2},\qquad X=a+f(b-a).$$

The order is R3–R2–R1, L3–L2–L1 and A1–A2–A3. The fractions are 0.5, 0.5 and 0.669. The resulting GK points are (95, 0, 0), (−95, 0, 0) and (−20.28, 115, −20.28) mm. Fit these to the corresponding MRI diagonal spots by centring the points, using SVD to obtain a proper rotation and setting t = mean(MRI) − R mean(GK).

```text
     1.000000  -0.000002   0.000000   0.000086
     0.000002   0.984804  -0.173668  -0.001477
     0.000000   0.173668   0.984804   0.000000
     0          0          0          1
```

The fit recovers +10.001° about X, consistent with the +10° annotation. The translation magnitude is about 0.0015 mm, below the table precision. Intersecting the nine transformed rods with MRI z = 0 gives 0.00350 mm RMS and 0.00587 mm maximum residual. These describe agreement with the rounded example coordinates, not scanner accuracy.

For a GK position use Rp + t (homogeneous weight 1). For a direction use Ru (weight 0). The subsequent planning scan explicitly aligns both frames, so its transform is the identity.
