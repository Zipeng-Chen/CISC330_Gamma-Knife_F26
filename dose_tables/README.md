# Source decay and beam profiles

[Study Q&A · Q2–Q4](transcript.md)

[Table generator](tables.py) · [Depth values](DAF.csv) · [Radial values](RDF.csv) · [Tests](test_tables.py)

The nominal per-beam rate at commissioning is 0.01 Gy/min. With 2.1 years of service and the [IAEA cobalt-60 half-life of 5.2714 years](https://www-pub.iaea.org/MTCD/Publications/PDF/te_1340_web.pdf#page=48),

$$D_0=0.01\times 2^{-2.1/5.2714}=0.007587117875\ \text{Gy/min}.$$

This is 75.87% of the original rate, consistent with a service interval shorter than one half-life. The per-beam rate is applied once, before summation.

![Depth and radial responses](profiles.png)

| Depth from entry (mm) | DAF | Radial distance (mm) | RDF |
|---:|---:|---:|---:|
| 0 | 0.50 | 0 | 1.00 |
| 10 | 0.75 | 7.5 | 1.00 |
| 20 | 1.00 | 11.25 | 0.75 |
| 80 | 0.70 | 15 | 0.50 |
| 120 | 0.50 | 22.5 | 0.00 |
| 200 | 0.10 | 25 | 0.00 |

The depth curve on page 6 starts at 0.5 at the skin and peaks at 20 mm. Its decline from 20 to 120 mm has slope −0.005 per mm. Continue that slope through the maximum possible chord of 200 mm. The initial beam width equals twice the prescribed PTV radius. We interpret the diameter D as full width at half maximum. The radial shape on page 6 has a flat core to D/4, half intensity at D/2 and zero from 3D/4 onward. Scaling these breakpoints for a changed diameter is a modelling assumption.

`python -m dose_tables` prints and saves both tables. The default step is 1 mm. Change it with `--spacing`. The generator includes exact breakpoints in addition to the regular samples. Linear interpolation therefore preserves every straight portion even at noninteger radii. Lookups beyond the tabulated interval return zero.
