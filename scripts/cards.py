"""Project cards: a picture made from the project's own data, a title and two lines."""

from html import escape

from lettering import draw_text
from outdoors import ART, rect
from scene import CREAM

WIDTH = 434
HEIGHT = 306
# Two slices fill a row exactly, so both outer edges line up with the panels.
SLICE_WIDTH = 440
ROW_GAP = 8
ART_HEIGHT = 200
BACKGROUND = "#33201a"
BORDER = "#5a3b2e"
BODY = "#e0d2c3"


def draw_project(project, is_right):
    """Return one project card, leaving half the gap between cards on its inner side."""
    height = HEIGHT + ROW_GAP
    offset = SLICE_WIDTH - WIDTH if is_right else 0
    art = (ART / f"card-{project['id']}.svg").read_text(encoding="utf-8")
    title = f"{project['title']}: {' '.join(project['text'])}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-offset} 0 {SLICE_WIDTH} {height}" '
        f'width="{SLICE_WIDTH}" height="{height}" role="img">\n'
        f"<title>{escape(title)}</title>\n"
        f'<clipPath id="card">{rect(0, 0, WIDTH, HEIGHT, "#000", 12)}</clipPath>\n'
        f'<clipPath id="art">{rect(0, 0, WIDTH, ART_HEIGHT, "#000")}</clipPath>\n'
        f'<g clip-path="url(#card)">{rect(0, 0, WIDTH, HEIGHT, BACKGROUND)}\n'
        f'<g clip-path="url(#art)">{rect(0, 0, WIDTH, ART_HEIGHT, "#071b21")}{art}</g>\n'
        f"{rect(0, ART_HEIGHT, WIDTH, 2, BORDER)}</g>\n"
        + draw_text(24, 237, project["title"], 24, CREAM, "display")
        + draw_text(24, 264, project["text"][0], 16.5, BODY)
        + draw_text(24, 286, project["text"][1], 16.5, BODY)
        + "\n</svg>\n"
    )
