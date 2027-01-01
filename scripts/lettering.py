"""Draw text as outlines, so it looks the same on every device.

Letters come from Bricolage Grotesque and Figtree (SIL Open Font License).
"""

import json
from pathlib import Path

LETTERS = json.loads((Path(__file__).parent / "art" / "letters.json").read_text(encoding="utf-8"))
UNITS = 1000


def text_width(text, size, font="sans"):
    """Width of a line in SVG units."""
    return sum(_letter(character, font)[0] for character in text) * size / UNITS


def draw_text(x, y, text, size, color, font="sans", align="left"):
    """Return one line of text with its baseline at y."""
    if align == "right":
        x -= text_width(text, size, font)
    scale = size / UNITS
    shapes = []
    offset = 0
    for character in text:
        advance, outline = _letter(character, font)
        if outline:
            shapes.append(f'<path transform="translate({offset})" d="{outline}"/>')
        offset += advance
    return (
        f'<g fill="{color}" transform="translate({x:.1f} {y:.1f}) scale({scale:.4f})">'
        f"{''.join(shapes)}</g>"
    )


def shorten(text, size, limit):
    """Trim text to fit a width, ending with two dots if anything was cut."""
    if text_width(text, size) <= limit:
        return text
    while text and text_width(text + "..", size) > limit:
        text = text[:-1]
    return text.rstrip() + ".."


def _letter(character, font):
    return LETTERS[font].get(character, LETTERS[font]["?"])
