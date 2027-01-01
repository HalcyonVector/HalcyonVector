"""Draw the scene, the panels and the finding tiles from data/snapshot.json into assets/."""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from findings import draw_finding
from panels import draw_about, draw_activity, draw_guide, draw_link, draw_section_title
from scene import draw_scene
from sun import sky_at, sky_schedule

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"


def main():
    config = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    snapshot = json.loads((ROOT / "data" / "snapshot.json").read_text(encoding="utf-8"))
    local_zone = timezone(timedelta(hours=config["place"]["utc_offset_hours"]))
    now = datetime.fromisoformat(snapshot["updated_at"]).astimezone(local_zone)

    schedule = sky_schedule(now.date(), config["place"])
    (ROOT / "data" / "sky.json").write_text(json.dumps(schedule) + "\n", encoding="utf-8")
    skies = {name: draw_scene(config, snapshot, now, name) for _, name in schedule}

    panels = {
        "scene": skies[sky_at(now.hour + now.minute / 60, schedule)],
        **{f"scene-{name}": svg for name, svg in skies.items()},
        "guide": draw_guide(config["guide"]),
        "about": draw_about(config),
        "title-findings": draw_section_title("What I found"),
        "activity": draw_activity(snapshot),
    }
    links = config["links"]
    for index, link in enumerate(links):
        panels[f"link-{link['id']}"] = draw_link(link["label"], index, len(links))
    for index, finding in enumerate(config["findings"]):
        panels[f"finding-{finding['id']}"] = draw_finding(finding, is_right=index % 2 == 1)

    ASSETS.mkdir(exist_ok=True)
    for name, svg in panels.items():
        (ASSETS / f"{name}.svg").write_text(svg, encoding="utf-8")
    print(f"Drew {len(panels)} panels")


if __name__ == "__main__":
    main()
