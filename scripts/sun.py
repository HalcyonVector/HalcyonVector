"""Sunrise and sunset from the published NOAA solar equations, without any web service."""

import math

# Hours around sunrise and sunset during which the sky is colored.
DAWN = (-0.75, 0.75)
DUSK = (-0.75, 0.6)


def sun_times(day, place):
    """Local clock hours of sunrise and sunset, as decimals."""
    year_angle = 2 * math.pi / 365 * (day.timetuple().tm_yday - 1)
    minutes_off = 229.18 * (
        0.000075
        + 0.001868 * math.cos(year_angle)
        - 0.032077 * math.sin(year_angle)
        - 0.014615 * math.cos(2 * year_angle)
        - 0.040849 * math.sin(2 * year_angle)
    )
    tilt = (
        0.006918
        - 0.399912 * math.cos(year_angle)
        + 0.070257 * math.sin(year_angle)
        - 0.006758 * math.cos(2 * year_angle)
        + 0.000907 * math.sin(2 * year_angle)
        - 0.002697 * math.cos(3 * year_angle)
        + 0.00148 * math.sin(3 * year_angle)
    )
    latitude = math.radians(place["latitude"])
    half_day = math.degrees(
        math.acos(
            math.cos(math.radians(90.833)) / (math.cos(latitude) * math.cos(tilt))
            - math.tan(latitude) * math.tan(tilt)
        )
    )
    noon = 12 - place["longitude"] / 15 - minutes_off / 60 + place["utc_offset_hours"]
    return noon - half_day / 15, noon + half_day / 15


def sky_schedule(day, place):
    """When each sky begins today, as [hour, name] pairs in order."""
    sunrise, sunset = sun_times(day, place)
    return [
        [0, "night"],
        [round(sunrise + DAWN[0], 3), "dawn"],
        [round(sunrise + DAWN[1], 3), "day"],
        [round(sunset + DUSK[0], 3), "dusk"],
        [round(sunset + DUSK[1], 3), "night"],
    ]


def sky_at(hour, schedule):
    """Name of the sky at a decimal hour."""
    return [name for start, name in schedule if start <= hour][-1]
