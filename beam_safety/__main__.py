import argparse
import csv
from pathlib import Path

from beam_geometry.scene import load_scene
from .safety import rank_beams


def main():
    parser = argparse.ArgumentParser(description="Export the assignment scene's beam geometry and overlap ranking")
    parser.add_argument("scene", type=Path)
    parser.add_argument("--radius-mm", type=float, required=True, help="Collimated beam RADIUS in mm")
    parser.add_argument("--panels", type=int, default=512)
    parser.add_argument("--output", type=Path, default=Path("beam_ranking.csv"))
    args = parser.parse_args()
    beams = load_scene(args.scene)
    ranking = rank_beams(beams, args.radius_mm, panels=args.panels)
    by_id = {b.id:b for b in beams}
    if args.output.resolve() == args.scene.resolve():
        parser.error("Choose a different output path from the input scene")
    with args.output.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["rank","beam_id","ux","uy","uz","entry_x_mm","entry_y_mm","entry_z_mm",
                         "path_mm","overlap_mm3","active"])
        for rank, row in enumerate(ranking, 1):
            b = by_id[row.beam_id]
            writer.writerow([rank,b.id,*b.direction,*b.entry,b.length,row.overlap_mm3,int(row.initially_active)])
    print(f"{len(beams)} beams, {sum(r.initially_active for r in ranking)} initially active. Saved {args.output}")


if __name__ == "__main__":
    main()
