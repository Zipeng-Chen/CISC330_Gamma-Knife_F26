import argparse
import csv
from pathlib import Path

from beam_geometry.directions import load_beams
from beam_geometry.geometry import PTV_RADIUS
from .safety import PANELS, rank_beams


def export(beams, ranking, path):
    by_id = {b.id: b for b in beams}
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["rank","beam_id","ux","uy","uz","entry_x_mm","entry_y_mm","entry_z_mm",
                         "path_mm","overlap_mm3","initially_active"])
        for rank, row in enumerate(ranking, 1):
            b = by_id[row.beam_id]
            writer.writerow([rank,b.id,*b.direction,*b.entry,b.length,row.overlap_mm3,int(row.initially_active)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export workbook beam geometry and OAR ranking")
    parser.add_argument("--diameter-mm", type=float, default=2*PTV_RADIUS)
    parser.add_argument("--panels", type=int, default=PANELS)
    parser.add_argument("--output", type=Path, default=Path("beam_safety/ranking.csv"))
    args = parser.parse_args()
    beams = load_beams()
    ranking = rank_beams(beams, args.diameter_mm/2, panels=args.panels)
    export(beams, ranking, args.output)
    print(f"{len(beams)} beams, {sum(r.initially_active for r in ranking)} initially active. Saved {args.output}")