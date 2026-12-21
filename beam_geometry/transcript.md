# Beam geometry · Study Q&A

## Q5 · Which way does each beam travel?

**Student:** The workbook gives both beam and source angles. How can I catch a reversed direction?

**ChatGPT:** Use the beam longitude λ and latitude φ to form u = (cos φ cos λ, cos φ sin λ, sin φ). Compare u with the negative normalized source offset. Both signs have unit length, so length alone cannot identify the inward direction. C29 has longitude 0° and latitude −21°, giving approximately (0.93358, 0, −0.35837).

**Student:** What changes when the focus moves to (−30, 60, 0) mm?

**ChatGPT:** Translate the sources and focus together to preserve all 201 workbook directions. The largest distance from any translated axis to the focus was 4.26 × 10⁻¹⁴ mm.

## Q6 · Which intersection is the skin entry?

**Student:** Substituting S + tu into the ellipsoid equation gives two roots. Which one should I use?

**ChatGPT:** For an incoming ray from outside, use the smaller positive root for entry and the larger for exit. A beam from (0, 200, 0) through the origin enters at Y = 100 mm and exits at Y = −100 mm. A tangent has no positive in-head chord.

## Q8 · How far is a point from the axis?

**Student:** Suppose a beam enters at (0, 0, 80) along −Z. What is the radial distance of (3, 4, 20)?

**ChatGPT:** Remove the axial component of the displacement from entry. The perpendicular part is (3, 4, 0), giving a radius of 5 mm.

## Q9 · How deep is the same point?

**Student:** Should I use the straight-line distance to the entry?

**ChatGPT:** Use the signed projection (P − E)·u. The example gives 60 mm. Moving to (3, 4, 90) leaves the radius at 5 mm but changes depth to −10 mm, placing the point upstream of entry.

[Workbook directions](directions.csv) · [Geometry](geometry.py) · [Tests](test_geometry.py) · [Verification](../validation.txt)

[Module overview](README.md) · [Assignment guide](../README.md#assignment-guide)
