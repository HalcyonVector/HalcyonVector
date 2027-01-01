"""Collect public GitHub activity and current weather into data/snapshot.json."""

import csv
import io
import json
import os
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "profile.json"
AVATAR_PATH = ROOT / "data" / "avatar.jpg"
SNAPSHOT_PATH = ROOT / "data" / "snapshot.json"
GITHUB_API = "https://api.github.com/graphql"
WEATHER_API = "https://api.open-meteo.com/v1/forecast"
AIR_CSV = (
    "https://raw.githubusercontent.com/HalcyonVector/AQI-Network-Integrity-System/master"
    "/data/processed/feed_concentrations.csv"
)
AIR_CITY = ", Noida -"
COMMITS_SHOWN = 14
COMMITS_PER_REPO = 3

USER_QUERY = """
query($login: String!) {
  user(login: $login) {
    id
    avatarUrl(size: 320)
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

REPOS_QUERY = """
query($login: String!, $author: ID!) {
  user(login: $login) {
    repositories(
      first: 100, privacy: PUBLIC, isFork: false, ownerAffiliations: OWNER,
      orderBy: {field: PUSHED_AT, direction: DESC}
    ) { nodes { ...repoFields } }
  }
}
"""

EXTRA_REPO_QUERY = """
query($owner: String!, $name: String!, $author: ID!) {
  repository(owner: $owner, name: $name) { ...repoFields }
}
"""

REPO_FIELDS = """
fragment repoFields on Repository {
  name
  pushedAt
  defaultBranchRef {
    target {
      ... on Commit {
        history(first: 20, author: {id: $author}) {
          nodes { messageHeadline committedDate }
        }
      }
    }
  }
}
"""


def read_json(url, body=None, headers=None):
    """Send a request and decode the JSON reply."""
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(url, data=data, headers=headers or {})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def github(query, **variables):
    """Run one GraphQL query and raise if GitHub reports an error."""
    headers = {
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Content-Type": "application/json",
    }
    reply = read_json(GITHUB_API, {"query": query, "variables": variables}, headers)
    if reply.get("errors"):
        raise RuntimeError(reply["errors"])
    return reply["data"]


def fetch_repos(config, author_id):
    """Return the public repos on the account plus the extra ones listed in the config."""
    login = config["login"]
    owned = github(REPOS_QUERY + REPO_FIELDS, login=login, author=author_id)
    repos = owned["user"]["repositories"]["nodes"]
    for full_name in config["extra_repos"]:
        owner, name = full_name.split("/")
        extra = github(EXTRA_REPO_QUERY + REPO_FIELDS, owner=owner, name=name, author=author_id)
        repos.append(extra["repository"])
    others = [repo for repo in repos if repo["name"].lower() != login.lower()]
    return sorted(others, key=lambda repo: repo["pushedAt"], reverse=True)


def latest_commits(repos, routine_phrases):
    """Return the newest hand-written commits across all repos, most recent first."""
    commits = []
    for repo in repos:
        branch = repo["defaultBranchRef"]
        if branch is None:
            continue
        written = [
            commit
            for commit in branch["target"]["history"]["nodes"]
            if not any(phrase in commit["messageHeadline"].lower() for phrase in routine_phrases)
        ]
        for commit in written[:COMMITS_PER_REPO]:
            commits.append(
                {
                    "repo": repo["name"],
                    "message": commit["messageHeadline"],
                    "date": commit["committedDate"],
                }
            )
    commits.sort(key=lambda commit: commit["date"], reverse=True)
    return commits[:COMMITS_SHOWN]


def fetch_weather(place):
    """Return current conditions, or None if the service is down."""
    params = {
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "current": "temperature_2m,weather_code",
    }
    try:
        reply = read_json(f"{WEATHER_API}?{urllib.parse.urlencode(params)}")
        return {
            "temperature": round(reply["current"]["temperature_2m"]),
            "code": reply["current"]["weather_code"],
        }
    except (OSError, LookupError, TypeError, ValueError) as error:
        print(f"Weather unavailable, drawing a clear sky: {error}")
        return None


def fetch_air():
    """Return Noida's latest AQI from the official station readings that AQI NIS collects.

    A station's index is its worst pollutant and the city's is the average of its stations,
    the way the pollution control board does it.
    """
    try:
        with urllib.request.urlopen(AIR_CSV, timeout=60) as response:
            text = io.TextIOWrapper(response, encoding="utf-8")
            rows = [row for row in csv.DictReader(text) if AIR_CITY in row["station"]]
        latest = max(row["hour_ist"] for row in rows)
        rows = [row for row in rows if row["hour_ist"] == latest and row["subindex"]]
        stations = {}
        for row in rows:
            stations.setdefault(row["station"], {})[row["pollutant"]] = row
        complete = [
            readings
            for readings in stations.values()
            if len(readings) >= 3 and ("PM2.5" in readings or "PM10" in readings)
        ]
        worst = [max(float(row["subindex"]) for row in item.values()) for item in complete]
        fine = [float(item["PM2.5"]["concentration"]) for item in complete if "PM2.5" in item]
        return {
            "aqi": round(sum(worst) / len(worst)),
            "pm25": round(sum(fine) / len(fine)) if fine else None,
            "stations": len(complete),
            "measured_at": latest,
        }
    except (OSError, LookupError, ValueError, ZeroDivisionError) as error:
        print(f"Air quality unavailable, leaving the gauge blank: {error}")
        return None


def save_avatar(url):
    """Keep a copy of the profile picture. The old copy stays if the download fails."""
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            AVATAR_PATH.write_bytes(response.read())
    except OSError as error:
        print(f"Profile picture unavailable, keeping the last one: {error}")


def main():
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    user = github(USER_QUERY, login=config["login"])["user"]
    repos = fetch_repos(config, user["id"])
    save_avatar(user["avatarUrl"])
    contributions = user["contributionsCollection"]
    snapshot = {
        "updated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "contributions": contributions["contributionCalendar"]["totalContributions"],
        "days": [
            {"date": day["date"], "count": day["contributionCount"]}
            for week in contributions["contributionCalendar"]["weeks"]
            for day in week["contributionDays"]
        ],
        "repos": [{"name": repo["name"], "pushed_at": repo["pushedAt"]} for repo in repos],
        "commits": latest_commits(repos, config["routine_commits"]),
        "weather": fetch_weather(config["place"]),
        "air": fetch_air(),
    }
    SNAPSHOT_PATH.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(repos)} repos and {len(snapshot['commits'])} commits")


if __name__ == "__main__":
    main()
