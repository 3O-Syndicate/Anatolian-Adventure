"""
turkish_capitals.py

Redraw the Turkish capitals Ç Ğ İ Ö Ş Ü in font/PublicPixel.ttf.

Public Pixel (CC0) fits every glyph in an 8x8 cell and squeezes accented
capitals into the space of a lowercase letter, so on screen "Ş" looks like
"ş" and "Ğ" like "ğ". The glyphs below keep a 6-pixel-tall letter and put
the accent in the empty top row (dot, dots, breve) or turn the bottom row
into the cedilla tail, so they read as capitals.

Run from the repository root; it rewrites the font in place and can be run
again safely:
    python art/turkish_capitals.py
"""
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

FONT = "font/PublicPixel.ttf"
PIXEL = 128  # font units per pixel: 8 pixels = 1024 units = 1 em

GLYPHS = {
    "Ccedilla": [
        "........",
        ".#####..",
        "##...##.",
        "##......",
        "##......",
        "##...##.",
        ".#####..",
        "...##...",
    ],
    "Gbreve": [
        "..###...",
        "........",
        ".######.",
        "##......",
        "##.####.",
        "##...##.",
        "##...##.",
        ".######.",
    ],
    "Idotaccent": [
        "...##...",
        "........",
        ".######.",
        "...##...",
        "...##...",
        "...##...",
        "...##...",
        ".######.",
    ],
    "Odieresis": [
        ".##.##..",
        "........",
        ".#####..",
        "##...##.",
        "##...##.",
        "##...##.",
        "##...##.",
        ".#####..",
    ],
    "Scedilla": [
        "........",
        ".#####..",
        "##......",
        ".#####..",
        ".....##.",
        "##...##.",
        ".#####..",
        "...##...",
    ],
    "Udieresis": [
        ".##.##..",
        "........",
        "##...##.",
        "##...##.",
        "##...##.",
        "##...##.",
        "##...##.",
        ".#####..",
    ],
}


def outline(rows):
    """Trace the filled pixels into clockwise closed contours (font units, y up)."""
    filled = {(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch == "#"}
    edges = {}
    for x, y in filled:
        # pixel corners in font units: row 0 is the top row of the em
        left, right = x * PIXEL, (x + 1) * PIXEL
        top, bottom = (8 - y) * PIXEL, (7 - y) * PIXEL
        for start, end, neighbour in (
            ((left, top), (right, top), (x, y - 1)),
            ((right, top), (right, bottom), (x + 1, y)),
            ((right, bottom), (left, bottom), (x, y + 1)),
            ((left, bottom), (left, top), (x - 1, y)),
        ):
            if neighbour not in filled:
                edges.setdefault(start, []).append(end)
    contours = []
    while edges:
        start = min(edges)
        contour = [start]
        point = start
        while True:
            ends = edges[point]
            end = ends.pop()
            if not ends:
                del edges[point]
            if end == start:
                break
            contour.append(end)
            point = end
        # drop points in the middle of straight lines
        corners = [p for i, p in enumerate(contour)
                   if not (contour[i - 1][0] == p[0] == contour[(i + 1) % len(contour)][0]
                           or contour[i - 1][1] == p[1] == contour[(i + 1) % len(contour)][1])]
        contours.append(corners)
    return contours


def main():
    font = TTFont(FONT, recalcTimestamp=False)  # same bytes on every run
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    for name, rows in GLYPHS.items():
        pen = TTGlyphPen(None)
        for contour in outline(rows):
            pen.moveTo(contour[0])
            for point in contour[1:]:
                pen.lineTo(point)
            pen.closePath()
        glyph = pen.glyph()
        glyph.recalcBounds(glyf)
        glyf[name] = glyph
        hmtx[name] = (hmtx[name][0], glyph.xMin)
    font.save(FONT)
    print(f"Redrew {', '.join(GLYPHS)} in {FONT}")


if __name__ == "__main__":
    main()
