"""Full-width panels: introduction, numbers, activity and links."""

import base64
from datetime import date
from html import escape
from pathlib import Path

from cards import BACKGROUND, BODY, BORDER
from lettering import draw_text, text_width
from outdoors import gradient, rect
from scene import CREAM, ORANGE, TEAL

WIDTH = 880
MARGIN = 36
COLUMN = 202
WEEKS_SHOWN = 31
GROUND = 262
AVATAR = Path(__file__).resolve().parent.parent / "data" / "avatar.jpg"
MUTED = "#b79f8d"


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
    first = len(days) % 7
    weeks = [days[start : start + 7] for start in range(first, len(days), 7)]
    return weeks, [sum(day["count"] for day in week) for week in weeks]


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
    """Name and a short introduction beside my profile picture."""
    about = config["about"]
    parts = [_heading(50, "About"), draw_text(MARGIN, 92, config["name"], 32, CREAM, "display")]
    for index, line in enumerate(about["lines"]):
        parts.append(draw_text(MARGIN, 126 + index * 26, line, 18, BODY))
    bottom = 126 + len(about["lines"]) * 26
    parts.append(draw_text(MARGIN, bottom + 10, about["detail"], 15.5, MUTED))
    parts.append(_avatar(WIDTH - MARGIN - 160, 42, 160))
    return _panel(bottom + 40, f"About {config['name']}", "\n".join(parts))


def draw_section_title(text):
    """A heading strip between panels, with a line running to the edge."""
    line_x = 36 + text_width(text, 24, "display")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} 48" '
        f'width="{WIDTH}" height="48" role="img">\n<title>{escape(text)}</title>\n'
        + rect(2, 15, 6, 20, ORANGE, 3)
        + draw_text(20, 33, text, 24, ORANGE, "display")
        + rect(line_x, 25, WIDTH - line_x, 2, BORDER, 1)
        + "\n</svg>\n"
    )


def draw_stats(snapshot):
    """Four numbers in a row."""
    days = snapshot["days"]
    stats = [
        (f"{snapshot['contributions']:,}", "contributions in a year"),
        (str(len(snapshot["repos"])), "public projects"),
        (str(sum(1 for day in days if day["count"])), "active days"),
        (str(max(_weekly_totals(days)[1])), "in the best week"),
    ]
    parts = []
    for index, (number, label) in enumerate(stats):
        x = MARGIN + index * COLUMN
        parts.append(draw_text(x, 56, number, 36, TEAL, "display"))
        parts.append(draw_text(x, 82, label, 15.5, BODY))
    title = ", ".join(f"{number} {label}" for number, label in stats)
    return _panel(106, title, "\n".join(parts))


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
        parts.append(draw_text(number_x, GROUND + 38, total, 21, CREAM, "display"))
        name_x = x - text_width(name, 14.5) / 2
        parts.append(draw_text(name_x, GROUND + 58, name, 14.5, "#f0cdb6"))
    return parts


def draw_activity(days):
    """The last 31 weeks as a mountain ridge over a river at dusk."""
    _, totals = _weekly_totals(days)
    totals = totals[-WEEKS_SHOWN:]
    shown = days[-len(totals) * 7 :]
    smooth = [
        sum(totals[max(index - 2, 0) : index + 3]) / len(totals[max(index - 2, 0) : index + 3])
        for index in range(len(totals))
    ]
    peak = max(totals) or 1
    far = _ridge(smooth, peak, 150)
    near = _ridge(totals, peak, 138)
    close = f"V{GROUND}H0z"
    numbers = [
        (f"{current_streak(days)} days", "current streak"),
        (f"{longest_streak(days)} days", "best streak"),
        (str(max(day["count"] for day in days)), "on the busiest day"),
    ]
    stats = []
    for index, (number, label) in enumerate(numbers):
        x = MARGIN + (index + 1) * COLUMN
        stats.append(draw_text(x, 50, number, 24, CREAM, "display"))
        stats.append(draw_text(x, 71, label, 14.5, MUTED))
    height = GROUND + 76
    hills = (
        f'<path d="{far}{close}" fill="#7d3f5c"/><path d="{near}{close}" fill="url(#hill)"/>'
        f'<path d="{near}" fill="none" stroke="#ffc07a" stroke-width="2"/>'
    )
    mirror = f'transform="translate(0 {GROUND * 1.3:.1f}) scale(1 -.3)"'
    parts = [
        gradient("dusk", (BACKGROUND, "#54304a", "#a8505c", "#ee9560")),
        gradient("river", ("#8f4f5d", "#3d2638")),
        gradient("hill", ("#4a2744", "#241626")),
        f'<clipPath id="card">{rect(1, 1, WIDTH - 2, height - 2, "#000", 13)}</clipPath>',
        f'<g clip-path="url(#card)">{rect(0, 90, WIDTH, GROUND - 90, "url(#dusk)")}',
        f'<circle cx="330" cy="{GROUND - 44}" r="28" fill="#ffd58c"/>',
        hills,
        rect(0, GROUND, WIDTH, height - GROUND, "url(#river)"),
        f'<g opacity=".3" {mirror}>{hills}</g>',
        rect(0, GROUND, WIDTH, 1.5, "#ffc98f", 0, 'opacity=".55"'),
        "</g>",
        _heading(50, "Activity"),
        *stats,
        *_month_labels(days, shown),
    ]
    return _panel(height, "Contributions per week, with monthly totals", "\n".join(parts))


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
    """A key to the room: what each object shows, in two rows of three."""
    parts = []
    column = (WIDTH - MARGIN * 2) / 3
    for index, item in enumerate(items):
        x = MARGIN + index % 3 * column
        y = 30 + index // 3 * 66
        parts.append(
            f'<g transform="translate({x:.1f} {y}) scale(1.4)" fill="none" stroke="{TEAL}" '
            'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{GUIDE_ICONS[item["icon"]]}"/></g>'
        )
        parts.append(draw_text(x + 48, y + 14, item["title"], 17.5, CREAM, "display"))
        parts.append(draw_text(x + 48, y + 35, item["text"], 16, BODY))
    title = ". ".join(f"{item['title']}: {item['text']}" for item in items)
    return _panel(160, title, "\n".join(parts))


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
