"""Turns text into SVG paths, so the lettering looks the same on every device."""
import functools
import pathlib

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS = pathlib.Path(__file__).parent / "fonts"


@functools.cache
def _font(name):
    if name == "big":
        font, where = TTFont(FONTS / "Coiny-Regular.ttf"), {}
    else:
        font, where = TTFont(FONTS / "Catamaran.ttf"), {"wght": {"body": 500, "bold": 800}[name]}
    return font.getGlyphSet(location=where), font.getBestCmap(), font["head"].unitsPerEm


def width(text, size, font="body"):
    glyphs, cmap, em = _font(font)
    return sum(glyphs[cmap[ord(c)]].width for c in text) * size / em


def write(text, x, y, size, fill, font="body", anchor="start", extra=""):
    glyphs, cmap, em = _font(font)
    k = size / em
    x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * width(text, size, font)
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in text:
        glyph = glyphs[cmap[ord(c)]]
        glyph.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += glyph.width * k
    return f'<path fill="{fill}" {extra} d="{pen.getCommands()}"/>'


def wrap(text, size, limit, font="body"):
    lines = [""]
    for word in text.split():
        trial = f"{lines[-1]} {word}".strip()
        if width(trial, size, font) <= limit:
            lines[-1] = trial
        else:
            lines.append(word)
    return lines
