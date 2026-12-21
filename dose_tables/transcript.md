# Effective dose rate and lookup tables · Study Q&A

## Q2 · What is the rate after 2.1 years?

**Student:** Can I use the commissioning rate of 0.01 Gy/min for every open beam?

**ChatGPT:** Apply cobalt-60 decay first. Using the 5.2714-year half-life cited in the [module notes](README.md), the remaining fraction is 2^(−2.1/5.2714) ≈ 0.7587. That gives **0.00758712 Gy/min per beam**. As a check, zero elapsed years should return 0.01 and one half-life should return 0.005 Gy/min.

## Q3 · Where does the depth curve start?

**Student:** Does linear buildup mean the dose absorption function starts at zero?

**ChatGPT:** Page 6 places the skin value at 0.5. The factor rises to 1 at 20 mm and drops to 0.5 at 120 mm. The descending slope is −0.005 per mm, so at 80 mm the factor is 0.70. The model extends that slope to 200 mm, the longest possible head chord.

**Student:** What happens if my table spacing skips 20 mm?

**ChatGPT:** The generator adds each breakpoint to the regular grid. Linear interpolation then preserves the peak even when the chosen spacing misses it.

## Q4 · Why use a 30 mm beam diameter?

**Student:** Can I estimate the width from the interactive plot?

**ChatGPT:** Use the anatomy. The PTV radius is 15 mm, so the initial diameter is 30 mm. The model interprets this as the width at half maximum. The radial response stays at 1 through 7.5 mm, reaches 0.5 at 15 mm and falls to zero at 22.5 mm.

**Student:** Does changing diameter affect only the radial table?

**ChatGPT:** It also changes the cylinder used for the safety ranking. A new width requires recomputing overlap and dose. The final simulation kept 30 mm.

[Generator](tables.py) · [DAF](DAF.csv) · [RDF](RDF.csv) · [Curves](profiles.png) · [Tests](test_tables.py)

[Module overview](README.md) · [Assignment guide](../README.md#assignment-guide)
