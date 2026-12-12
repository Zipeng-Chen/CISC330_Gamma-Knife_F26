# Point dose

[Dose functions](dose.py) · [Tests](test_dose.py)

For an active beam the simplified dose at a point is time × effective central dose rate × DAF(depth) × RDF(radial distance). A blocked beam or a point outside the axial extent contributes zero. Part B selects evaluation points within the head and provides the assignment's lookup functions and decayed source rate. Sum contributions over the enabled beam IDs.

**Hand check using test profiles.** Use 10 min at 0.01 Gy/min and a test DAF equal to 0.7 at depth 80 mm and 0.8 at depth 60 mm. The fixture RDF equals 1 on-axis and 0.5 at radius 5 mm. At the centre of a radius-80 sphere, one active beam gives 0.07 Gy, two give 0.14 Gy, and all 201 give 14.07 Gy. At depth 60 mm and radius 5 mm, one beam gives 0.04 Gy.

**Practical computation.** Cache unit-time rates in original beam order with `rate_row`. Reuse the rows with `masked_dose` for different exposure times and blocking patterns. Process voxel positions in chunks. With 4,096 positions and 201 beams the doubles occupy about 6.28 MiB plus container overhead. A change to the isocenter, geometry or response tables requires recomputing the affected rates.
