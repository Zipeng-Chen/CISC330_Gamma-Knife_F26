"""Import the course workbook once, or read its checked CSV extract."""
import argparse
import csv
from math import cos, sin, radians, dist, hypot, isfinite
from pathlib import Path

from .geometry import HEAD_AXES, ISOCENTER, ORIGIN, along, prepare_beam

DATA = Path(__file__).with_name("directions.csv")
RINGS = dict(A=44, B=44, C=39, D=39, E=35)
IDS = [f"{ring}{i:02d}" for ring, n in RINGS.items() for i in range(1, n+1)]
HEADER = ("id", "beam_lon_deg", "beam_lat_deg", "source_dx_mm", "source_dy_mm", "source_dz_mm")


def inward(longitude, latitude):
    lon, lat = radians(longitude), radians(latitude)
    return cos(lat)*cos(lon), cos(lat)*sin(lon), sin(lat)


def validate(rows):
    if [row[0] for row in rows] != IDS:
        raise ValueError("Expected the 201 distinct workbook IDs in ring and slot order")
    for key, lon, lat, *offset in rows:
        if len(offset) != 3 or not all(map(isfinite, (lon, lat, *offset))) or not (
                0 <= lon < 360 and -90 <= lat <= 90 and hypot(*offset) > 0):
            raise ValueError(f"Invalid beam {key}")
        if dist(inward(lon, lat), [-x/hypot(*offset) for x in offset]) > 1e-9:
            raise ValueError(f"{key} angles disagree with source coordinates")
    return rows


def extract(workbook, output=DATA):
    from openpyxl import load_workbook
    book = load_workbook(workbook, read_only=True, data_only=True)
    try:
        xyz = list(book["Source XYZ"].iter_rows(min_row=9, values_only=True))
        sources = {key: values for key, *values in xyz}
        if len(sources) != len(IDS) or len(xyz) != len(IDS):
            raise ValueError("Unexpected source inventory")
        rows = []
        for key, ring, slot, lon, lat, *_ in book["Beam angles"].iter_rows(min_row=9, values_only=True):
            x, y, z, length, *u = sources[key]
            if (key != f"{ring}{slot:02d}" or abs(hypot(x,y,z)-length) > 1e-8
                    or dist(u, inward(lon, lat)) > 1e-9):
                raise ValueError(f"Inconsistent workbook entry {key}")
            rows.append((key, lon, lat, x, y, z))
        validate(rows)
    finally:
        book.close()
    with Path(output).open("w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([HEADER, *rows])


def load_beams(path=DATA, focus=ISOCENTER, axes=HEAD_AXES, center=ORIGIN):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        if tuple(next(reader, [])) != HEADER:
            raise ValueError("Expected the course CSV extract")
        rows = validate([(key, *map(float, values)) for key, *values in reader])
    beams = []
    for key, lon, lat, *offset in rows:
        # Translate the whole helmet. Its directions must stay fixed as the focus moves.
        source = along(focus, inward(lon, lat), -hypot(*offset))
        beam = prepare_beam(key, source, focus, axes, center)
        if beam is None:
            raise ValueError(f"{key} misses the head")
        beams.append(beam)
    return beams


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    extract(parser.parse_args().workbook)
    print(f"Verified and exported {len(IDS)} directions to {DATA}")