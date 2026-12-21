# Dose computation, analysis and plan adjustment · Study Q&A

## Q12 · Where should we sample dose?

**Student:** Does the 20 mm fall-off rule mean a sphere of radius 20 mm?

**ChatGPT:** Measure from the target surface. The PTV radius is 15 mm, so the test shell lies **35 mm from the target centre**. Sample the PTV and organ interiors and add points on their surfaces to check for extreme doses between grid points.

**Student:** Why refine the grid if the 1 mm results already pass?

**ChatGPT:** At the same exposure, reducing the spacing to 0.5 mm lowers the sampled PTV minimum from 40.027 to 40.017 Gy. That matters because coverage is close to the limit. Local searches and a separate 0.25 mm boundary check probe additional positions.

## Q13 · Which results determine whether the plan passes?

**Student:** Is a high dose at the centre enough to establish coverage?

**ChatGPT:** Check the lowest dose in the PTV and the highest doses in the organ and on the shell. The refined results are:

| Region | Requirement | Observed dose |
|---|---:|---:|
| PTV minimum | ≥ 40 Gy | 40.014 Gy |
| Organ maximum | ≤ 16 Gy | 8.409 Gy |
| Shell maximum | ≤ 20 Gy | 19.690 Gy |

**Student:** Does 100% coverage mean the target dose is uniform?

**ChatGPT:** The sampled peak reaches 77.668 Gy and the mean is 64.603 Gy. The dose-volume curve uses equal-volume interior samples so the extra boundary points do not distort the distribution. Sampling cannot guarantee the limits at every point.

## Q14 · Why keep the original beam mask?

**Student:** What went wrong with the initial 54.2-minute exposure?

**ChatGPT:** It delivered the prescription at the centre, but the sampled minimum was only 21.058 Gy. Scaling time using the lowest target rate and rounding up to 0.1 minute brought the exposure to **103.0 minutes**. At 102.9 minutes the refined cold point would receive about 39.975 Gy.

**Student:** Would reopening A27 improve the result?

**ChatGPT:** On the 2 mm screening grid it shortened exposure to 101.9 minutes but raised the organ maximum from 8.374 to 8.508 Gy. The original 122-beam mask met the sampled limits by adjusting time alone. The final simulation kept one shot at (−30, 60, 0) mm with a 30 mm diameter.

[Sampling](field.py) · [Dose slices](results/slices.png) · [Dose-volume curves](results/coverage.png) · [Extrema](results/extrema.csv) · [Plan comparison](results/mask_screen.csv) · [Final mask](results/mask.csv)

[Module overview](README.md) · [Assignment guide](../README.md#assignment-guide)
