# CISC/CMPE 330 · Gamma Knife planning

All coordinates use MRI RAS in millimetres. Time is in minutes and absorbed dose is in Gy. This simulation is for coursework only.

**Result.** One shot at (−30, 60, 0) mm with 122 active beams and a 30 mm nominal diameter meets the three sampled dose criteria at 103.0 minutes. The minimum PTV dose is 40.014 Gy, maximum OAR dose is 8.409 Gy and maximum dose on the 35 mm shell is 19.690 Gy. The [plan analysis](planning/README.md) discusses the small coverage margin and 77.668 Gy target peak.

![Final dose slices](planning/results/slices.png)

## Assignment guide

| Task | Points | Code and results | Study Q&A |
|---|---:|---|---|
| Gamma Knife to MRI transform | 6 | [Registration and marker residuals](gk_to_mri/README.md) | [Q1](gk_to_mri/transcript.md) |
| Effective rate, DAF and RDF | 4 + 4 + 4 | [Source decay and lookup tables](dose_tables/README.md) | [Q2–Q4](dose_tables/transcript.md) |
| Beam directions, entry, radial distance and depth | 5 + 7 + 4 + 6 | [Geometry and checks](beam_geometry/README.md) | [Q5, Q6, Q8, Q9](beam_geometry/transcript.md) |
| Beam safety | 10 | [Overlap method and ranking](beam_safety/README.md) | [Q7](beam_safety/transcript.md) |
| Single-beam and total point dose | 7 + 8 | [Scalar calculations](point_dose/README.md) | [Q10–Q11](point_dose/transcript.md) |
| Computation design, dose analysis and plan adjustment | 8 + 16 + 11 | [Sampling, figures and final plan](planning/README.md) | [Q12–Q14](planning/transcript.md) |

## Reproduce

Run these commands from the repository root with Python 3.10 or newer. The CSV extract and reference results are included so the tests can run immediately after installing dependencies.

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -v
python -m gk_to_mri.registration
python -m dose_tables
python -m beam_safety
python -m planning
python -m planning.verify
```

The geometry uses the instructor's **Gamma_Knife_201_Beam_Directions_Longitude_Latitude.xlsx**. Both interactive plots are illustrations. Anatomy and dose-response anchors come from the assignment handout, pages 5–6. The initial diameter is twice the PTV radius. The first scan demonstrates registration. The new planning scan has coincident frames.

To rebuild the [direction extract](beam_geometry/directions.csv) from the original workbook, run the following optional command before regenerating the ranking and plan.

```powershell
python -m beam_geometry.directions ".\Gamma_Knife_201_Beam_Directions_Longitude_Latitude.xlsx"
```

[Beam mask](planning/results/mask.csv) · [3D dose array](planning/results/dose_field.npz) · [Dose-volume curves](planning/results/coverage.png) · [Boundary verification](validation.txt)
