"""The main panel: a lamp-lit desk in Noida where everything comes from a project."""

from datetime import datetime, timedelta

from lettering import draw_text, shorten, text_width
from outdoors import (
    ART,
    BOTTOM,
    LEFT,
    RIGHT,
    TOP,
    describe_weather,
    draw_view,
    gradient,
    rect,
)
from outdoors import STYLE as OUTDOOR_STYLE

WIDTH = 880
HEIGHT = 420
# The room starts below this line, so nothing above the window is wasted.
CROP = 12
# Shapes that belong to the comics in _keepsakes: six spines, six bands and one cover.
COMIC_PARTS = 13
CLOCK = (78, 88)
CREAM = "#f6ead6"
TEAL = "#4fc3cc"
ORANGE = "#f59a4a"
INK = "#0c1a20"
WOOD = "#9a5d38"
WOOD_LIGHT = "#c17d4b"
WOOD_DARK = "#67402a"
METAL = "#191112"
DARK = "#3a2620"
FRAME = "#7a4e38"
# India's AQI bands: upper limit, official name, color dark enough to read on paper.
AQI_BANDS = (
    (50, "Good", "#2f8a5b"),
    (100, "Satisfactory", "#6d8f2a"),
    (200, "Moderate", "#b57a08"),
    (300, "Poor", "#cf6216"),
    (400, "Very poor", "#c03a26"),
    (999, "Severe", "#8c2438"),
)
DESK = 334
SCREEN = (302, 182, 276, 122)
COMMIT_HEIGHT = 40
# TriageGuard results: findings in each of its 14 memory images. The two images whose
# keys were recovered are listed again with the position of those findings.
FINDINGS_PER_IMAGE = (124, 116, 98, 94, 80, 78, 72, 70, 58, 48, 42, 35, 19, 18)
KEYS_RECOVERED_AFTER = {94: 88, 35: 25}

STYLE = """
.glow { animation: glow 8s ease-in-out infinite; }
.steam { animation: steam 5s ease-out infinite; }
.lit { animation: glint 5s ease-in-out infinite; }
.hand { transform-origin: 78px 88px; animation: turn linear infinite; }
.hand { animation-delay: calc(var(--now) * -1s); }
.hour { animation-duration: 43200s; }
.minute { animation-duration: 3600s; }
.second { animation-duration: 60s; }
@keyframes turn { to { transform: rotate(360deg); } }
@keyframes glow { 50% { opacity: .84; } }
@keyframes steam { from { opacity: .7; } to { opacity: 0; transform: translateY(-12px); } }
"""


def _room():
    wall = gradient("wall", ("#43291f", "#33201a")) + rect(0, 0, WIDTH, HEIGHT, "url(#wall)")
    floor = rect(0, 380, WIDTH, 40, "#22140f") + rect(0, 377, WIDTH, 3, "#553427")
    return wall + floor


def _window_frame():
    width, height = RIGHT - LEFT, BOTTOM - TOP
    outline = (
        f'<rect x="{LEFT}" y="{TOP}" width="{width}" height="{height}" rx="4" fill="none" '
        f'stroke="{FRAME}" stroke-width="8"/>'
    )
    bars = "".join(rect(LEFT + width * n / 3 - 2.5, TOP, 5, height, FRAME) for n in (1, 2))
    return outline + bars + rect(LEFT - 8, BOTTOM + 2, width + 16, 8, "#8f5f45", 3)


def hang_picture(name, x, y, width, height, view_box):
    """Hang one picture in a thin dark frame."""
    art = (ART / f"{name}.svg").read_text(encoding="utf-8")
    return (
        rect(x + 2, y + 4, width, height, "#000", 3, 'opacity=".25"')
        + rect(x, y, width, height, "#1d1210", 3)
        + f'<svg x="{x + 4}" y="{y + 4}" width="{width - 8}" height="{height - 8}" '
        f'viewBox="{view_box}" preserveAspectRatio="xMidYMid slice">'
        f'<rect width="880" height="500" fill="#071b21"/>{art}</svg>'
    )


def _gallery():
    """One large picture with a pair below it, each drawn from a project's data."""
    return "".join(
        [
            hang_picture("buses", 744, 36, 116, 130, "50 0 370 470"),
            hang_picture("flights", 744, 174, 54, 54, "118 8 190 190"),
            hang_picture("goals", 806, 174, 54, 54, "116 4 198 198"),
        ]
    )


def _clock(now):
    """A wall clock. The hands run by themselves from the time stored in --now.

    --now is the number of seconds since midnight in Noida. clock/api/room.py replaces it on
    every visit, so the clock is right whenever the page is opened.
    """
    x, y = CLOCK
    seconds = now.hour * 3600 + now.minute * 60 + now.second
    ticks = ""
    for hour in range(12):
        length, weight = (6, 2.2) if hour % 3 == 0 else (3, 1.2)
        ticks += (
            f'<path transform="rotate({hour * 30} {x} {y})" d="M{x} {y - 30}v{length}" '
            f'stroke="{DARK}" stroke-width="{weight}"/>'
        )
    hands = (
        ("hour", 17, DARK, 3.6),
        ("minute", 25, DARK, 2.4),
        ("second", 27, "#e0573f", 1.2),
    )
    return (
        f'<g style="--now: {seconds}" stroke-linecap="round">'
        f'<circle cx="{x + 2}" cy="{y + 4}" r="38" fill="#000" opacity=".25"/>'
        f'<circle cx="{x}" cy="{y}" r="36" fill="{CREAM}" stroke="{FRAME}" '
        f'stroke-width="5"/>{ticks}'
        + draw_text(x - text_width("Noida", 9) / 2, y + 17, "Noida", 9, "#8a6a55")
        + "".join(
            f'<path class="hand {name}" d="M{x} {y + 4}V{y - length}" stroke="{color}" '
            f'stroke-width="{width}"/>'
            for name, length, color, width in hands
        )
        + f'<circle cx="{x}" cy="{y}" r="3" fill="#e0573f"/></g>'
    )


def _air_calendar(air):
    """A tear-off calendar page with the date and Noida's official air quality index."""
    left, top, width, height = 24, 152, 108, 78
    middle = left + width / 2
    right = left + width
    page = (
        rect(left + 2, top + 4, width, height, "#000", 6, 'opacity=".25"')
        + rect(left, top, width, height, CREAM, 6)
        + f'<path d="M{left} {top + 21}v-15a6 6 0 0 1 6-6H{right - 6}a6 6 0 0 1 6 6v15z" '
        'fill="#b8452f"/>'
        + "".join(rect(x, top - 5, 4, 10, "#d8c3ae", 2) for x in (left + 24, right - 28))
    )
    if air is None:
        return page + draw_text(middle - 24, top + 54, "No data", 14, DARK)
    label, color = next((name, ink) for limit, name, ink in AQI_BANDS if air["aqi"] <= limit)
    measured = datetime.fromisoformat(air["measured_at"])
    day = f"{measured:%a}, {measured.day} {measured:%b}"
    number = str(air["aqi"])
    number_width = text_width(number, 30, "display")
    start = middle - (number_width + 4 + text_width("AQI", 11.5)) / 2
    return (
        page
        + draw_text(
            middle - text_width(day, 12.5, "display") / 2, top + 16, day, 12.5, CREAM, "display"
        )
        + draw_text(start, top + 51, number, 30, color, "display")
        + draw_text(start + number_width + 4, top + 51, "AQI", 11.5, "#8a6a55")
        + draw_text(middle - text_width(label, 13) / 2, top + 69, label, 13, DARK)
    )


def _desk():
    parts = [rect(x, DESK + 10, 12, 62, WOOD_DARK, 2) for x in (194, 674)]
    parts.append(rect(172, DESK, 536, 12, WOOD, 4))
    parts.append(rect(172, DESK, 536, 4, WOOD_LIGHT, 2))
    return "".join(parts)


def _monitors():
    x, y, width, height = SCREEN
    return "".join(
        [
            rect(x + width / 2 - 14, y + height, 28, 26, "#3a2b2a"),
            rect(x + width / 2 - 42, DESK - 5, 84, 5, "#4c3937", 2.5),
            rect(x - 7, y - 7, width + 14, height + 14, METAL, 8),
            rect(238, 306, 10, 26, "#3a2b2a"),
            rect(222, DESK - 5, 42, 5, "#4c3937", 2.5),
            rect(200, 246, 86, 64, METAL, 6),
        ]
    )


def _memory_screen():
    """TriageGuard on the small screen: one bar per memory image, recovered keys in orange."""
    parts = [rect(204, 250, 78, 56, INK, 3)]
    scale = 72 / max(FINDINGS_PER_IMAGE)
    for index, findings in enumerate(FINDINGS_PER_IMAGE):
        y = 253 + index * 3.7
        parts.append(rect(207, y, findings * scale, 2.2, "#2f8792", 1))
        if findings in KEYS_RECOVERED_AFTER:
            key_x = 207 + KEYS_RECOVERED_AFTER[findings] * scale
            parts.append(rect(key_x, y, 5, 2.2, ORANGE, 1))
    return "".join(parts)


def _commit_screen(commits):
    """Scroll recent commits through the large screen, looping without a seam."""
    x, y, width, height = SCREEN
    shown = list(commits)
    while shown and len(shown) < 4:
        shown *= 2
    lines = []
    for index, commit in enumerate(shown + shown[:4]):
        top = y + 22 + index * COMMIT_HEIGHT
        lines.append(draw_text(x + 14, top, shorten(commit["repo"], 12, width - 28), 12, TEAL))
        message = shorten(commit["message"], 12.5, width - 28)
        lines.append(draw_text(x + 14, top + 16, message, 12.5, "#e3e9ea"))
    loop = len(shown) * COMMIT_HEIGHT
    style = (
        f".scroll {{ animation: scroll {len(shown) * 4}s linear infinite; }}"
        f"@keyframes scroll {{ to {{ transform: translateY(-{loop}px); }} }}"
    )
    return (
        f'<style>{style}</style><clipPath id="screen">{rect(x, y, width, height, "#000", 3)}'
        f"</clipPath>{rect(x, y, width, height, INK, 3)}"
        f'<g clip-path="url(#screen)"><g class="scroll">{"".join(lines)}</g></g>'
    )


def _lamp_and_tea():
    return (
        '<path d="M612 330V268" stroke="#d09a4a" stroke-width="3.500"/>'
        + rect(596, DESK - 5, 32, 5, "#d09a4a", 2.5)
        + '<path d="M600 244h24l12 26h-48z" fill="#ffd98c"/>'
        + rect(588, 268, 48, 3, "#fff1c4", 1.5)
        + '<path d="M650 312h22l-3 22h-16z" fill="#d8894b"/>'
        '<path d="M650 312h22l-.7 5h-20.600z" fill="#f2dcc0"/>'
        '<path class="steam" d="M657 306c-4-5 4-8 0-14M665 306c-4-5 4-8 0-14" fill="none" '
        'stroke="#f2e6d8" stroke-width="1.600" stroke-linecap="round"/>'
    )


def _lamp_glow():
    return (
        '<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="620" cy="272" r="430">'
        '<stop stop-color="#ffc066" stop-opacity=".5"/>'
        '<stop offset=".3" stop-color="#ff9d45" stop-opacity=".17"/>'
        '<stop offset="1" stop-color="#ff8a30" stop-opacity="0"/></radialGradient>'
        f'<rect class="glow" width="{WIDTH}" height="{HEIGHT}" fill="url(#glow)"/>'
    )


def _rack(repos, now):
    """One light per public repo, newest first: orange today, teal this week, dark if older."""
    parts = [rect(744, 300, 116, 96, METAL, 8), rect(750, 306, 104, 84, "#291c1b", 5)]
    for index, repo in enumerate(repos[:36]):
        x = 762 + index % 6 * 16
        y = 318 + index // 6 * 12.2
        age = now - datetime.fromisoformat(repo["pushed_at"])
        color, pulse = "#4f3a35", ""
        if age < timedelta(days=1):
            color, pulse = ORANGE, ' class="lit"'
        elif age < timedelta(days=7):
            color = TEAL
        parts.append(f'<circle{pulse} cx="{x}" cy="{y:g}" r="3.7" fill="{color}"/>')
    return "".join(parts)


def _plant():
    """A tall potted plant that balances the rack on the other side."""
    leaves = "".join(
        f'<path transform="rotate({angle} 94 372)" d="M94 372q-{width} -{length * 0.55:.0f} 0 '
        f'-{length}q{width} {length * 0.45:.0f} 0 {length}z" fill="{color}"/>'
        for angle, width, length, color in (
            (-62, 9, 44, "#2c6351"),
            (62, 9, 44, "#2c6351"),
            (-36, 10, 50, "#3a7d64"),
            (36, 10, 50, "#3a7d64"),
            (-12, 10, 52, "#4a9477"),
            (14, 10, 48, "#4a9477"),
        )
    )
    return (
        '<g transform="translate(-49 -139) scale(1.35)">'
        + leaves
        + '<path d="M78 370h32l-4 28H82z" fill="#b8653c"/>'
        + rect(75, 366, 38, 7, "#cf7a4c", 2)
        + "</g>"
    )


def _keepsakes():
    """A row of comics on the rack and a red scarf beside it."""
    parts = []
    x = 738
    for width, height, color in (
        (9, 34, "#c8362e"),
        (8, 32, "#2c6fb0"),
        (6, 34, "#e9b23f"),
        (9, 31, "#3c8a5a"),
        (8, 34, "#7a4496"),
        (9, 33, "#1f4f86"),
    ):
        parts.append(rect(x, 232 - height, width, height, color, 1.5))
        parts.append(rect(x, 240 - height, width, 2.5, CREAM))
        x += width + 0.6
    parts.append(
        '<g transform="rotate(7 806 216)">'
        + rect(794, 197, 25, 35, "#b8312c", 1.5)
        + rect(797, 200, 19, 5, CREAM, 1)
        + '<path d="M806.500 208l2.500 6 6-2-3 5.500 4 4.500-6 .5'
        '-3.500 5.500-3.500-5.500-6-.5 4-4.500-3-5.500 6 2z" fill="#f5c35a"/></g>'
    )
    parts.append(
        '<clipPath id="scarf"><path d="M696 292h10v84h-10zM706 292h10v66h-10z"/></clipPath>'
    )
    stripes = [rect(694, 292, 24, 90, "#d3262b")]
    for y in (306, 332, 358):
        stripes.append(rect(694, y, 24, 5, CREAM) + rect(694, y + 5, 24, 5, "#1b1414"))
    parts.append(f'<g clip-path="url(#scarf)">{"".join(stripes)}</g>')
    parts.append('<circle cx="706" cy="290" r="3.500" fill="#d09a4a"/>')
    return f'<g transform="translate(22 68)">{"".join(parts[:COMIC_PARTS])}</g>' + (
        f'<g transform="translate(18 8)">{"".join(parts[COMIC_PARTS:])}</g>'
    )


def draw_scene(config, snapshot, now, phase):
    """Return the scene for one part of the day as an SVG document."""
    weather = describe_weather(snapshot["weather"])
    layers = [
        _room(),
        draw_view(phase, weather, snapshot["air"]["pm25"] if snapshot["air"] else None),
        _window_frame(),
        _clock(now),
        _air_calendar(snapshot["air"]),
        _gallery(),
        _plant(),
        _keepsakes(),
        _rack(snapshot["repos"], now),
        _desk(),
        _monitors(),
        f'<g transform="translate(8 0)">{_lamp_and_tea()}</g>',
        _lamp_glow(),
        _memory_screen(),
        _commit_screen(snapshot["commits"]),
    ]
    still = (
        "@media (prefers-reduced-motion: reduce) { :not(.hand) { animation: none !important; } }"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {CROP} {WIDTH} {HEIGHT - CROP}" '
        f'width="{WIDTH}" height="{HEIGHT - CROP}" role="img">\n'
        f"<title>{config['name']}'s desk in {config['place']['label']}</title>\n"
        f"<style>{OUTDOOR_STYLE}{STYLE}{still}</style>\n"
        f'<clipPath id="panel"><rect y="{CROP}" width="{WIDTH}" height="{HEIGHT - CROP}" rx="14"/>'
        "</clipPath>\n"
        f'<g clip-path="url(#panel)">\n' + "\n".join(layers) + "\n</g>\n</svg>\n"
    )
