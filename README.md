# CISC330_Gamma-Knife_F26

# Gamma Knife planning · Part A

This Python port covers the 50-point geometry and point-dose portion of the CISC/CMPE 330 assignment. It uses the Python 3.10+ standard library. Distances are in millimetres, time is in minutes, and dose is in Gy.

| Task | Points | Implementation and checks |
|---|---:|---|
| Beam directions, skin entry, radial distance and depth | 5 + 7 + 4 + 6 | [Beam geometry](beam_geometry/README.md) |
| Beam and organ overlap volume and safety ranking | 10 | [Beam safety](beam_safety/README.md) |
| One-beam and active-beam point dose, reusable computation | 7 + 8 + 3 | [Point dose](point_dose/README.md) |

## Run from the extracted folder

```powershell
python -m unittest discover -v
```

## Export the assignment beam ranking

Place the supplied scene HTML beside this README, or pass its full path. Enter half your selected collimator diameter when prompted for the radius.

```powershell
$beamRadius = Read-Host "Beam radius in mm"
python -m beam_safety ".\Gamma-Knife-Interacive-3D-Scene.html" --radius-mm $beamRadius --output beam_ranking.csv
```

The CSV contains 201 rows sorted by overlap, with original one-based beam ID, inward unit vector, skin entry, in-head path length, overlap in mm³, and the initial active flag. The importer reads the Plotly data as JSON and supports plain coordinate lists and binary-encoded numeric columns. It verifies the beam count and convergence. Preserve the original file name's spelling or pass the name of your copy.

## Part B handoff

```python
from beam_geometry.scene import load_scene
from beam_safety.safety import rank_beams
from point_dose.dose import DoseModel, all_dose, masked_dose, rate_row

def evaluate_target(scene_path, beam_radius_mm, gy_per_min, minutes, daf, rdf):
    beams = load_scene(scene_path)
    ranking = rank_beams(beams, beam_radius_mm)
    active = {row.beam_id for row in ranking if row.initially_active}
    model = DoseModel(gy_per_min, minutes, daf, rdf)
    target = (-30, 60, 0)
    direct_gy = all_dose(beams, target, active, model)
    cached_rates = rate_row(beams, target, model)
    cached_gy = masked_dose(cached_rates, beams, active, minutes)
    return direct_gy, cached_gy
```

Part B supplies the decayed rate and the two dimensionless lookup functions. Use MRI RAS coordinates and the coincident-frame planning case. The scene is an external input to this package. The automated suite uses independent hand-calculated cases and a synthetic 201-beam fixture. See [validation](validation.txt) for the recorded run.
