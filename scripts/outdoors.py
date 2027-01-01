"""The view through the window: sky, towers, metro, river, weather and the kingfisher."""

import random
from pathlib import Path

ART = Path(__file__).parent / "art"
LEFT, TOP, RIGHT, BOTTOM = 164, 40, 716, 268
WIDTH = RIGHT - LEFT
HORIZON = 178
TRACK = 158

SKIES = {
    "dawn": ("#3b4a7c", "#b97f97", "#f8cf98"),
    "day": ("#3d86c6", "#86bfe3", "#d3eaf0"),
    "dusk": ("#232a5c", "#a34f78", "#f9ac5c"),
    "night": ("#070c1e", "#101b39", "#233761"),
}
STORM_SKY = ("#2b3448", "#465268", "#6c788d")
RIVERS = {
    "dawn": ("#8d7390", "#2f4169"),
    "day": ("#4b9dba", "#1b5f84"),
    "dusk": ("#a45f66", "#2c2750"),
    "night": ("#1a2c50", "#08132a"),
}
TOWERS = {
    "dawn": ("#8f7597", "#615a85"),
    "day": ("#8fb9d0", "#6596b4"),
    "dusk": ("#7d456f", "#4b2e5c"),
    "night": ("#17233f", "#0f182e"),
}
STORM_TOWERS = ("#566279", "#434f65")
NEAR = {"dawn": "#3f4166", "day": "#33606f", "dusk": "#2b2145", "night": "#060a16"}
CLOUDS = {"dawn": "#f0bfae", "day": "#ffffff", "dusk": "#c26a80", "night": "#2b3a62"}
GLINTS = {"dawn": "#fbd9a6", "day": "#d8f1f5", "dusk": "#fbb869", "night": "#6c8abb"}
HAZE = {"dawn": "#cfae9f", "day": "#d0c9b5", "dusk": "#bd8d78", "night": "#625d66"}
LAMPLIGHT = "#ffcb7a"
PM25_DAILY_LIMIT = 60

STYLE = """
.drift { animation: drift 80s ease-in-out infinite alternate; }
.metro { animation: metro 24s linear infinite; }
.glint { animation: glint 6s ease-in-out infinite; }
.late { animation-delay: -3s; }
.rain { animation: rain .8s linear infinite; }
.flash { opacity: 0; animation: flash 9s linear infinite; }
.beacon { animation: glint 3s ease-in-out infinite; }
.perched { animation: perched 18s linear infinite; }
.diving { opacity: 0; animation: diving 18s linear infinite; }
.splash { opacity: 0; animation: splash 18s ease-out infinite; transform-origin: 680px 230px; }
@keyframes drift { to { transform: translateX(60px); } }
@keyframes metro {
  0% { transform: translateX(-380px); }
  55%, 100% { transform: translateX(672px); }
}
@keyframes glint { 50% { opacity: .2; } }
@keyframes rain { to { transform: translate(-14px, 60px); } }
@keyframes flash { 0%, 94%, 96%, 98%, 100% { opacity: 0; } 95%, 97% { opacity: .5; } }
@keyframes perched { 0%, 60% { opacity: 1; } 60.5%, 80% { opacity: 0; } 82%, 100% { opacity: 1; } }
@keyframes diving {
  0%, 60% { opacity: 0; transform: none; animation-timing-function: ease-in; }
  60.5% { opacity: 1; transform: none; animation-timing-function: ease-in; }
  64% { opacity: 1; transform: translate(64px, 138px); }
  64.5%, 100% { opacity: 0; transform: translate(64px, 144px); }
}
@keyframes splash {
  0%, 63.9% { opacity: 0; transform: scale(.1); }
  64% { opacity: .9; transform: scale(.1); }
  72%, 100% { opacity: 0; transform: scale(1); }
}
"""


def describe_weather(weather):
    """Turn a WMO weather code into one plain word."""
    code = weather["code"] if weather else 0
    if code >= 95:
        return "storm"
    if 51 <= code <= 94:
        return "rain"
    if code in (45, 48):
        return "fog"
    if code in (2, 3):
        return "cloudy"
    return "clear"


def gradient(name, colors):
    """A vertical gradient through evenly spaced colors."""
    last = len(colors) - 1
    stops = "".join(
        f'<stop offset="{index / last:g}" stop-color="{color}"/>'
        for index, color in enumerate(colors)
    )
    return f'<linearGradient id="{name}" x2="0" y2="1">{stops}</linearGradient>'


def rect(x, y, width, height, color, radius=0, extra=""):
    """A filled rectangle, optionally rounded."""
    return (
        f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" '
        f'rx="{radius:g}" fill="{color}" {extra}/>'
    )


def _sky(phase, wet):
    parts = [gradient("sky", STORM_SKY if wet else SKIES[phase])]
    parts.append(rect(LEFT, TOP, WIDTH, HORIZON - TOP, "url(#sky)"))
    if wet:
        return "".join(parts)
    if phase == "night":
        stars = random.Random(5)
        for _ in range(40):
            x, y = stars.randint(LEFT, RIGHT), stars.randint(TOP, 130)
            parts.append(
                f'<circle cx="{x}" cy="{y}" r="{stars.choice([0.7, 1, 1.3])}" fill="#dbe4f7"/>'
            )
        parts.append(
            '<path d="M214 70a15 15 0 1 0 15 21a12.500 12.500 0 0 1-15-21z" fill="#f2eddb"/>'
        )
        return "".join(parts)
    color, height = {"dawn": ("#ffe9b8", 128), "day": ("#fff8d8", 82), "dusk": ("#ffdf94", 142)}[
        phase
    ]
    parts.append(
        f'<radialGradient id="sun"><stop stop-color="{color}" stop-opacity=".7"/>'
        f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
        f'<circle cx="216" cy="{height}" r="74" fill="url(#sun)"/>'
        f'<circle cx="216" cy="{height}" r="20" fill="{color}"/>'
    )
    return "".join(parts)


def _clouds(phase, weather, wet):
    count = {"clear": 2, "fog": 2, "cloudy": 5, "rain": 7, "storm": 7}[weather]
    color = "#8a95a8" if wet else CLOUDS[phase]
    spots = [(226, 66), (452, 58), (580, 76), (344, 82), (148, 80), (512, 86), (649, 60)]
    shapes = "".join(
        f'<path transform="translate({x} {y})" d="M0 12h74a8 8 0 0 0-5-15a13 13 0 0 0-23-7'
        f'a17 17 0 0 0-29 7a9 9 0 0 0-17 15z"/>'
        for x, y in spots[:count]
    )
    return f'<g class="drift" fill="{color}" opacity=".5">{shapes}</g>'


def _towers(phase, wet):
    plan = random.Random(21)
    parts = []
    for layer, color in enumerate(STORM_TOWERS if wet else TOWERS[phase]):
        x = LEFT - 6
        while x < RIGHT:
            width = plan.choice([20, 26, 32, 38])
            height = plan.choice([28, 36, 46, 58, 74]) - layer * 14
            if x + width > LEFT - 6 and x + width > 186 and x < 246:
                height = min(height, 18)
            if x + width > 596 and x < 690:
                height = min(height, 34)
            top = HORIZON - height
            parts.append(rect(x, top, width, height, color, 2))
            if phase != "day":
                for row in range(top + 7, TRACK - 24, 8):
                    for column in range(x + 5, x + width - 5, 7):
                        if plan.random() < 0.3:
                            parts.append(rect(column, row, 3, 4, LAMPLIGHT, 0.6, 'opacity=".8"'))
            x += width + plan.choice([1, 4, 10, 18])
    return "".join(parts)


def _viaduct(color):
    """Raised track on wide-headed piers."""
    drop = HORIZON - TRACK - 8
    piers = "".join(
        f'<path d="M{x - 13} {TRACK + 6}h26l-8 6v{drop}h-10v-{drop}z" fill="{color}"/>'
        for x in range(LEFT + 30, RIGHT, 84)
    )
    deck = rect(LEFT, TRACK, WIDTH, 7, color)
    edge = rect(LEFT, TRACK, WIDTH, 1.6, "#ffffff", 0, 'opacity=".22"')
    return piers + deck + edge


def _coach(x, is_front):
    """One coach. The front one has a sloping nose, a windscreen and a headlight."""
    top, length = TRACK - 21, 78
    end = x + length
    nose = (
        f"H{end - 16}C{end - 6} {top} {end - 2} {top + 9} {end} {top + 15}V{top + 19}"
        if is_front
        else f"H{end - 2}q2 0 2 2V{top + 19}"
    )
    parts = [
        f'<path d="M{x + 2} {top}{nose}H{x}V{top + 2}q0-2 2-2z" fill="url(#steel)"/>',
        rect(x + 14, top - 2.2, 18, 2.4, "#8f9aa8", 1),
        rect(x + 42, top - 2.2, 12, 2.4, "#8f9aa8", 1),
        rect(x + 3, top + 4, length - (22 if is_front else 6), 7, "#26323f", 2),
    ]
    windows = 3 if is_front else 4
    parts.extend(rect(x + 5 + n * 18, top + 5, 13, 5, "#ffe2a3", 1.2) for n in range(windows))
    parts.extend(
        f'<path d="M{x + 20 + n * 18} {top + 3}v15" stroke="#8f9aa8" stroke-width=".9"/>'
        for n in range(windows - 1)
    )
    parts.append(rect(x, top + 13.5, length - (1 if is_front else 0), 2.6, "#1fa3b4"))
    if is_front:
        parts.append(
            f'<path d="M{end - 15} {top + 3}c6 0 9 4 11 8h-11z" fill="#1c2833"/>'
            f'<circle cx="{end - 4}" cy="{top + 16}" r="1.8" fill="#fff6d6"/>'
            f'<path d="M{end - 3} {top + 15}l44-6v16z" fill="url(#beam)"/>'
        )
    return "".join(parts)


def _metro(color):
    """A four-coach train crossing the viaduct."""
    shading = gradient("steel", ("#f7f9fb", "#d3dae2", "#aeb8c4")) + (
        '<linearGradient id="beam"><stop stop-color="#fff0c0" stop-opacity=".5"/>'
        '<stop offset="1" stop-color="#fff0c0" stop-opacity="0"/></linearGradient>'
    )
    joints = "".join(rect(LEFT + n * 81 - 4, TRACK - 17, 5, 14, "#39434f") for n in (1, 2, 3))
    coaches = "".join(_coach(LEFT + index * 81, index == 3) for index in range(4))
    return f'{shading}<g class="metro">{joints}{coaches}</g>{_viaduct(color)}'


def _river(phase):
    spots = random.Random(8)
    lines = {"glint": [], "glint late": []}
    for index in range(60):
        x = spots.choice([spots.randint(LEFT, RIGHT), spots.randint(140, 245)])
        y = spots.randint(HORIZON + 6, BOTTOM - 4)
        name = "glint late" if index % 2 else "glint"
        lines[name].append(f"M{x} {y}h{spots.randint(8, 22)}")
    glints = "".join(
        f'<path class="{name}" d="{"".join(d)}" stroke="{GLINTS[phase]}" stroke-width="1.6" '
        'stroke-linecap="round" opacity=".7"/>'
        for name, d in lines.items()
    )
    water = rect(LEFT, HORIZON, WIDTH, BOTTOM - HORIZON, "url(#river)")
    return gradient("river", RIVERS[phase]) + water + glints


def _power_line(color):
    parts = []
    for x, top in ((288, 58), (692, 66)):
        parts.append(
            f'<path d="M{x} {top}L{x - 12} {HORIZON}M{x} {top}L{x + 12} {HORIZON}'
            f"M{x - 20} {top + 14}H{x + 20}M{x - 15} {top + 28}H{x + 15}"
            f"M{x - 4} {top + 34}L{x + 7} {top + 62}L{x - 10} {top + 88}"
            f'M{x + 4} {top + 34}L{x - 7} {top + 62}L{x + 10} {top + 88}"/>'
        )
        parts.append(
            f'<circle class="beacon" cx="{x}" cy="{top - 2}" r="2.4" fill="#ff5a47" stroke="none"/>'
        )
    parts.append(
        '<path d="M164 69Q216 79 268 72M308 72Q480 116 672 80M303 86Q480 130 677 94M716 80h1"/>'
    )
    return f'<g fill="none" stroke="{color}" stroke-width="1.7">{"".join(parts)}</g>'


def _kingfisher():
    """Perched on the wire, then diving with a splash every 18 seconds."""
    perched = (
        '<g class="perched"><g transform="translate(618 84)">'
        '<path d="M14-10L31 13L24 14L10-2z" fill="#0e6ea2"/>'
        '<path d="M-9-22C-12-8-6 2 4 2C12 1 15-8 11-19z" fill="#f08a3c"/>'
        '<path d="M-3-20C4-24 13-20 17-9C19-2 20 3 23 8C12 5 4-4-3-20z" fill="#17a2c6"/>'
        '<path d="M3-17C9-16 13-9 16-1C10-4 6-9 3-17z" fill="#4fd0df"/>'
        '<path d="M-12-22C-13-32-4-37 4-34C12-31 13-23 9-18C2-20-5-20-12-22z" fill="#1487b8"/>'
        '<path d="M-2-23C3-25 8-23 9-19C5-17 0-18-2-23z" fill="#fff6e6"/>'
        '<path d="M-11-28L-33-23L-11-22z" fill="#101a20"/>'
        '<circle cx="-5" cy="-28" r="2" fill="#08141a"/>'
        '<path d="M-1 2v4M4 2v4" stroke="#c4472f" stroke-width="2"/></g></g>'
    )
    bird = (ART / "diving-bird.svg").read_text(encoding="utf-8")
    diving = (
        f'<g class="diving"><g transform="translate(616 88) rotate(68) scale(.2)">{bird}</g></g>'
    )
    splash = (
        '<g class="splash" fill="none" stroke="#e3f6f8" stroke-width="1.6">'
        '<ellipse cx="680" cy="230" rx="40" ry="8"/><ellipse cx="680" cy="230" rx="24" ry="5"/></g>'
    )
    return splash + perched + diving


def _air(phase, weather, pm25):
    """Haze, fog, rain and lightning in front of the view."""
    parts = []
    if pm25 is not None and pm25 > PM25_DAILY_LIMIT:
        strength = min(0.25 + (pm25 - PM25_DAILY_LIMIT) / 350, 0.85)
        color = HAZE[phase]
        parts.append(
            f'<linearGradient id="haze" x2="0" y2="1"><stop stop-color="{color}" stop-opacity="0"/>'
            f'<stop offset=".7" stop-color="{color}" stop-opacity="{strength:.2f}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="{strength / 3:.2f}"/>'
            "</linearGradient>"
        )
        parts.append(rect(LEFT, TOP, WIDTH, BOTTOM - TOP, "url(#haze)"))
    if weather == "fog":
        parts.append(rect(LEFT, 90, WIDTH, BOTTOM - 90, "#cdd3da", 0, 'opacity=".5"'))
    if weather in ("rain", "storm"):
        drops = random.Random(3)
        d = "".join(
            f"M{drops.randint(LEFT, RIGHT + 20)} {drops.randint(TOP - 60, BOTTOM)}l-3 12"
            for _ in range(120)
        )
        parts.append(
            f'<path class="rain" d="{d}" stroke="#c3d2e4" stroke-width="1.2" opacity=".6"/>'
        )
    if weather == "storm":
        parts.append(rect(LEFT, TOP, WIDTH, BOTTOM - TOP, "#e6eeff", 0, 'class="flash"'))
    return "".join(parts)


def draw_view(phase, weather, pm25):
    """Everything visible through the window, clipped to the glass."""
    wet = weather in ("rain", "storm") and phase != "night"
    layers = [
        _sky(phase, wet),
        _clouds(phase, weather, wet),
        _towers(phase, wet),
        _river(phase),
        _metro(NEAR[phase]),
        _power_line(NEAR[phase]),
        _air(phase, weather, pm25),
        _kingfisher(),
    ]
    clip = f'<clipPath id="glass">{rect(LEFT, TOP, WIDTH, BOTTOM - TOP, "#000", 4)}</clipPath>'
    return f'{clip}<g clip-path="url(#glass)">{"".join(layers)}</g>'
