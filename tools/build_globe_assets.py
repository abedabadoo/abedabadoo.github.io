"""Sample Natural Earth's land polygons for the portfolio's network atlas."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPACING = 1.55
SOURCE = "https://github.com/nvkelso/natural-earth-vector/blob/v5.1.2/geojson/ne_110m_land.geojson"


def inside_ring(longitude, latitude, ring):
    inside = False
    previous_x, previous_y = ring[-1][:2]
    for x, y, *_ in ring:
        if (y > latitude) != (previous_y > latitude):
            crossing = (previous_x - x) * (latitude - y) / (previous_y - y) + x
            if longitude < crossing:
                inside = not inside
        previous_x, previous_y = x, y
    return inside


def land_rows(source: Path):
    features = json.loads(source.read_text(encoding="utf-8"))["features"]
    polygons = []
    for feature in features:
        geometry = feature["geometry"]
        shapes = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
        for rings in shapes:
            xs, ys = zip(*(point[:2] for point in rings[0]))
            polygons.append((min(xs), min(ys), max(xs), max(ys), rings))

    rows = []
    for row in range(round(180 / SPACING)):
        latitude = -90 + SPACING * (row + 0.5)
        count = max(1, round(360 * math.cos(math.radians(latitude)) / SPACING))
        points = []
        for column in range(count):
            longitude = -180 + 360 * (column + (0.5 if row % 2 else 0)) / count
            for west, south, east, north, rings in polygons:
                if not (west <= longitude <= east and south <= latitude <= north):
                    continue
                if inside_ring(longitude, latitude, rings[0]) and not any(
                    inside_ring(longitude, latitude, hole) for hole in rings[1:]
                ):
                    points.extend((round(latitude * 10), round(longitude * 10)))
                    break
        if points:
            rows.append(points)
    return rows


def write_data(rows):
    output = ROOT / "assets" / "globe-land.js"
    contents = [
        "// Natural Earth 1:110m land v5.1.2 (public domain), sampled at 1.55 degrees.",
        f"// Source: {SOURCE}",
        "// Alternating latitude and longitude, in tenths of a degree.",
        "export const land = [",
    ]
    contents.extend("  " + ",".join(map(str, row)) + "," for row in rows)
    contents.append("];")
    output.write_text("\n".join(contents) + "\n", encoding="utf-8")


def write_poster(rows):
    from PIL import Image, ImageDraw

    width, height = 1000, 820
    cx, cy = width / 2, height / 2
    radius = min(width * 0.398, height * 0.435)
    yaw, pitch = map(math.radians, (-35, 22))
    image = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(image)

    def project(latitude, longitude):
        latitude, longitude = map(math.radians, (latitude, longitude))
        longitude -= yaw
        forward = math.cos(latitude) * math.cos(longitude)
        east = math.cos(latitude) * math.sin(longitude)
        up = math.sin(latitude) * math.cos(pitch) - forward * math.sin(pitch)
        depth = math.sin(latitude) * math.sin(pitch) + forward * math.cos(pitch)
        return cx + east * radius, cy - up * radius, depth

    ring = radius * 1.105
    draw.ellipse((cx - ring, cy - ring, cx + ring, cy + ring), outline="#284234", width=1)
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill="#13251d", outline="#658c67", width=2)

    def grid_line(coordinates):
        previous = None
        for latitude, longitude in coordinates:
            x, y, depth = project(latitude, longitude)
            if depth > 0 and previous is not None:
                draw.line((previous[0], previous[1], x, y), fill="#29483a", width=1)
            previous = (x, y) if depth > 0 else None

    for latitude in range(-60, 61, 20):
        grid_line((latitude, longitude) for longitude in range(-180, 181, 3))
    for longitude in range(-180, 180, 30):
        grid_line((latitude, longitude) for latitude in range(-90, 91, 3))

    for row in rows:
        for latitude, longitude in zip(row[::2], row[1::2]):
            x, y, depth = project(latitude / 10, longitude / 10)
            if depth <= 0.06:
                continue
            color = (int(92 + depth * 76), int(137 + depth * 50), int(95 + depth * 29), 255)
            size = 1.3 + depth * 0.9
            draw.ellipse((x - size, y - size, x + size, y + size), fill=color)

    for latitude, longitude in ((39.10, -84.51), (51.51, -0.13), (-23.55, -46.63), (50.11, 8.68)):
        x, y, depth = project(latitude, longitude)
        if depth > 0:
            draw.ellipse((x - 6, y - 6, x + 6, y + 6), outline="#b9e991", width=2)
            draw.ellipse((x - 2.5, y - 2.5, x + 2.5, y + 2.5), fill="#e3ffbd")

    image.save(ROOT / "assets" / "images" / "globe-poster.webp", lossless=True, method=6)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("land_geojson", type=Path)
    args = parser.parse_args()
    rows = land_rows(args.land_geojson)
    write_data(rows)
    write_poster(rows)
    print(f"Wrote {sum(map(len, rows)) // 2:,} land points and the atlas poster.")


if __name__ == "__main__":
    main()
