"""Finding tiles: one result per project, with a small chart drawn from its numbers."""

from datetime import date, timedelta
from html import escape

from lettering import draw_text, text_width
from outdoors import rect
from scene import CREAM, ORANGE, TEAL
from sun import sun_times

WIDTH = 434
HEIGHT = 164
# Two slices fill a row exactly, so both outer edges line up with the panels.
SLICE_WIDTH = 440
ROW_GAP = 12
MARGIN = 24
BACKGROUND = "#33201a"
BORDER = "#5a3b2e"
BODY = "#e0d2c3"
MUTED = "#b79f8d"
DIM = "#6a4a3b"

CHART_LEFT = 236
CHART_RIGHT = WIDTH - MARGIN
CHART_TOP = 24
CHART_BOTTOM = 74
ALARM = 7
INDIA_OFFSET = 5.5


def _shares(values):
    """One row of ticks per period, lit in proportion to its percentage."""
    ticks = 50
    step = (CHART_RIGHT - CHART_LEFT) / ticks
    parts = []
    for row, (label, percent) in enumerate(values):
        y = CHART_TOP - 4 + row * 32
        lit = round(percent / 100 * ticks)
        color = ORANGE if row else TEAL
        parts += [
            rect(round(CHART_LEFT + index * step, 1), y, 2.2, 13, color if index < lit else DIM, 1)
            for index in range(ticks)
        ]
        parts.append(draw_text(CHART_LEFT, y + 26, label, 12, MUTED))
        parts.append(draw_text(CHART_RIGHT, y + 26, f"{percent}%", 12, color, align="right"))
    return parts


def _hours(values):
    """One bar for each hour of the day."""
    step = (CHART_RIGHT - CHART_LEFT) / len(values)
    peak = max(values)
    parts = []
    for hour, value in enumerate(values):
        height = round(value / peak * 44, 1)
        x = round(CHART_LEFT + hour * step, 1)
        parts.append(rect(x, 60 - height, 4.6, height, ORANGE if value == peak else TEAL, 1.5))
    for hour, label in ((0, "12 am"), (9, "9 am"), (23, "11 pm")):
        center = CHART_LEFT + hour * step + 2.3
        x = min(max(center - text_width(label, 12) / 2, CHART_LEFT), CHART_RIGHT)
        if hour == 23:
            x = CHART_RIGHT - text_width(label, 12)
        parts.append(draw_text(x, 76, label, 12, MUTED))
    return parts


def _sunrise(values):
    """Sunrise through the year in each place, with the time after 7 am filled in."""
    earliest, latest = 4.7, 7.8

    def to_y(hour):
        return CHART_BOTTOM - (hour - earliest) / (latest - earliest) * 56

    # The names sit to the right of the curves.
    right = CHART_RIGHT - 52
    line_y = to_y(ALARM)
    parts = [
        f'<clipPath id="late">{rect(CHART_LEFT, 0, 180, line_y, "#000")}</clipPath>',
        f'<path d="M{CHART_LEFT} {line_y:.1f}H{right}" stroke="{MUTED}" stroke-dasharray="3 4"/>',
    ]
    for index, (label, latitude, longitude) in enumerate(values):
        place = {"latitude": latitude, "longitude": longitude, "utc_offset_hours": INDIA_OFFSET}
        # July to June keeps the winter peak whole, in the middle of the chart.
        points = []
        for day in range(0, 366, 5):
            x = CHART_LEFT + day / 365 * (right - CHART_LEFT)
            sunrise, _ = sun_times(date(2026, 7, 1) + timedelta(days=day), place)
            points.append(f"{x:.1f} {to_y(sunrise):.1f}")
        path = "M" + "L".join(points)
        color = TEAL if index else ORANGE
        if not index:
            parts.append(
                f'<path d="{path}V{CHART_BOTTOM}H{CHART_LEFT}z" fill="{ORANGE}" '
                'opacity=".45" clip-path="url(#late)"/>'
            )
        parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2"/>')
        first_sunrise, _ = sun_times(date(2026, 7, 1), place)
        label_y = to_y(first_sunrise) + 4
        parts.append(draw_text(CHART_RIGHT, label_y, label, 12, color, align="right"))
    parts.append(draw_text(CHART_LEFT, line_y - 5, "7 am", 12, MUTED))
    return parts


def _bars(values):
    """One bar per method on a scale from 0 to 1."""
    start = CHART_LEFT + 42
    parts = []
    for row, (label, score) in enumerate(values):
        y = CHART_TOP + row * 27
        color = TEAL if row else ORANGE
        parts.append(draw_text(CHART_LEFT, y + 12, label, 13, BODY))
        parts.append(rect(start, y, CHART_RIGHT - start, 16, DIM, 3))
        parts.append(rect(start, y, round((CHART_RIGHT - start) * score, 1), 16, color, 3))
    return parts


CHARTS = {"shares": _shares, "hours": _hours, "sunrise": _sunrise, "bars": _bars}


def draw_finding(finding, is_right):
    """Return one tile, leaving half the gap between tiles on its inner side."""
    height = HEIGHT + ROW_GAP
    offset = SLICE_WIDTH - WIDTH if is_right else 0
    title = f"{finding['number']} {' '.join(finding['text'])} ({finding['project']})"
    parts = [
        f'<rect x=".5" y=".5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="12" '
        f'fill="{BACKGROUND}" stroke="{BORDER}"/>',
        draw_text(MARGIN, 60, finding["number"], 32, CREAM, "display"),
        *CHARTS[finding["chart"]](finding["values"]),
        draw_text(MARGIN, 104, finding["text"][0], 16, BODY),
        draw_text(MARGIN, 124, finding["text"][1], 16, BODY),
        draw_text(MARGIN, 147, finding["project"], 13.5, ORANGE),
    ]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-offset} 0 {SLICE_WIDTH} {height}" '
        f'width="{SLICE_WIDTH}" height="{height}" role="img">\n<title>{escape(title)}</title>\n'
        + "\n".join(parts)
        + "\n</svg>\n"
    )
