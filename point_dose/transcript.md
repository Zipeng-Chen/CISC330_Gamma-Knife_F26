# Point dose from one beam and all active beams · Study Q&A

## Q10 · What dose does one beam deliver?

**Student:** How do I combine the depth and radial factors?

**ChatGPT:** Multiply the effective rate in Gy/min by the exposure in minutes and both dimensionless factors. A blocked beam contributes zero. Points outside the head or beyond the in-head segment also receive zero in this model.

**Student:** What result should I expect for a beam travelling along −Z through the origin for ten minutes?

**ChatGPT:** It enters at Z = 80 mm. The origin has depth 80 mm and radial distance zero. The hand calculation is 0.00758712 × 10 × 0.70 × 1 ≈ **0.053110 Gy**. At (15, 0, 20) mm, depth is 60 mm and the radius is 15 mm. The factors become 0.8 and 0.5, giving **0.030348 Gy**.

**Student:** Why does the simpler unit test expect 0.07 Gy at the origin?

**ChatGPT:** That test uses a fixed 0.01 Gy/min rate to isolate the multiplication. The planning test uses the decayed rate and the assignment profiles.

## Q11 · Can I multiply by the number of active beams?

**Student:** A second beam from +X would travel 80 mm to the origin too. Would that double the dose?

**ChatGPT:** Yes. In this symmetric example both open give about 0.106220 Gy. Blocking either one halves it. In the assignment, the target is off-centre, so each beam can reach the focus at a different depth.

**Student:** How do I check that the faster calculation applies the right mask?

**ChatGPT:** Keep the rates and exposure times in matching beam order. Compare their weighted sum with direct summation at several points. The tests cover the selected 122 beams, all 201 beams and an empty mask.

[Dose functions](dose.py) · [Unit tests](test_dose.py) · [Planning tests](../planning/test_planning.py) · [Exposure mask](../planning/results/mask.csv)

[Module overview](README.md) · [Assignment guide](../README.md#assignment-guide)
