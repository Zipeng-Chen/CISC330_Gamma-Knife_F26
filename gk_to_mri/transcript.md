# Gamma Knife to MRI registration · Study Q&A

## Q1 · How do the nine markers determine the transform?

**Student:** The image scale is 0.5 mm per pixel. Should I multiply the marker coordinates by 0.5 and flip X for the radiological view?

**ChatGPT:** The table already gives signed MRI RAS coordinates in millimetres. Use them directly. For each N-shaped localizer, order the upright markers to match the endpoints of its diagonal. The order is R3–R2–R1, L3–L2–L1 and A1–A2–A3.

**Student:** How does the anterior marker tell us the height of the slice in the Gamma Knife frame?

**ChatGPT:** A2 lies at X = −20.28 mm between +60 and −60 mm. Its fraction along the diagonal is (60 + 20.28) / 120 = 0.669. At that fraction, Z = 60 − 120 × 0.669 = −20.28 mm. The GK point (−20.28, 115, −20.28) therefore maps to MRI (−20.28, 116.77, 0).

**Student:** How do we check the rotation?

**ChatGPT:** The two side diagonals give GK points (±95, 0, 0). Fitting the three corresponding points gives about +10.001° around X and 0.0015 mm of translation. Intersecting all nine transformed rods with the MRI slice gives an RMS residual of 0.00350 mm. That measures agreement with the rounded example data.

**Student:** Should the planning code rotate the beam directions by 10°?

**ChatGPT:** The second scan has aligned frames, so it uses the identity transform. In the first scan, a position would map to Rp + t and a direction to Ru.

[Registration](registration.py) · [Tests](test_registration.py) · [Marker residuals](verification.txt)

[Module overview](README.md) · [Assignment guide](../README.md#assignment-guide)
