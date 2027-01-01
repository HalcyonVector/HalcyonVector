"""Full-width panels: introduction, activity and links."""

import base64
from datetime import date
from html import escape
from pathlib import Path

from lettering import draw_text, text_width
from outdoors import gradient, rect
from scene import CREAM, ORANGE, TEAL

WIDTH = 880
MARGIN = 36
COLUMN = 172
WEEKS_SHOWN = 31
GROUND = 306
TALLEST_TREE = 96
BACKGROUND = "#33201a"
BORDER = "#5a3b2e"
BODY = "#e0d2c3"
MUTED = "#b79f8d"
AVATAR = Path(__file__).resolve().parent.parent / "data" / "avatar.jpg"


def _panel(height, title, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" '
        f'width="{WIDTH}" height="{height}" role="img">\n'
        f"<title>{escape(title)}</title>\n"
        f'<rect x=".5" y=".5" width="{WIDTH - 1}" height="{height - 1}" rx="14" '
        f'fill="{BACKGROUND}" stroke="{BORDER}"/>\n{body}\n</svg>\n'
    )


def longest_streak(days):
    """Longest run of consecutive days with at least one contribution."""
    best = current = 0
    for day in days:
        current = current + 1 if day["count"] else 0
        best = max(best, current)
    return best


def current_streak(days):
    """Days in a row up to now. Today only counts once something has been pushed."""
    counts = [day["count"] for day in days]
    if counts and not counts[-1]:
        counts.pop()
    streak = 0
    while counts and counts.pop():
        streak += 1
    return streak


def _weekly_totals(days):
    """Contributions in each full week, counting back from today."""
    first = len(days) % 7
    return [
        sum(day["count"] for day in days[start : start + 7]) for start in range(first, len(days), 7)
    ]


def _heading(y, text):
    """A small section label with an orange marker."""
    return rect(MARGIN, y - 13, 5, 15, ORANGE, 2.5) + draw_text(
        MARGIN + 15, y, text, 18, ORANGE, "display"
    )


def _avatar(x, y, size):
    """My GitHub profile picture, embedded because GitHub blocks images inside images."""
    picture = AVATAR.read_bytes()
    kind = "png" if picture.startswith(b"\x89PNG") else "jpeg"
    encoded = base64.b64encode(picture).decode()
    return (
        f'<clipPath id="avatar">{rect(x, y, size, size, "#000", 16)}</clipPath>'
        f'<image x="{x}" y="{y}" width="{size}" height="{size}" clip-path="url(#avatar)" '
        f'href="data:image/{kind};base64,{encoded}"/>'
        f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="16" fill="none" '
        f'stroke="{CREAM}" stroke-width="3"/>'
    )


def draw_about(config):
    """Name, a short introduction and a few facts beside my profile picture."""
    about = config["about"]
    size = 168
    parts = [_heading(46, "About"), draw_text(MARGIN, 86, config["name"], 31, CREAM, "display")]
    for index, line in enumerate(about["lines"]):
        parts.append(draw_text(MARGIN, 118 + index * 24, line, 17, BODY))
    parts.append(_avatar(WIDTH - MARGIN - size, 34, size))

    top = 118 + len(about["lines"]) * 24
    parts.append(rect(MARGIN, top, WIDTH - MARGIN * 2, 1.5, BORDER))
    column = (WIDTH - MARGIN * 2) / len(about["facts"])
    for index, (label, *lines) in enumerate(about["facts"]):
        x = MARGIN + index * column
        parts.append(draw_text(x, top + 30, label, 15, TEAL, "display"))
        for row, line in enumerate(lines):
            parts.append(draw_text(x, top + 53 + row * 21, line, 16, BODY))
    return _panel(top + 98, f"About {config['name']}", "\n".join(parts))


def _ridge(values, peak, tall):
    """A smooth ridgeline through one value per week, as an SVG path."""
    step = WIDTH / (len(values) - 1)
    # The power keeps quiet weeks visible next to very busy ones.
    points = [
        (index * step, GROUND - 4 - (value / peak) ** 0.6 * tall)
        for index, value in enumerate(values)
    ]
    path = f"M{points[0][0]:.1f} {points[0][1]:.1f}"
    last = len(points) - 1
    for index in range(last):
        (x0, y0), (x1, y1) = points[max(index - 1, 0)], points[index]
        (x2, y2), (x3, y3) = points[index + 1], points[min(index + 2, last)]
        # Each bend follows its neighbours, and never dips into the river.
        first_y = min(y1 + (y2 - y0) / 6, GROUND - 2)
        second_y = min(y2 - (y3 - y1) / 6, GROUND - 2)
        path += (
            f"C{x1 + (x2 - x0) / 6:.1f} {first_y:.1f} "
            f"{x2 - (x3 - x1) / 6:.1f} {second_y:.1f} {x2:.1f} {y2:.1f}"
        )
    return path


def _month_labels(days, shown):
    """Each month under its part of the ridge, with the total for the whole month."""
    totals = {}
    for day in days:
        totals[day["date"][:7]] = totals.get(day["date"][:7], 0) + day["count"]
    months = {}
    for index, day in enumerate(shown):
        months.setdefault(day["date"][:7], []).append(index)
    parts = []
    for month, entries in months.items():
        if len(entries) < 20:
            continue
        center = (entries[0] + entries[-1]) / 2 / (len(shown) - 1) * WIDTH
        name = date.fromisoformat(f"{month}-01").strftime("%b")
        total = f"{totals[month]:,}"
        x = min(max(center, 50), WIDTH - 50)
        number_x = x - text_width(total, 21, "display") / 2
        parts.append(draw_text(number_x, GROUND + 30, total, 20, CREAM, "display"))
        name_x = x - text_width(name, 14.5) / 2
        parts.append(draw_text(name_x, GROUND + 48, name, 14, "#f0cdb6"))
    return parts


def _pine(x, height, width):
    """A pine standing on the river bank, as one path."""
    half = width / 2
    top, middle = GROUND - height, GROUND - height * 0.45
    return (
        f"M{x:.1f} {top:.1f}L{x + half * 0.7:.1f} {middle:.1f}H{x + half * 0.35:.1f}"
        f"L{x + half:.1f} {GROUND}H{x - half:.1f}L{x - half * 0.35:.1f} {middle:.1f}"
        f"H{x - half * 0.7:.1f}z"
    )


def _forest(shown):
    """One pine per day, taller on busier days, with the busiest one lit and labelled."""
    step = WIDTH / len(shown)
    busiest = max(shown, key=lambda day: day["count"])
    peak = busiest["count"] or 1
    trees = []
    for index, day in enumerate(shown):
        if not day["count"]:
            continue
        x = (index + 0.5) * step
        # The square root keeps quiet days visible next to very busy ones.
        height = 5 + (day["count"] / peak) ** 0.5 * (TALLEST_TREE - 5)
        trees.append((day, x, _pine(x, height, min(step * 2, 4 + height * 0.12))))
    dark = "".join(path for day, _, path in trees if day is not busiest)
    forest = f'<path d="{dark}" fill="#1a0f1c"/>'
    label = ""
    for day, x, path in trees:
        if day is busiest:
            forest += f'<path d="{path}" fill="#ffc07a"/>'
            moment = date.fromisoformat(day["date"])
            text = f"{peak} on {moment.day} {moment:%b}"
            width = text_width(text, 14)
            left = min(max(x - width / 2, 16), WIDTH - width - 16)
            # Above the highest mountain, with a dotted line down to the tree.
            label = (
                f'<path d="M{x:.1f} 130V{GROUND - TALLEST_TREE - 5}" stroke="{CREAM}" '
                'stroke-dasharray="2 4" opacity=".7"/>' + draw_text(left, 122, text, 14, CREAM)
            )
    return forest, label


def _stars():
    """A few fixed stars in the darker part of the sky."""
    places = ((58, 104), (150, 128), (262, 98), (428, 122), (506, 96), (610, 132), (700, 102))
    return "".join(
        f'<circle cx="{x}" cy="{y}" r="1.3" fill="{CREAM}" opacity=".55"/>' for x, y in places
    )


def draw_activity(snapshot):
    """The last 31 weeks at dusk: weeks are mountains, days are pines along a river."""
    days = snapshot["days"]
    totals = _weekly_totals(days)[-WEEKS_SHOWN:]
    shown = days[-len(totals) * 7 :]
    smooth = [
        sum(totals[max(index - 2, 0) : index + 3]) / len(totals[max(index - 2, 0) : index + 3])
        for index in range(len(totals))
    ]
    peak = max(totals) or 1
    far = _ridge(smooth, peak, 176)
    near = _ridge(totals, peak, 158)
    close = f"V{GROUND}H0z"
    numbers = [
        (f"{snapshot['contributions']:,}", "contributions in a year"),
        (f"{current_streak(days)} days", "current streak"),
        (f"{longest_streak(days)} days", "best streak"),
        (f"{sum(1 for day in days if day['count'])} days", "active in a year"),
    ]
    stats = []
    for index, (number, label) in enumerate(numbers):
        x = MARGIN + (index + 1) * COLUMN
        stats.append(draw_text(x, 48, number, 23, CREAM, "display"))
        stats.append(draw_text(x, 68, label, 14, MUTED))
    height = GROUND + 92
    forest, busiest_label = _forest(shown)
    view = (
        f'<path d="{far}{close}" fill="#8a4660"/><path d="{near}{close}" fill="url(#hill)"/>'
        f'<path d="{near}" fill="none" stroke="#ffc07a" stroke-width="2"/>{forest}'
    )
    mirror = f'transform="translate(0 {GROUND * 1.3:.1f}) scale(1 -.3)"'
    caption = "Each tree is a day, taller when I did more. The mountains are weeks."
    caption_x = (WIDTH - text_width(caption, 14)) / 2
    parts = [
        gradient("dusk", (BACKGROUND, "#54304a", "#a8505c", "#ee9560")),
        gradient("river", ("#8f4f5d", "#3d2638")),
        gradient("hill", ("#6b3558", "#3c2038")),
        f'<clipPath id="card">{rect(1, 1, WIDTH - 2, height - 2, "#000", 13)}</clipPath>',
        f'<g clip-path="url(#card)">{rect(0, 76, WIDTH, GROUND - 76, "url(#dusk)")}',
        _stars(),
        f'<circle cx="330" cy="{GROUND - 62}" r="32" fill="#ffd58c"/>',
        view,
        rect(0, GROUND, WIDTH, height - GROUND, "url(#river)"),
        f'<g opacity=".3" {mirror}>{view}</g>',
        rect(0, GROUND, WIDTH, 1.5, "#ffc98f", 0, 'opacity=".55"'),
        "</g>",
        busiest_label,
        _heading(50, "Activity"),
        *stats,
        *_month_labels(days, shown),
        draw_text(caption_x, GROUND + 76, caption, 14, "#f0cdb6"),
    ]
    return _panel(height, "Contributions per day and week, with monthly totals", "\n".join(parts))


# Small line icons on a 24 by 24 grid for the guide under the room.
GUIDE_ICONS = {
    "window": "M4 3h16v18H4zM12 3v18M4 12h16",
    "clock": "M12 3a9 9 0 1 0 .1 0M12 7v5l3.500 2",
    "calendar": "M4 5h16v15H4zM4 10h16M8 3v4M16 3v4",
    "screen": "M3 4h18v12H3zM8 20h8M12 16v4",
    "lights": "M4 4h16v16H4zM8.500 9h.1M12 9h.1M15.500 9h.1M8.500 14h.1M12 14h.1M15.500 14h.1",
    "picture": "M3 4h18v16H3zM3 17l6-6 4 4 3-3 5 5M15.500 8.500h.1",
}


def draw_guide(items):
    """A one-line key to the room: an icon and a few words for each object."""
    parts = []
    icon_width = 30
    widths = [icon_width + text_width(item["text"], 15.5) for item in items]
    gap = (WIDTH - MARGIN * 2 - sum(widths)) / (len(items) - 1)
    x = MARGIN
    for item, width in zip(items, widths, strict=True):
        parts.append(
            f'<g transform="translate({x:.1f} 18)" fill="none" stroke="{TEAL}" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{GUIDE_ICONS[item["icon"]]}"/></g>'
        )
        parts.append(draw_text(x + icon_width, 35, item["text"], 15.5, BODY))
        x += width + gap
    title = ". ".join(f"{item['icon'].capitalize()}: {item['text']}" for item in items)
    return _panel(60, title, "\n".join(parts))


def draw_link(label, index, count):
    """One button. Together the buttons fill a row from edge to edge."""
    gap, height = 12, 50
    slice_width = WIDTH / count
    button = (WIDTH - gap * (count - 1)) / count
    left = index * (button + gap) - index * slice_width
    x = left + (button - text_width(label, 17.5, "display")) / 2
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {slice_width:g} {height}" '
        f'width="{slice_width:g}" height="{height}" role="img">\n<title>{escape(label)}</title>\n'
        f'<rect x="{left + 0.5:.1f}" y=".5" width="{button - 1:.1f}" height="{height - 1}" rx="14" '
        f'fill="{BACKGROUND}" stroke="{BORDER}"/>\n'
        + draw_text(x, 31, label, 17.5, CREAM, "display")
        + "\n</svg>\n"
    )
