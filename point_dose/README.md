# Point dose

[Study Q&A · Q10–Q11](transcript.md)

[Dose functions](dose.py) · [Hand checks](test_dose.py) · [Full-plan checks](../planning/test_planning.py)

For active beam i at P, dose in Gy is exposure in minutes × effective rate in Gy/min × DAF(depth) × RDF(radius). Blocked beams, points outside the head and projections outside the skin-to-exit chord contribute zero. Sum over the enabled IDs. The model has a finite axial extent and keeps the far side of the focus.

For a superior beam through the origin, depth is 80 mm and the central DAF is 0.7. At the effective rate of 0.007587117875 Gy/min, 10 minutes gives 0.0531098 Gy at the origin. A second orthogonal beam entering from +X doubles that to 0.1062197 Gy. At (15, 0, 20) the superior beam has depth 60 mm and radial distance 15 mm. Its factors are 0.8 and 0.5, giving 0.0303485 Gy.

The scalar functions support one point at a time. Cache rates in beam order with `rate_row` and reuse them with `masked_dose`. The [3D evaluator](../planning/field.py) performs the same projections for batches of points. Changing the focus, beam geometry or profiles requires recomputing the rates.
