# Beam safety · Study Q&A

## Q7 · Which beams should start blocked?

**Student:** If a beam’s centreline misses the organ at risk, can I leave it open?

**ChatGPT:** Consider a centreline passing 20 mm from the organ centre. It misses the 15 mm sphere, but the beam has a 15 mm radius of its own. The two volumes can overlap. Ranking by intersection volume distinguishes a grazing overlap from a path through the middle.

**Student:** How can we estimate the shared volume?

**ChatGPT:** Take slices perpendicular to the beam. At axial offset z from the organ centre, the organ cross-section is a disk of radius √(R² − z²). Find the area shared with the beam disk in each slice, then integrate those areas between entry and exit using Simpson’s rule.

**Student:** What would be an easy check?

**ChatGPT:** A radius-5 mm sphere completely inside a radius-6 mm cylinder contributes its full volume, about 523.599 mm³. A tangent contributes zero. For the workbook beams, doubling the integration panels from 2,048 to 4,096 preserves the ranking.

**Student:** Which beam would we reopen first?

**ChatGPT:** The initial mask leaves 122 beams open and blocks 79. A27 has the smallest positive overlap at about 2.936 mm³. E06 has the largest at about 13,385 mm³. If coverage required reopening beams, A27 would come first.

**Student:** Why does the organ still receive dose with all 79 blocked?

**ChatGPT:** The radial response extends to 22.5 mm, beyond the nominal 15 mm cylinder radius. The plan therefore checks the organ dose separately.

[Overlap sketch](overlap.svg) · [Integration](safety.py) · [Ranking](ranking.csv) · [Tests](test_safety.py)

[Module overview](README.md) · [Assignment guide](../README.md#assignment-guide)
