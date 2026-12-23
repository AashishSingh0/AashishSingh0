#!/usr/bin/env python3
"""
Generate dual-theme (Light / Dark) editorial SVGs for the AashishSingh0 GitHub profile.

Uses only the Python standard library so GitHub Actions requires zero pip installs.
Fetches live statistics via the GitHub GraphQL API when a token is available, and
falls back to local sample data (scripts/sample_data.json) for offline preview.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import math
import os
import random
import sys
import urllib.error
import urllib.request
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"
SAMPLE_DATA_PATH = Path(__file__).resolve().parent / "sample_data.json"
GRAPHQL_URL = "https://api.github.com/graphql"

FONT_SERIF = "Georgia, 'Times New Roman', serif"
FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

WEEKDAY_SHORT = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
WEEKDAY_DISPLAY = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
WEEKDAY_FULL = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

THEMES = {
    "light": {
        "bg": "#FAF7F2",
        "bg_alt": "#F2ECE1",
        "surface": "#FFFDF9",
        "surface_soft": "#F5F0E7",
        "border": "#DED4C2",
        "border_strong": "#C7B69B",
        "ink": "#201811",
        "ink_secondary": "#574839",
        "ink_muted": "#82725F",
        "gold": "#966F24",
        "gold_bright": "#BC933E",
        "gold_soft": "#ECE0C6",
        "gold_glow": "#D4AE5D",
        "grid_line": "#EAE2D3",
        "pill_bg": "#F2E9D7",
        "pill_border": "#D6C39E",
        "bar_bg": "#E9E1D2",
        "track": "#EAE2D4",
        "shadow": "#DDD2BE",
        "lang_palette": ["#966F24", "#5F4626", "#C29B4F", "#3D3024", "#A48B63", "#7C6D58"],
        "iso_levels": [
            ("#EDE6DA", "#DDD3C2", "#CFC3B0"),
            ("#E2CCA0", "#C9AC75", "#B4955D"),
            ("#CAA255", "#AF873C", "#96712C"),
            ("#A37A29", "#87621D", "#6F4E14"),
            ("#6A4B16", "#53390F", "#3F2A09"),
        ],
        "iso_base": "#E3DACB",
        "iso_base_left": "#D2C5B1",
        "iso_base_right": "#C3B49E",
        "status_live": "#276449",
        "status_live_bg": "#E5EFE9",
        "status_preview": "#87621D",
        "status_preview_bg": "#F2E8D3",
    },
    "dark": {
        "bg": "#0F0E0C",
        "bg_alt": "#151310",
        "surface": "#181512",
        "surface_soft": "#1F1B16",
        "border": "#2F281F",
        "border_strong": "#463B2C",
        "ink": "#F6F0E6",
        "ink_secondary": "#CBC0AA",
        "ink_muted": "#928674",
        "gold": "#DAB870",
        "gold_bright": "#EED496",
        "gold_soft": "#2A2215",
        "gold_glow": "#DFBF75",
        "grid_line": "#1D1914",
        "pill_bg": "#221C13",
        "pill_border": "#483B26",
        "bar_bg": "#231E18",
        "track": "#26211A",
        "shadow": "#070605",
        "lang_palette": ["#E5C57B", "#B8934A", "#8B6E37", "#D1C2A6", "#6E5B3E", "#9C907B"],
        "iso_levels": [
            ("#24201A", "#1C1813", "#15120E"),
            ("#544528", "#42351E", "#322716"),
            ("#8A6E35", "#725A2A", "#5B4720"),
            ("#BE9849", "#A07E3A", "#84662E"),
            ("#EACC80", "#CCB065", "#AC904B"),
        ],
        "iso_base": "#1E1B16",
        "iso_base_left": "#16130F",
        "iso_base_right": "#100E0B",
        "status_live": "#79C59A",
        "status_live_bg": "#17271F",
        "status_preview": "#E0C078",
        "status_preview_bg": "#261F13",
    },
}

SECTIONS = [
    ("metrics", "01", "ENGINEERING METRICS", "Contributions, consistency, stack mix, and recent cadence"),
    ("projects", "02", "FEATURED PROJECTS", "Selected production systems, IoT telemetry, and core builds"),
    ("activity", "03", "CONTRIBUTION LANDSCAPE", "52-week isometric activity map and weekly rhythm"),
    ("stack", "04", "TECHNICAL STACK", "Grouped tools from raw sensor frames to cloud APIs"),
]

PROJECTS = [
    {
        "slug": "hajri",
        "index": "01",
        "category": "FULL-STACK & PWA",
        "status": "LIVE APP",
        "title": "Hajri",
        "desc_lines": [
            "Multi-tenant attendance and workforce",
            "payroll PWA with Haversine GPS geofencing.",
        ],
        "metric": "300m GPS Fence  |  0% Punch Loss Offline",
        "tags": ["FastAPI", "React 19", "PostgreSQL"],
        "kind": "geofence",
    },
    {
        "slug": "soilcortex",
        "index": "02",
        "category": "IOT & MACHINE LEARNING",
        "status": "LIVE + IOT",
        "title": "SoilCortex",
        "desc_lines": [
            "RS485 Modbus soil telemetry paired with crop",
            "ML, leaf disease vision, and voice guidance.",
        ],
        "metric": "99.5% RF Accuracy  |  8 Voice Languages",
        "tags": ["Python", "Scikit-Learn", "OpenCV"],
        "kind": "sensor",
    },
    {
        "slug": "library",
        "index": "03",
        "category": "DATABASE ENGINEERING",
        "status": "MYSQL 3NF",
        "title": "Library Management",
        "desc_lines": [
            "Normalized relational RDBMS for circulation,",
            "membership tiers, triggers, and fine audits.",
        ],
        "metric": "3NF Normalized  |  Strict ACID Compliance",
        "tags": ["MySQL", "SQL Triggers", "Indexing"],
        "kind": "schema",
    },
    {
        "slug": "elearning",
        "index": "04",
        "category": "SYSTEMS & DESKTOP",
        "status": "JAVA MVC",
        "title": "Desktop E-Learning",
        "desc_lines": [
            "Multi-threaded desktop assessment app with",
            "MVC architecture, role views, and timed quizzes.",
        ],
        "metric": "MVC Pattern  |  Thread-Safe File I/O",
        "tags": ["Java", "Java Swing", "Concurrency"],
        "kind": "mvc",
    },
]

STACK_GROUPS = [
    {
        "index": "01",
        "title": "BACKEND & CLOUD",
        "icon": "server",
        "items": ["Python", "FastAPI", "Flask", "SQLAlchemy", "REST APIs", "JWT Auth"],
    },
    {
        "index": "02",
        "title": "FRONTEND & PWA",
        "icon": "layers",
        "items": ["React 19", "Vite", "Tailwind CSS", "JavaScript", "IndexedDB", "Offline Sync"],
    },
    {
        "index": "03",
        "title": "DATA & DATABASES",
        "icon": "database",
        "items": ["PostgreSQL", "MySQL (3NF)", "SQL Triggers", "Indexing", "NumPy", "Pandas"],
    },
    {
        "index": "04",
        "title": "AI, IOT & SYSTEMS",
        "icon": "chip",
        "items": ["Scikit-Learn", "MobileNetV2", "OpenCV", "RS485 Modbus", "Java Swing", "Git & Linux"],
    },
]

FALLBACK_LANGUAGES = [
    {"name": "Python", "percent": 41.0},
    {"name": "JavaScript", "percent": 24.5},
    {"name": "Java", "percent": 15.0},
    {"name": "SQL", "percent": 11.5},
    {"name": "CSS & HTML", "percent": 8.0},
]


def esc(text):
    return html.escape(str(text), quote=True)


def sanitize_text(text, max_len=70):
    """Strip disallowed punctuation (em-dash, arrows) and clamp length cleanly."""
    cleaned = str(text or "")
    for bad, rep in (
        ("\u2014", ", "),
        ("\u2013", "-"),
        ("\u2192", " to "),
        ("\u2190", " "),
        ("\u2191", " "),
        ("\u2193", " "),
        ("\u2197", " "),
        ("\u2198", " "),
        ("->", " to "),
        ("=>", " "),
    ):
        cleaned = cleaned.replace(bad, rep)
    cleaned = " ".join(cleaned.split())
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 3].rstrip() + "..."
    return cleaned


def build_sample_calendar(end_date=None):
    """Create a realistic deterministic 52-week calendar for offline local preview."""
    if end_date is None:
        end_date = dt.date(2026, 12, 23)
    rng = random.Random(20270924)
    days_back = 364 + ((end_date.weekday() + 1) % 7)
    start_date = end_date - dt.timedelta(days=days_back)
    days = []
    cur = start_date
    idx = 0
    while cur <= end_date:
        wave = 0.5 + 0.5 * math.sin(idx / 17.5) * math.cos(idx / 43.0)
        is_weekend = cur.weekday() >= 5
        base_prob = 0.60 if not is_weekend else 0.40
        days_ago = (end_date - cur).days
        if days_ago == 12:
            count = 0
        elif days_ago < 12:
            count = rng.randint(2, 7)
        elif 92 <= days_ago < 116:
            count = rng.randint(3, 9)
        elif days_ago in (68, 142, 229):
            count = rng.randint(12, 16)
        elif rng.random() < base_prob * (0.68 + 0.55 * wave):
            roll = rng.random()
            if roll < 0.45:
                count = rng.randint(1, 2)
            elif roll < 0.78:
                count = rng.randint(3, 5)
            elif roll < 0.94:
                count = rng.randint(6, 9)
            else:
                count = rng.randint(10, 14)
        else:
            count = 0
        days.append(
            {
                "date": cur.isoformat(),
                "count": count,
                "weekday": (cur.weekday() + 1) % 7,  # 0=Sun .. 6=Sat
            }
        )
        cur += dt.timedelta(days=1)
        idx += 1
    return days


def compute_calendar_stats(days):
    """Compute streaks, active days, peak day, and Mon..Sun weekday distribution."""
    if not days:
        return {
            "current_streak": 0,
            "longest_streak": 0,
            "active_days": 0,
            "peak_count": 0,
            "peak_date": "",
            "weekday_mon_sun": [0, 0, 0, 0, 0, 0, 0],
            "best_weekday": "Monday",
            "total_days": 0,
        }
    ordered = sorted(days, key=lambda d: d["date"])
    longest = 0
    run = 0
    active_days = 0
    peak_count = 0
    peak_date = ""
    weekday_mon_sun = [0] * 7

    for d in ordered:
        cnt = int(d["count"])
        dt_obj = dt.date.fromisoformat(d["date"])
        weekday_mon_sun[dt_obj.weekday()] += cnt
        if cnt > 0:
            active_days += 1
            run += 1
            if run > longest:
                longest = run
            if cnt > peak_count:
                peak_count = cnt
                peak_date = dt_obj.strftime("%b %d").replace(" 0", " ")
        else:
            run = 0

    current = 0
    idx = len(ordered) - 1
    if idx >= 0 and ordered[idx]["count"] == 0:
        idx -= 1
    while idx >= 0 and ordered[idx]["count"] > 0:
        current += 1
        idx -= 1

    best_idx = max(range(7), key=lambda i: weekday_mon_sun[i])
    return {
        "current_streak": current,
        "longest_streak": longest,
        "active_days": active_days,
        "peak_count": peak_count,
        "peak_date": peak_date,
        "weekday_mon_sun": weekday_mon_sun,
        "best_weekday": WEEKDAY_FULL[best_idx],
        "total_days": len(ordered),
    }


def format_short_date(iso_str):
    try:
        parsed = dt.date.fromisoformat(iso_str[:10])
        return parsed.strftime("%b %d").replace(" 0", " ")
    except ValueError:
        return iso_str[:10]


def format_updated_stamp(now_utc=None):
    if now_utc is None:
        now_utc = dt.datetime.now(dt.timezone.utc)
    return now_utc.strftime("%b %d, %Y").replace(" 0", " ")


def load_sample_data():
    with SAMPLE_DATA_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)
    days = build_sample_calendar(dt.date.today())
    stats = compute_calendar_stats(days)
    total_contrib = sum(d["count"] for d in days)
    data["calendar_days"] = days
    data["total_contributions"] = total_contrib
    data["total_commits"] = max(1, int(total_contrib * 0.86))
    data["restricted_contributions"] = 0
    data["current_streak"] = stats["current_streak"]
    data["longest_streak"] = stats["longest_streak"]
    data["active_days"] = stats["active_days"]
    data["peak_count"] = stats["peak_count"]
    data["peak_date"] = stats["peak_date"]
    data["weekday_mon_sun"] = stats["weekday_mon_sun"]
    data["best_weekday"] = stats["best_weekday"]
    data["total_days"] = stats["total_days"]
    data["updated_label"] = format_updated_stamp()
    data["is_sample"] = True
    data["data_label"] = "Preview Data"
    data["languages_source"] = "Core Stack Mix"
    return data


def graphql_request(token, username):
    query = """
    query($login: String!) {
      user(login: $login) {
        login
        name
        repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false, orderBy: {field: STARGAZERS, direction: DESC}) {
          nodes {
            name
            isPrivate
            languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node {
                  name
                }
              }
            }
          }
        }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                weekday
              }
            }
          }
          commitContributionsByRepository(maxRepositories: 12) {
            repository {
              name
              isPrivate
            }
            contributions(first: 1, orderBy: {direction: DESC}) {
              totalCount
              nodes {
                occurredAt
              }
            }
          }
          pullRequestContributions(first: 6, orderBy: {direction: DESC}) {
            nodes {
              occurredAt
              pullRequest {
                repository {
                  name
                  isPrivate
                }
              }
            }
          }
          issueContributions(first: 6, orderBy: {direction: DESC}) {
            nodes {
              occurredAt
              issue {
                repository {
                  name
                  isPrivate
                }
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "AashishSingh0-profile-generator/2.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if "errors" in body and body["errors"]:
        msg = "; ".join(e.get("message", "Unknown GraphQL error") for e in body["errors"])
        raise RuntimeError(f"GitHub GraphQL error: {msg}")
    user = (body.get("data") or {}).get("user")
    if not user:
        raise RuntimeError(f"GitHub user '{username}' not found in GraphQL response")
    return user


def transform_graphql_user(user, username):
    contrib = user.get("contributionsCollection") or {}
    cal = contrib.get("contributionCalendar") or {}
    days = []
    for week in cal.get("weeks") or []:
        for day in week.get("contributionDays") or []:
            days.append(
                {
                    "date": day["date"],
                    "count": int(day["contributionCount"]),
                    "weekday": int(day["weekday"]),
                }
            )
    days.sort(key=lambda d: d["date"])

    stats = compute_calendar_stats(days)
    total_contributions = int(cal.get("totalContributions") or sum(d["count"] for d in days))
    public_commits = int(contrib.get("totalCommitContributions") or 0)
    restricted_count = int(contrib.get("restrictedContributionsCount") or 0)

    # Aggregate languages only from non-profile public non-fork repos
    repo_nodes = (user.get("repositories") or {}).get("nodes") or []
    lang_bytes = {}
    for repo in repo_nodes:
        if repo.get("isPrivate"):
            continue
        if (repo.get("name") or "").strip().lower() == username.lower():
            continue
        for edge in (repo.get("languages") or {}).get("edges") or []:
            size = int(edge.get("size") or 0)
            lang_name = ((edge.get("node") or {}).get("name") or "").strip()
            if lang_name and size > 0:
                lang_bytes[lang_name] = lang_bytes.get(lang_name, 0) + size

    if lang_bytes:
        total_b = sum(lang_bytes.values())
        sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:5]
        languages = [
            {"name": name, "percent": round((size / total_b) * 100.0, 1)}
            for name, size in sorted_langs
        ]
        if len(lang_bytes) > 5:
            shown = sum(item["percent"] for item in languages)
            other_pct = round(max(0.0, 100.0 - shown), 1)
            if other_pct >= 1.0:
                languages.append({"name": "Other", "percent": other_pct})
        languages_source = "GitHub Public"
    else:
        languages = FALLBACK_LANGUAGES
        languages_source = "Core Stack Mix"

    # Strict privacy safeguard: never emit private repo names, PR titles, or issue titles
    events = []
    private_commits_seen = False
    for entry in contrib.get("commitContributionsByRepository") or []:
        repo = entry.get("repository") or {}
        is_private = repo.get("isPrivate") is not False
        nodes = (entry.get("contributions") or {}).get("nodes") or []
        occurred = nodes[0].get("occurredAt", "") if nodes else ""
        count = int((entry.get("contributions") or {}).get("totalCount") or 0)
        if not occurred:
            continue
        if is_private:
            if not private_commits_seen:
                private_commits_seen = True
                events.append(
                    (
                        occurred,
                        {
                            "date": format_short_date(occurred),
                            "kind": "COMMIT",
                            "text": "Contributed commits to a private repository",
                        },
                    )
                )
        else:
            rname = sanitize_text(repo.get("name") or "profile repository", 30)
            noun = "push" if count == 1 else "pushes"
            events.append(
                (
                    occurred,
                    {
                        "date": format_short_date(occurred),
                        "kind": "COMMIT",
                        "text": f"Updated {rname} ({count} {noun})",
                    },
                )
            )

    for node in (contrib.get("pullRequestContributions") or {}).get("nodes") or []:
        pr = node.get("pullRequest") or {}
        repo = pr.get("repository") or {}
        occurred = node.get("occurredAt", "")
        if not occurred:
            continue
        if repo.get("isPrivate") is not False:
            text = "Opened a pull request in a private repository"
        else:
            rname = sanitize_text(repo.get("name") or "profile repository", 30)
            text = f"Opened a pull request in {rname}"
        events.append((occurred, {"date": format_short_date(occurred), "kind": "PR", "text": text}))

    for node in (contrib.get("issueContributions") or {}).get("nodes") or []:
        iss = node.get("issue") or {}
        repo = iss.get("repository") or {}
        occurred = node.get("occurredAt", "")
        if not occurred:
            continue
        if repo.get("isPrivate") is not False:
            text = "Updated an issue in a private repository"
        else:
            rname = sanitize_text(repo.get("name") or "profile repository", 30)
            text = f"Updated an issue in {rname}"
        events.append((occurred, {"date": format_short_date(occurred), "kind": "ISSUE", "text": text}))

    events.sort(key=lambda pair: pair[0], reverse=True)
    recent_activity = [item for _, item in events[:3]]

    # Fill remaining activity slots with genuine live-computed cadence insights
    derived = []
    if restricted_count > 0:
        derived.append(
            {
                "date": "1Y LOG",
                "kind": "PRIVATE",
                "text": f"{restricted_count:,} private contributions recorded anonymously",
            }
        )
    if stats["peak_count"] > 0:
        derived.append(
            {
                "date": stats["peak_date"].upper() if stats["peak_date"] else "PEAK",
                "kind": "PEAK",
                "text": f"Highest output day reached {stats['peak_count']} contributions",
            }
        )
    derived.append(
        {
            "date": "RHYTHM",
            "kind": "CADENCE",
            "text": f"Most active on {stats['best_weekday']}s across {stats['active_days']} active days",
        }
    )
    for item in derived:
        if len(recent_activity) >= 3:
            break
        if all(item["text"] != existing["text"] for existing in recent_activity):
            recent_activity.append(item)

    return {
        "is_sample": False,
        "data_label": "Live Sync",
        "username": username,
        "display_name": "Rahul Kumar Mahato",
        "subtitle": "Software Engineer | VTU CSE '27 | Bangalore",
        "cgpa": "9.24",
        "projects_count": "5+",
        "live_apps_count": "3",
        "total_commits": public_commits,
        "restricted_contributions": restricted_count,
        "total_contributions": total_contributions,
        "current_streak": stats["current_streak"],
        "longest_streak": stats["longest_streak"],
        "active_days": stats["active_days"],
        "peak_count": stats["peak_count"],
        "peak_date": stats["peak_date"],
        "weekday_mon_sun": stats["weekday_mon_sun"],
        "best_weekday": stats["best_weekday"],
        "total_days": stats["total_days"],
        "languages_source": languages_source,
        "languages": languages,
        "recent_activity": recent_activity,
        "highlights": [
            {"label": "VTU CGPA", "value": "9.24 / 10"},
            {"label": "Projects Built", "value": "5+ Projects"},
            {"label": "Production", "value": "3 Live Apps"},
            {"label": "Certifications", "value": "2x Elite NPTEL"},
        ],
        "calendar_days": days,
        "updated_label": format_updated_stamp(),
    }


def render_section_header(slug, index, title, subtitle, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 44
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
  <rect x="0" y="13" width="28" height="18" rx="9" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.9"/>
  <text x="14" y="25.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="0.4" fill="{t["gold"]}">{esc(index)}</text>
  <text x="40" y="26" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" letter-spacing="1.8" fill="{t["ink"]}">{esc(title)}</text>
  <line x1="252" y1="22" x2="544" y2="22" stroke="{t["border"]}" stroke-width="1"/>
  <circle cx="544" cy="22" r="2" fill="{t["gold"]}" opacity="0.75"/>
  <text x="{w - 2}" y="25.8" text-anchor="end" font-family="{FONT_SANS}" font-size="11" fill="{t["ink_muted"]}">{esc(subtitle)}</text>
</svg>
'''


def render_hero(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 294
    uid = f"hero-{theme_name}"

    badge_items = [
        ("CGPA 9.24", 104),
        ("5+ Projects", 112),
        ("3 Live Apps", 112),
        ("VTU CSE '27", 110),
    ]
    pills_svg = []
    px = 50
    for label, bw in badge_items:
        pills_svg.append(
            f'<g>'
            f'<rect x="{px}" y="220" width="{bw}" height="29" rx="14.5" fill="{t["surface"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
            f'<circle cx="{px + 13}" cy="234.5" r="2.2" fill="{t["gold"]}"/>'
            f'<text x="{px + bw / 2 + 5:.1f}" y="238.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.4" font-weight="600" letter-spacing="0.35" fill="{t["ink"]}">{esc(label)}</text>'
            f"</g>"
        )
        px += bw + 10

    ticks = (
        f'<path d="M18 34 V18 H34 M846 18 H862 V34 M18 260 V276 H34 M846 276 H862 V260" '
        f'fill="none" stroke="{t["gold"]}" stroke-width="1.25" opacity="0.48"/>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Rahul Kumar Mahato, Software Engineer, VTU CSE 27, Bangalore">
  <defs>
    <clipPath id="{uid}-clip">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="20"/>
    </clipPath>
    <pattern id="{uid}-grid" width="44" height="44" patternUnits="userSpaceOnUse">
      <path d="M 44 0 L 0 0 0 44" fill="none" stroke="{t["grid_line"]}" stroke-width="0.8"/>
    </pattern>
    <radialGradient id="{uid}-aura-r" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["gold_glow"]}" stop-opacity="0.30"/>
      <stop offset="55%" stop-color="{t["gold_glow"]}" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="{t["gold_glow"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{uid}-aura-l" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["gold_glow"]}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t["gold_glow"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-shimmer" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["gold"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["gold_bright"]}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t["gold"]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{uid}-top-edge" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["gold"]}" stop-opacity="0"/>
      <stop offset="28%" stop-color="{t["gold"]}" stop-opacity="0.65"/>
      <stop offset="72%" stop-color="{t["gold_bright"]}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{t["gold"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#{uid}-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{t["bg"]}"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-grid)" opacity="0.62"/>

    <!-- Layered ambient editorial glow -->
    <ellipse cx="140" cy="40" rx="220" ry="120" fill="url(#{uid}-aura-l)"/>
    <circle cx="728" cy="144" r="158" fill="url(#{uid}-aura-r)">
      <animate attributeName="opacity" values="0.7;1;0.7" dur="6.8s" repeatCount="indefinite"/>
    </circle>

    <!-- Soft top gold crest line -->
    <rect x="0" y="0" width="{w}" height="2.4" fill="url(#{uid}-top-edge)"/>

    <!-- Subtle editorial divider -->
    <line x1="582" y1="28" x2="582" y2="266" stroke="{t["border"]}" stroke-width="1" opacity="0.65"/>

    <!-- Animated bottom scanning shimmer -->
    <rect x="-280" y="{h - 3.5}" width="280" height="3" fill="url(#{uid}-shimmer)">
      <animate attributeName="x" values="-280;880" dur="7.5s" repeatCount="indefinite"/>
    </rect>
  </g>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>
  {ticks}

  <!-- Eyebrow pill -->
  <rect x="50" y="42" width="276" height="24" rx="12" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <circle cx="65" cy="54" r="3.4" fill="{t["status_live"]}">
    <animate attributeName="opacity" values="1;0.38;1" dur="2.6s" repeatCount="indefinite"/>
  </circle>
  <text x="77" y="57.7" font-family="{FONT_MONO}" font-size="9.6" font-weight="600" letter-spacing="1.05" fill="{t["ink_secondary"]}">OPEN TO SWE &amp; ML  |  @{esc(data["username"].upper())}</text>

  <!-- Dual-font editorial masthead -->
  <text x="50" y="124" font-family="{FONT_SERIF}" font-size="45" font-weight="700" letter-spacing="-0.8" fill="{t["ink"]}">{esc(data["display_name"])}</text>

  <!-- Dynamic accent bar -->
  <rect x="50" y="140" width="76" height="2.4" rx="1.2" fill="{t["gold"]}">
    <animate attributeName="width" values="56;98;56" dur="5.4s" repeatCount="indefinite"/>
  </rect>
  <polygon points="158,141.2 162,137.2 166,141.2 162,145.2" fill="{t["gold_bright"]}" opacity="0.75"/>

  <!-- Role subtitle & focus strip -->
  <text x="50" y="172" font-family="{FONT_SANS}" font-size="16.5" font-weight="600" letter-spacing="0.1" fill="{t["ink_secondary"]}">{esc(data["subtitle"])}</text>
  <text x="50" y="196" font-family="{FONT_SANS}" font-size="12.2" fill="{t["ink_muted"]}">Multi-Tenant Cloud  .  Offline-First PWAs  .  RS485 Edge IoT  .  Applied ML</text>

  <!-- Credential badges -->
  {"".join(pills_svg)}

  <!-- Subtle bottom-left status caption -->
  <text x="50" y="268" font-family="{FONT_MONO}" font-size="8.8" letter-spacing="1.1" fill="{t["ink_muted"]}">BANGALORE, INDIA  |  BUILDING DEPENDABLE SYSTEMS</text>

  <!-- Right architectural astrolabe sculpture -->
  <g transform="translate(730, 144)">
    <!-- Cardinal axis lines -->
    <g stroke="{t["border_strong"]}" stroke-width="0.9" opacity="0.55">
      <line x1="0" y1="-106" x2="0" y2="-92"/>
      <line x1="0" y1="92" x2="0" y2="106"/>
      <line x1="-106" y1="0" x2="-92" y2="0"/>
      <line x1="92" y1="0" x2="106" y2="0"/>
    </g>

    <!-- Outer graduated dial ring -->
    <g>
      <circle r="92" fill="none" stroke="{t["gold"]}" stroke-width="1" stroke-dasharray="2 8" opacity="0.55"/>
      <circle r="85" fill="none" stroke="{t["border_strong"]}" stroke-width="0.65" opacity="0.6"/>
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="56s" repeatCount="indefinite"/>
    </g>

    <!-- Counter-rotating satellite orbit -->
    <g>
      <circle r="66" fill="none" stroke="{t["gold"]}" stroke-width="0.85" stroke-dasharray="18 10 4 10" opacity="0.52"/>
      <circle cx="66" cy="0" r="3.4" fill="{t["gold_bright"]}"/>
      <circle cx="-46.6" cy="-46.6" r="2.2" fill="{t["gold"]}" opacity="0.78"/>
      <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="30s" repeatCount="indefinite"/>
    </g>

    <!-- Dual tilted orbital ellipses -->
    <g transform="rotate(-26)">
      <ellipse rx="78" ry="26" fill="none" stroke="{t["gold"]}" stroke-width="0.9" opacity="0.38"/>
      <circle r="2.6" fill="{t["gold_bright"]}">
        <animateMotion dur="9.5s" repeatCount="indefinite" path="M -78 0 A 78 26 0 1 0 78 0 A 78 26 0 1 0 -78 0"/>
      </circle>
    </g>
    <g transform="rotate(26)">
      <ellipse rx="74" ry="22" fill="none" stroke="{t["border_strong"]}" stroke-width="0.8" opacity="0.45"/>
    </g>

    <!-- Floating isometric architectural cube core -->
    <g>
      <polygon points="0,-36 31,-18 0,0 -31,-18" fill="{t["gold_soft"]}" stroke="{t["gold"]}" stroke-width="1.35"/>
      <polygon points="-31,-18 0,0 0,36 -31,18" fill="{t["surface"]}" stroke="{t["gold"]}" stroke-width="1.2"/>
      <polygon points="31,-18 0,0 0,36 31,18" fill="{t["bg_alt"]}" stroke="{t["gold"]}" stroke-width="1.2"/>
      <polygon points="0,-19 16.5,-9.5 0,0 -16.5,-9.5" fill="{t["gold"]}" opacity="0.24"/>
      <line x1="0" y1="-36" x2="0" y2="0" stroke="{t["gold_bright"]}" stroke-width="0.7" opacity="0.5"/>
      <circle cx="0" cy="0" r="3.8" fill="{t["gold_bright"]}">
        <animate attributeName="r" values="3.2;4.8;3.2" dur="3.5s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.85;1;0.85" dur="3.5s" repeatCount="indefinite"/>
      </circle>
      <animateTransform attributeName="transform" type="translate" values="0,-3;0,3;0,-3" dur="6s" repeatCount="indefinite"/>
    </g>

    <text x="0" y="122" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" letter-spacing="1.6" fill="{t["ink_muted"]}">EST. 2022  |  BLR</text>
  </g>
</svg>
'''


def build_smooth_sparkline(days, x, y, width, height, t):
    """Build a smooth cubic-bezier 12-week weekly-totals area sparkline."""
    recent = days[-84:] if len(days) >= 84 else days
    buckets = []
    chunk = max(1, math.ceil(len(recent) / 12))
    for i in range(0, len(recent), chunk):
        buckets.append(sum(d["count"] for d in recent[i : i + chunk]))
    if len(buckets) < 2:
        buckets = [2, 5, 4, 7, 6, 9]
    vmax = max(buckets) or 1
    step_x = width / max(1, len(buckets) - 1)
    pts = []
    for i, val in enumerate(buckets):
        px = x + i * step_x
        py = y + height - (val / vmax) * (height - 10) - 2
        pts.append((px, py))

    # Smooth horizontal-tangent cubic bezier segments
    segs = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        cx = (x1 + x2) / 2.0
        segs.append(f"C {cx:.1f} {y1:.1f}, {cx:.1f} {y2:.1f}, {x2:.1f} {y2:.1f}")
    line_d = " ".join(segs)
    area_d = f"{line_d} L {pts[-1][0]:.1f} {y + height:.1f} L {pts[0][0]:.1f} {y + height:.1f} Z"
    lx, ly = pts[-1]
    return (
        f'<path d="{area_d}" fill="{t["gold"]}" opacity="0.16"/>'
        f'<path d="{line_d}" fill="none" stroke="{t["gold"]}" stroke-width="2" stroke-linecap="round"/>'
        f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="5" fill="{t["gold_bright"]}" opacity="0.24">'
        f'<animate attributeName="r" values="4;7.5;4" dur="2.8s" repeatCount="indefinite"/>'
        f"</circle>"
        f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="2.8" fill="{t["gold_bright"]}"/>'
    )


def render_ring_gauge(cx, cy, r, ratio, value_text, label_text, color, t):
    """Compact architectural arc gauge inside the Streak bento tile."""
    clamped = max(0.06, min(1.0, ratio))
    circumference = 2.0 * math.pi * r
    dash = clamped * circumference
    return (
        f'<g>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["track"]}" stroke-width="4.2"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="4.2" '
        f'stroke-linecap="round" stroke-dasharray="{dash:.1f} {circumference:.1f}" '
        f'transform="rotate(-90 {cx} {cy})"/>'
        f'<text x="{cx}" y="{cy + 5.5}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="18" font-weight="700" fill="{t["ink"]}">{esc(value_text)}</text>'
        f'<text x="{cx}" y="{cy + r + 15}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.6" font-weight="600" letter-spacing="0.5" fill="{t["ink_muted"]}">{esc(label_text)}</text>'
        f"</g>"
    )


def render_bento(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 412
    uid = f"bento-{theme_name}"
    is_sample = bool(data.get("is_sample"))
    status_color = t["status_preview"] if is_sample else t["status_live"]
    status_bg = t["status_preview_bg"] if is_sample else t["status_live_bg"]
    status_text = esc(data.get("data_label", "Live Sync").upper())

    total_contrib = int(data["total_contributions"])
    total_commits = int(data["total_commits"])
    restricted = int(data.get("restricted_contributions") or 0)
    if restricted > 0 and total_commits > 0:
        commit_sub = f"Public commits: {total_commits:,}  |  Private: {restricted:,}"
    elif restricted > 0:
        commit_sub = f"Includes {restricted:,} anonymous private counts"
    else:
        commit_sub = f"Commits recorded: {total_commits:,}"

    cur_streak = int(data["current_streak"])
    lng_streak = int(data["longest_streak"])
    active_days = int(data.get("active_days") or 0)
    total_days = max(1, int(data.get("total_days") or 365))
    peak_count = int(data.get("peak_count") or 0)
    peak_date = data.get("peak_date") or "N/A"
    active_pct = int(round((active_days / total_days) * 100.0))

    spark_svg = build_smooth_sparkline(data.get("calendar_days", []), 218, 88, 128, 52, t)

    # Dual arc gauges for Coding Streak tile (never empty!)
    cur_ratio = (cur_streak / max(1, lng_streak)) if lng_streak > 0 else 0.08
    lng_ratio = min(1.0, lng_streak / 30.0) if lng_streak > 0 else 0.08
    streak_svg = (
        render_ring_gauge(436, 112, 26, cur_ratio, str(cur_streak), "CURRENT", t["ink"], t)
        + render_ring_gauge(548, 112, 26, lng_ratio, str(lng_streak), "LONGEST", t["gold"], t)
    )

    # Stacked language bar
    langs = (data.get("languages") or FALLBACK_LANGUAGES)[:6]
    bar_x, bar_y, bar_w, bar_h = 44, 218, 438, 12
    bar_segments = []
    cur_x = bar_x
    total_pct = sum(float(l["percent"]) for l in langs) or 100.0
    for idx, lang in enumerate(langs):
        seg_w = (float(lang["percent"]) / total_pct) * bar_w
        if idx == len(langs) - 1:
            seg_w = max(0.0, (bar_x + bar_w) - cur_x)
        color = t["lang_palette"][idx % len(t["lang_palette"])]
        bar_segments.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{seg_w + 0.5:.1f}" height="{bar_h}" fill="{color}"/>'
        )
        cur_x += seg_w

    legend_svg = []
    for idx, lang in enumerate(langs):
        col = idx % 3
        row = idx // 3
        lx = 44 + col * 149
        ly = 252 + row * 22
        color = t["lang_palette"][idx % len(t["lang_palette"])]
        name = sanitize_text(lang["name"], 13)
        pct = f"{float(lang['percent']):.1f}%"
        legend_svg.append(
            f'<g>'
            f'<circle cx="{lx + 4}" cy="{ly - 3.5}" r="4" fill="{color}"/>'
            f'<text x="{lx + 14}" y="{ly}" font-family="{FONT_SANS}" font-size="11.2" font-weight="500" fill="{t["ink"]}">{esc(name)}</text>'
            f'<text x="{lx + 140}" y="{ly}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" fill="{t["ink_muted"]}">{esc(pct)}</text>'
            f"</g>"
        )

    highlights = data.get("highlights") or []
    snap_svg = []
    for idx, item in enumerate(highlights[:4]):
        col = idx % 2
        row = idx // 2
        sx = 534 + col * 160
        sy = 219 + row * 40
        snap_svg.append(
            f'<g>'
            f'<text x="{sx}" y="{sy}" font-family="{FONT_MONO}" font-size="9" letter-spacing="0.8" fill="{t["ink_muted"]}">{esc(item["label"].upper())}</text>'
            f'<text x="{sx}" y="{sy + 18}" font-family="{FONT_SERIF}" font-size="16" font-weight="700" fill="{t["ink"]}">{esc(item["value"])}</text>'
            f"</g>"
        )

    # Timeline-connected Recent Activity strip (strictly sanitized)
    activity = data.get("recent_activity") or []
    act_svg = []
    if len(activity) > 1:
        act_svg.append(
            f'<line x1="106" y1="330" x2="106" y2="{330 + (min(3, len(activity)) - 1) * 23}" stroke="{t["border_strong"]}" stroke-width="1" opacity="0.7"/>'
        )
    for idx, item in enumerate(activity[:3]):
        ry = 333 + idx * 23
        date_txt = sanitize_text(item.get("date", ""), 10)
        kind_txt = sanitize_text(item.get("kind", "EVENT"), 8).upper()
        body_txt = sanitize_text(item.get("text", ""), 74)
        dot_fill = t["gold_bright"] if idx == 0 else t["surface"]
        act_svg.append(
            f'<g>'
            f'<text x="94" y="{ry}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.8" fill="{t["ink_muted"]}">{esc(date_txt)}</text>'
            f'<polygon points="106,{ry - 7.5} 110,{ry - 3.5} 106,{ry + 0.5} 102,{ry - 3.5}" fill="{dot_fill}" stroke="{t["gold"]}" stroke-width="1.1"/>'
            f'<rect x="120" y="{ry - 10.5}" width="60" height="14.5" rx="4" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.8"/>'
            f'<text x="150" y="{ry - 0.3}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.4" font-weight="700" letter-spacing="0.45" fill="{t["gold"]}">{esc(kind_txt)}</text>'
            f'<text x="194" y="{ry}" font-family="{FONT_SANS}" font-size="11.6" fill="{t["ink_secondary"]}">{esc(body_txt)}</text>'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub engineering metrics, streaks, activity cadence, and recent activity">
  <defs>
    <clipPath id="{uid}-bar-clip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6"/>
    </clipPath>
  </defs>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>

  <!-- Top telemetry bar -->
  <text x="26" y="31" font-family="{FONT_MONO}" font-size="10" font-weight="600" letter-spacing="1.2" fill="{t["ink_muted"]}">UPDATED  {esc(data.get("updated_label", "").upper())}</text>
  <text x="220" y="31" font-family="{FONT_MONO}" font-size="9.4" letter-spacing="0.6" fill="{t["gold"]}">PRIVATE REPO NAMES HIDDEN</text>

  <rect x="742" y="15" width="114" height="22" rx="11" fill="{status_bg}" stroke="{status_color}" stroke-width="0.85"/>
  <circle cx="757" cy="26" r="3" fill="{status_color}">
    <animate attributeName="opacity" values="1;0.4;1" dur="2.6s" repeatCount="indefinite"/>
  </circle>
  <text x="766" y="29.5" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" letter-spacing="0.8" fill="{status_color}">{status_text}</text>

  <!-- Row 1 Tile A: Contributions & Smooth Sparkline -->
  <rect x="24" y="48" width="344" height="118" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="44" y="72" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="1.05" fill="{t["ink_muted"]}">CONTRIBUTIONS (1Y)</text>
  <text x="348" y="72" text-anchor="end" font-family="{FONT_MONO}" font-size="8.6" font-weight="600" letter-spacing="0.6" fill="{t["gold"]}">12W TREND</text>
  <text x="44" y="122" font-family="{FONT_SERIF}" font-size="42" font-weight="700" fill="{t["ink"]}">{total_contrib:,}</text>
  <text x="44" y="148" font-family="{FONT_SANS}" font-size="11.2" fill="{t["ink_secondary"]}">{esc(commit_sub)}</text>
  {spark_svg}

  <!-- Row 1 Tile B: Coding Streak Dual Arc Gauges -->
  <rect x="380" y="48" width="224" height="118" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="400" y="72" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="1.05" fill="{t["ink_muted"]}">CODING STREAK (DAYS)</text>
  {streak_svg}

  <!-- Row 1 Tile C: Activity Rhythm (Replaces empty 0 repos / 0 stars!) -->
  <rect x="616" y="48" width="240" height="118" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="636" y="72" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="1.05" fill="{t["ink_muted"]}">ACTIVITY RHYTHM</text>
  <text x="636" y="116" font-family="{FONT_SERIF}" font-size="34" font-weight="700" fill="{t["ink"]}">{active_days}</text>
  <text x="636" y="134" font-family="{FONT_SANS}" font-size="10.8" fill="{t["ink_secondary"]}">Active days ({active_pct}%)</text>
  <line x1="744" y1="86" x2="744" y2="146" stroke="{t["border"]}" stroke-width="1"/>
  <text x="762" y="116" font-family="{FONT_SERIF}" font-size="34" font-weight="700" fill="{t["gold"]}">{peak_count}</text>
  <text x="762" y="134" font-family="{FONT_SANS}" font-size="10.8" fill="{t["ink_secondary"]}">Peak ({esc(peak_date)})</text>
  <text x="636" y="153" font-family="{FONT_MONO}" font-size="8.6" fill="{t["ink_muted"]}">Best day: {esc(data.get("best_weekday", "Monday"))}</text>

  <!-- Row 2 Tile D: Core Languages -->
  <rect x="24" y="178" width="478" height="108" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="44" y="202" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="1.05" fill="{t["ink_muted"]}">LANGUAGE MIX</text>
  <text x="482" y="202" text-anchor="end" font-family="{FONT_MONO}" font-size="8.8" font-weight="600" letter-spacing="0.6" fill="{t["gold"]}">{esc(data.get("languages_source", "Core Stack Mix").upper())}</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="{t["bar_bg"]}"/>
  <g clip-path="url(#{uid}-bar-clip)">
    {"".join(bar_segments)}
  </g>
  {"".join(legend_svg)}

  <!-- Row 2 Tile E: Verified Snapshot -->
  <rect x="514" y="178" width="342" height="108" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="534" y="202" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="1.05" fill="{t["ink_muted"]}">PROFILE SNAPSHOT</text>
  <line x1="674" y1="215" x2="674" y2="270" stroke="{t["border"]}" stroke-width="0.9" opacity="0.7"/>
  {"".join(snap_svg)}

  <!-- Row 3: Timeline Activity Feed -->
  <rect x="24" y="298" width="832" height="94" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="44" y="316" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" letter-spacing="1.2" fill="{t["gold"]}">RECENT ACTIVITY</text>
  <text x="836" y="316" text-anchor="end" font-family="{FONT_MONO}" font-size="8.4" letter-spacing="0.5" fill="{t["ink_muted"]}">AUTO-UPDATED  |  ANONYMIZED PRIVATE COUNTS</text>
  {"".join(act_svg)}
</svg>
'''


def render_project_glyph(kind, t):
    if kind == "geofence":
        return f'''<g transform="translate(364, 88)">
    <circle r="31" fill="none" stroke="{t["border_strong"]}" stroke-width="0.8" stroke-dasharray="2 4"/>
    <circle r="21" fill="{t["gold"]}" fill-opacity="0.09" stroke="{t["gold"]}" stroke-width="1.15"/>
    <circle r="9" fill="none" stroke="{t["gold_bright"]}" stroke-width="1.15">
      <animate attributeName="r" values="6;28;6" dur="4s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.9;0.06;0.9" dur="4s" repeatCount="indefinite"/>
    </circle>
    <circle r="4.2" fill="{t["gold_bright"]}"/>
    <line x1="-35" y1="0" x2="-24" y2="0" stroke="{t["border_strong"]}" stroke-width="0.9"/>
    <line x1="24" y1="0" x2="35" y2="0" stroke="{t["border_strong"]}" stroke-width="0.9"/>
    <line x1="0" y1="-35" x2="0" y2="-24" stroke="{t["border_strong"]}" stroke-width="0.9"/>
    <line x1="0" y1="24" x2="0" y2="35" stroke="{t["border_strong"]}" stroke-width="0.9"/>
  </g>'''
    if kind == "sensor":
        return f'''<g transform="translate(330, 58)">
    <rect x="0" y="0" width="76" height="58" rx="9" fill="{t["bg_alt"]}" stroke="{t["border_strong"]}" stroke-width="0.9"/>
    <line x1="8" y1="29" x2="68" y2="29" stroke="{t["border"]}" stroke-width="0.7" stroke-dasharray="2 3"/>
    <polyline points="8,36 18,36 25,16 33,44 43,22 52,32 68,32" fill="none" stroke="{t["gold"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="25" cy="16" r="2.8" fill="{t["gold_bright"]}">
      <animate attributeName="opacity" values="1;0.35;1" dur="2.1s" repeatCount="indefinite"/>
    </circle>
    <circle cx="43" cy="22" r="2.2" fill="{t["gold"]}"/>
    <rect x="10" y="47" width="32" height="4" rx="2" fill="{t["border_strong"]}" opacity="0.75"/>
    <circle cx="64" cy="49" r="2.4" fill="{t["status_live"]}"/>
  </g>'''
    if kind == "schema":
        return f'''<g transform="translate(330, 58)">
    <rect x="1" y="2" width="31" height="22" rx="4" fill="{t["bg_alt"]}" stroke="{t["gold"]}" stroke-width="1.1"/>
    <rect x="1" y="2" width="31" height="6" rx="3" fill="{t["gold"]}" opacity="0.22"/>
    <line x1="6" y1="13" x2="26" y2="13" stroke="{t["ink_muted"]}" stroke-width="1.1"/>
    <line x1="6" y1="18" x2="20" y2="18" stroke="{t["ink_muted"]}" stroke-width="1.1" opacity="0.7"/>
    <rect x="44" y="2" width="31" height="22" rx="4" fill="{t["bg_alt"]}" stroke="{t["border_strong"]}" stroke-width="1.1"/>
    <rect x="44" y="2" width="31" height="6" rx="3" fill="{t["border_strong"]}" opacity="0.3"/>
    <line x1="49" y1="13" x2="69" y2="13" stroke="{t["ink_muted"]}" stroke-width="1.1"/>
    <line x1="49" y1="18" x2="63" y2="18" stroke="{t["ink_muted"]}" stroke-width="1.1" opacity="0.7"/>
    <rect x="22" y="34" width="32" height="22" rx="4" fill="{t["gold_soft"]}" stroke="{t["gold"]}" stroke-width="1.15"/>
    <line x1="27" y1="42" x2="49" y2="42" stroke="{t["gold"]}" stroke-width="1.2"/>
    <line x1="27" y1="48" x2="43" y2="48" stroke="{t["ink_secondary"]}" stroke-width="1.1"/>
    <path d="M16.5 24 V30 H38 V34 M59.5 24 V30 H38" fill="none" stroke="{t["gold"]}" stroke-width="1.05" opacity="0.82"/>
    <circle cx="38" cy="30" r="2" fill="{t["gold_bright"]}"/>
  </g>'''
    return f'''<g transform="translate(330, 58)">
    <rect x="0" y="2" width="76" height="15" rx="4" fill="{t["bg_alt"]}" stroke="{t["gold"]}" stroke-width="1.05"/>
    <circle cx="8" cy="9.5" r="2" fill="{t["gold"]}"/>
    <circle cx="15" cy="9.5" r="2" fill="{t["border_strong"]}"/>
    <rect x="24" y="7.5" width="42" height="4" rx="2" fill="{t["gold"]}" opacity="0.35"/>
    <rect x="0" y="23" width="35" height="33" rx="4" fill="{t["bg_alt"]}" stroke="{t["border_strong"]}" stroke-width="1"/>
    <rect x="41" y="23" width="35" height="33" rx="4" fill="{t["gold_soft"]}" stroke="{t["gold"]}" stroke-width="1"/>
    <line x1="7" y1="33" x2="28" y2="33" stroke="{t["ink_muted"]}" stroke-width="1.3" stroke-linecap="round"/>
    <line x1="7" y1="41" x2="23" y2="41" stroke="{t["ink_muted"]}" stroke-width="1.3" stroke-linecap="round"/>
    <line x1="7" y1="49" x2="18" y2="49" stroke="{t["ink_muted"]}" stroke-width="1.3" stroke-linecap="round" opacity="0.65"/>
    <rect x="48" y="32" width="21" height="4.5" rx="2" fill="{t["gold"]}"/>
    <rect x="48" y="42" width="14" height="4.5" rx="2" fill="{t["gold_bright"]}" opacity="0.72">
      <animate attributeName="width" values="9;21;9" dur="3.6s" repeatCount="indefinite"/>
    </rect>
  </g>'''


def render_project_card(proj, theme_name):
    t = THEMES[theme_name]
    w, h = 432, 212
    uid = f"proj-{proj['slug']}-{theme_name}"
    pills = []
    px = 24
    for tag in proj["tags"]:
        pw = max(62, len(tag) * 7.2 + 20)
        pills.append(
            f'<rect x="{px:.1f}" y="166" width="{pw:.1f}" height="24" rx="6" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.9"/>'
            f'<text x="{px + pw / 2:.1f}" y="181.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{t["ink_secondary"]}">{esc(tag)}</text>'
        )
        px += pw + 7

    status_w = max(72, len(proj["status"]) * 6.8 + 18)
    status_x = w - 24 - status_w

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(proj["title"])} project card">
  <defs>
    <clipPath id="{uid}-clip">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16"/>
    </clipPath>
    <radialGradient id="{uid}-wash" cx="95%" cy="15%" r="55%">
      <stop offset="0%" stop-color="{t["gold_glow"]}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t["gold_glow"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g clip-path="url(#{uid}-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{t["bg"]}"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-wash)"/>
    <rect x="24" y="0" width="58" height="3" rx="1.5" fill="{t["gold"]}"/>
  </g>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>

  <text x="24" y="34" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="1.05" fill="{t["gold"]}">{esc(proj["index"])}  |  {esc(proj["category"])}</text>
  <rect x="{status_x:.1f}" y="18" width="{status_w:.1f}" height="21" rx="10.5" fill="{t["surface"]}" stroke="{t["gold"]}" stroke-width="0.9"/>
  <text x="{status_x + status_w / 2:.1f}" y="31.6" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="0.75" fill="{t["gold"]}">{esc(proj["status"])}</text>

  <text x="24" y="72" font-family="{FONT_SERIF}" font-size="22.5" font-weight="700" fill="{t["ink"]}">{esc(proj["title"])}</text>
  <text x="24" y="96" font-family="{FONT_SANS}" font-size="11.8" fill="{t["ink_secondary"]}">{esc(proj["desc_lines"][0])}</text>
  <text x="24" y="114" font-family="{FONT_SANS}" font-size="11.8" fill="{t["ink_secondary"]}">{esc(proj["desc_lines"][1])}</text>

  {render_project_glyph(proj["kind"], t)}

  <line x1="24" y1="132" x2="{w - 24}" y2="132" stroke="{t["border"]}" stroke-width="0.9"/>
  <text x="24" y="152" font-family="{FONT_MONO}" font-size="10.1" font-weight="600" letter-spacing="0.3" fill="{t["gold"]}">{esc(proj["metric"])}</text>

  {"".join(pills)}
  <text x="{w - 24}" y="181.5" text-anchor="end" font-family="{FONT_MONO}" font-size="9.3" font-weight="600" letter-spacing="0.4" fill="{t["ink_muted"]}">Case Study</text>
</svg>
'''


def render_contrib_3d(data, theme_name):
    """Render a 52-week 3D isometric cityscape with integrated Mon..Sun rhythm bar strip."""
    t = THEMES[theme_name]
    w, h = 880, 444
    days = sorted(data.get("calendar_days") or [], key=lambda d: d["date"])
    if not days:
        days = build_sample_calendar(dt.date.today())

    first_date = dt.date.fromisoformat(days[0]["date"])
    grid_start = first_date - dt.timedelta(days=(first_date.weekday() + 1) % 7)
    cell_map = {}
    max_week = 0
    max_count = 0
    active_days = 0
    peak_date = ""
    weekday_mon_sun = [0] * 7
    for d in days:
        cur = dt.date.fromisoformat(d["date"])
        delta = (cur - grid_start).days
        wk = delta // 7
        dow = delta % 7
        cnt = int(d["count"])
        cell_map[(wk, dow)] = (cnt, cur)
        weekday_mon_sun[cur.weekday()] += cnt
        if wk > max_week:
            max_week = wk
        if cnt > 0:
            active_days += 1
        if cnt > max_count:
            max_count = cnt
            peak_date = cur.strftime("%b %d").replace(" 0", " ")

    num_weeks = max_week + 1
    start_wk = max(0, num_weeks - 53)
    visible_weeks = num_weeks - start_wk

    dx = 12.8
    dy = 4.35

    def proj_xy(col, row, z=0.0):
        return col * dx - row * (dx * 0.92), col * dy + row * (dy * 1.65) - z

    def level_for(cnt):
        if cnt <= 0:
            return 0
        if max_count <= 4:
            return min(4, cnt)
        ratio = cnt / max_count
        if ratio <= 0.22:
            return 1
        if ratio <= 0.46:
            return 2
        if ratio <= 0.72:
            return 3
        return 4

    def height_for(cnt):
        if cnt <= 0:
            return 3.0
        return 6.0 + math.sqrt(cnt / max(1, max_count)) * 44.0

    min_x = min_y = float("inf")
    max_x = max_y = float("-inf")
    for c in range(visible_weeks):
        for r in range(7):
            cnt, _ = cell_map.get((start_wk + c, r), (0, None))
            zh = height_for(cnt)
            for cx, cy in (
                proj_xy(c, r, 0),
                proj_xy(c + 1, r, 0),
                proj_xy(c + 1, r + 1, 0),
                proj_xy(c, r + 1, 0),
                proj_xy(c, r, zh),
                proj_xy(c + 1, r, zh),
                proj_xy(c, r + 1, zh),
                proj_xy(c + 1, r + 1, zh),
            ):
                min_x = min(min_x, cx)
                max_x = max(max_x, cx)
                min_y = min(min_y, cy)
                max_y = max(max_y, cy)

    box_x, box_y, box_w, box_h = 34.0, 82.0, 812.0, 266.0
    raw_w = max(1.0, max_x - min_x)
    raw_h = max(1.0, max_y - min_y)
    scale = min(box_w / raw_w, box_h / raw_h)
    offset_x = box_x + (box_w - raw_w * scale) / 2.0 - min_x * scale
    offset_y = box_y + (box_h - raw_h * scale) / 2.0 - min_y * scale

    def pt(col, row, z=0.0):
        px, py = proj_xy(col, row, z)
        return offset_x + px * scale, offset_y + py * scale

    def fmt_pts(points):
        return " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in points)

    pad = 0.35
    slab_d = 9.0
    # Soft ambient drop shadow beneath slab
    s_pts = [
        pt(-pad, 7 + pad, -slab_d - 3),
        pt(visible_weeks + pad, 7 + pad, -slab_d - 3),
        pt(visible_weeks + pad, -pad, -slab_d - 3),
        pt(-pad, -pad, -slab_d - 3),
    ]
    b_top = [pt(-pad, -pad, 0), pt(visible_weeks + pad, -pad, 0), pt(visible_weeks + pad, 7 + pad, 0), pt(-pad, 7 + pad, 0)]
    b_left = [pt(-pad, 7 + pad, 0), pt(visible_weeks + pad, 7 + pad, 0), pt(visible_weeks + pad, 7 + pad, -slab_d), pt(-pad, 7 + pad, -slab_d)]
    b_right = [pt(visible_weeks + pad, -pad, 0), pt(visible_weeks + pad, 7 + pad, 0), pt(visible_weeks + pad, 7 + pad, -slab_d), pt(visible_weeks + pad, -pad, -slab_d)]

    polys = [
        f'<polygon points="{fmt_pts(s_pts)}" fill="{t["shadow"]}" opacity="0.55"/>',
        f'<polygon points="{fmt_pts(b_left)}" fill="{t["iso_base_left"]}" stroke="{t["border"]}" stroke-width="0.6"/>',
        f'<polygon points="{fmt_pts(b_right)}" fill="{t["iso_base_right"]}" stroke="{t["border"]}" stroke-width="0.6"/>',
        f'<polygon points="{fmt_pts(b_top)}" fill="{t["iso_base"]}" stroke="{t["border"]}" stroke-width="0.6"/>',
    ]

    g = 0.11
    peak_coords = []
    for diag in range(visible_weeks + 7):
        for c in range(visible_weeks):
            r = diag - c
            if r < 0 or r >= 7:
                continue
            entry = cell_map.get((start_wk + c, r))
            if entry is None:
                continue
            cnt, _ = entry
            lvl = level_for(cnt)
            zh = height_for(cnt)
            top_col, left_col, right_col = t["iso_levels"][lvl]

            p00t = pt(c + g, r + g, zh)
            p10t = pt(c + 1 - g, r + g, zh)
            p11t = pt(c + 1 - g, r + 1 - g, zh)
            p01t = pt(c + g, r + 1 - g, zh)

            p10b = pt(c + 1 - g, r + g, 0)
            p11b = pt(c + 1 - g, r + 1 - g, 0)
            p01b = pt(c + g, r + 1 - g, 0)

            polys.append(f'<polygon points="{fmt_pts([p01t, p11t, p11b, p01b])}" fill="{left_col}"/>')
            polys.append(f'<polygon points="{fmt_pts([p10t, p11t, p11b, p10b])}" fill="{right_col}"/>')
            stroke = t["gold_bright"] if lvl == 4 else (t["border"] if lvl == 0 else "none")
            sw = "0.5" if lvl == 4 else "0.28"
            polys.append(
                f'<polygon points="{fmt_pts([p00t, p10t, p11t, p01t])}" fill="{top_col}" stroke="{stroke}" stroke-width="{sw}"/>'
            )
            if cnt > 0 and cnt == max_count and len(peak_coords) < 2:
                peak_coords.append(((p00t[0] + p11t[0]) / 2.0, (p00t[1] + p11t[1]) / 2.0))

    beacons = []
    for cx, cy in peak_coords:
        beacons.append(
            f'<g>'
            f'<circle cx="{cx:.1f}" cy="{cy - 9:.1f}" r="4.5" fill="none" stroke="{t["gold_bright"]}" stroke-width="1">'
            f'<animate attributeName="r" values="2.5;11;2.5" dur="3.4s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0.9;0.05;0.9" dur="3.4s" repeatCount="indefinite"/>'
            f"</circle>"
            f'<circle cx="{cx:.1f}" cy="{cy - 9:.1f}" r="2.2" fill="{t["gold_bright"]}"/>'
            f"</g>"
        )

    month_labels = []
    seen_months = set()
    last_label_x = -999.0
    for c in range(visible_weeks):
        entry = cell_map.get((start_wk + c, 0))
        if not entry or not entry[1]:
            continue
        dt_obj = entry[1]
        key = (dt_obj.year, dt_obj.month)
        if key not in seen_months and dt_obj.day <= 10:
            seen_months.add(key)
            lx, ly = pt(c + 0.5, 7 + pad + 0.9, -slab_d)
            if abs(lx - last_label_x) >= 44 and 46 <= lx <= (w - 46):
                month_labels.append(
                    f'<text x="{lx:.1f}" y="{ly + 8:.1f}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.6" font-weight="600" letter-spacing="0.5" fill="{t["ink_muted"]}">{esc(dt_obj.strftime("%b").upper())}</text>'
                )
                last_label_x = lx

    # Integrated Mon..Sun weekday bar strip in card footer band
    wd_max = max(weekday_mon_sun) or 1
    best_wd_idx = max(range(7), key=lambda i: weekday_mon_sun[i])
    wd_bars = []
    bx_start = 42
    for i, label in enumerate(WEEKDAY_DISPLAY):
        val = weekday_mon_sun[i]
        bar_h = 4 + (val / wd_max) * 20
        bx = bx_start + i * 38
        fill = t["gold_bright"] if i == best_wd_idx else (t["gold"] if val >= wd_max * 0.6 else t["border_strong"])
        wd_bars.append(
            f'<rect x="{bx}" y="{406 - bar_h:.1f}" width="20" height="{bar_h:.1f}" rx="3" fill="{fill}"/>'
            f'<text x="{bx + 10}" y="421" text-anchor="middle" font-family="{FONT_MONO}" font-size="7.8" font-weight="600" fill="{t["ink_muted"]}">{label}</text>'
        )

    swatches = []
    sx = 736
    for lvl in range(5):
        swatches.append(
            f'<rect x="{sx}" y="25" width="12" height="12" rx="3" fill="{t["iso_levels"][lvl][0]}" stroke="{t["border"]}" stroke-width="0.6"/>'
        )
        sx += 16

    total_contrib = int(data["total_contributions"])
    avg_active = total_contrib / max(1, active_days)
    start_lbl = dt.date.fromisoformat(days[0]["date"]).strftime("%b %Y")
    end_lbl = dt.date.fromisoformat(days[-1]["date"]).strftime("%b %Y")
    peak_note = f"Peak day: {max_count} ({peak_date})" if peak_date else "Peak day: 0"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="3D isometric GitHub contribution calendar showing {total_contrib} contributions">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>

  <text x="28" y="34" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" letter-spacing="1.2" fill="{t["ink_muted"]}">{esc(start_lbl.upper())} TO {esc(end_lbl.upper())}</text>
  <text x="28" y="64" font-family="{FONT_SERIF}" font-size="25" font-weight="700" fill="{t["ink"]}">{total_contrib:,} contributions</text>
  <text x="266" y="63" font-family="{FONT_SANS}" font-size="12" fill="{t["ink_muted"]}">52-week isometric activity map</text>

  <text x="728" y="35" text-anchor="end" font-family="{FONT_MONO}" font-size="9" fill="{t["ink_muted"]}">LESS</text>
  {"".join(swatches)}
  <text x="822" y="35" font-family="{FONT_MONO}" font-size="9" fill="{t["ink_muted"]}">MORE</text>

  <rect x="656" y="46" width="196" height="22" rx="11" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="0.9"/>
  <text x="754" y="60.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.3" font-weight="600" fill="{t["gold"]}">{esc(peak_note)}</text>

  <g>{"".join(polys)}</g>
  <g>{"".join(month_labels)}</g>
  {"".join(beacons)}

  <!-- Integrated Weekday Pulse & Summary Band -->
  <rect x="24" y="370" width="832" height="58" rx="12" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="0.95"/>
  <g>{"".join(wd_bars)}</g>
  <line x1="330" y1="382" x2="330" y2="416" stroke="{t["border"]}" stroke-width="0.9"/>

  <text x="358" y="394" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="0.8" fill="{t["ink_muted"]}">ACTIVE DAYS</text>
  <text x="358" y="414" font-family="{FONT_SERIF}" font-size="17" font-weight="700" fill="{t["ink"]}">{active_days}</text>

  <text x="488" y="394" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="0.8" fill="{t["ink_muted"]}">AVG / ACTIVE DAY</text>
  <text x="488" y="414" font-family="{FONT_SERIF}" font-size="17" font-weight="700" fill="{t["ink"]}">{avg_active:.1f}</text>

  <text x="642" y="394" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="0.8" fill="{t["ink_muted"]}">PEAK WEEKDAY</text>
  <text x="642" y="414" font-family="{FONT_SERIF}" font-size="17" font-weight="700" fill="{t["gold"]}">{esc(WEEKDAY_FULL[best_wd_idx])}</text>

  <text x="836" y="403" text-anchor="end" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="0.8" fill="{t["gold"]}">{esc(data.get("data_label", "Live Sync").upper())}</text>
</svg>
'''


def render_stack_icon(kind, x, y, color):
    if kind == "server":
        return f'''<g transform="translate({x}, {y})" fill="none" stroke="{color}" stroke-width="1.25" stroke-linejoin="round">
    <rect x="0" y="1" width="14" height="5" rx="1.2"/>
    <rect x="0" y="8" width="14" height="5" rx="1.2"/>
    <circle cx="3" cy="3.5" r="0.6" fill="{color}"/>
    <circle cx="3" cy="10.5" r="0.6" fill="{color}"/>
  </g>'''
    if kind == "layers":
        return f'''<g transform="translate({x}, {y})" fill="none" stroke="{color}" stroke-width="1.25" stroke-linejoin="round">
    <polygon points="7,1 14,4.5 7,8 0,4.5"/>
    <polyline points="0,8 7,11.5 14,8"/>
    <polyline points="0,11 7,14.2 14,11"/>
  </g>'''
    if kind == "database":
        return f'''<g transform="translate({x}, {y})" fill="none" stroke="{color}" stroke-width="1.25">
    <ellipse cx="7" cy="3.2" rx="6" ry="2.2"/>
    <path d="M1 3.2 V11.2 C1 12.5 3.7 13.4 7 13.4 C10.3 13.4 13 12.5 13 11.2 V3.2"/>
    <path d="M1 7.2 C1 8.5 3.7 9.4 7 9.4 C10.3 9.4 13 8.5 13 7.2"/>
  </g>'''
    return f'''<g transform="translate({x}, {y})" fill="none" stroke="{color}" stroke-width="1.25" stroke-linecap="round">
    <rect x="3" y="3" width="8" height="8" rx="1.5"/>
    <line x1="5.5" y1="0.5" x2="5.5" y2="3"/><line x1="8.5" y1="0.5" x2="8.5" y2="3"/>
    <line x1="5.5" y1="11" x2="5.5" y2="13.5"/><line x1="8.5" y1="11" x2="8.5" y2="13.5"/>
    <line x1="0.5" y1="5.5" x2="3" y2="5.5"/><line x1="0.5" y1="8.5" x2="3" y2="8.5"/>
    <line x1="11" y1="5.5" x2="13.5" y2="5.5"/><line x1="11" y1="8.5" x2="13.5" y2="8.5"/>
  </g>'''


def render_stack(theme_name):
    t = THEMES[theme_name]
    w, h = 880, 266
    cols_svg = []
    col_w = 199
    gutter = 12
    for idx, grp in enumerate(STACK_GROUPS):
        cx = 24 + idx * (col_w + gutter)
        items_svg = []
        for r_idx, item in enumerate(grp["items"]):
            iy = 86 + r_idx * 22
            items_svg.append(
                f'<rect x="{cx + 14}" y="{iy - 12.5}" width="{col_w - 28}" height="18.5" rx="5" fill="{t["bg_alt"]}" stroke="{t["border"]}" stroke-width="0.65"/>'
                f'<circle cx="{cx + 24}" cy="{iy - 3.2}" r="2" fill="{t["gold"]}"/>'
                f'<text x="{cx + 32}" y="{iy}" font-family="{FONT_SANS}" font-size="10.8" font-weight="500" fill="{t["ink_secondary"]}">{esc(item)}</text>'
            )
        cols_svg.append(
            f'<g>'
            f'<rect x="{cx}" y="22" width="{col_w}" height="196" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'{render_stack_icon(grp["icon"], cx + 14, 36, t["gold"])}'
            f'<text x="{cx + 36}" y="47" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="0.8" fill="{t["gold"]}">{esc(grp["index"])}</text>'
            f'<text x="{cx + 14}" y="65" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="0.6" fill="{t["ink"]}">{esc(grp["title"])}</text>'
            f'<line x1="{cx + 14}" y1="71" x2="{cx + col_w - 14}" y2="71" stroke="{t["border"]}" stroke-width="0.8"/>'
            f'{"".join(items_svg)}'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Grouped engineering technology stack">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  {"".join(cols_svg)}
  <text x="{w / 2:.1f}" y="244" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.2" letter-spacing="1.05" fill="{t["ink_muted"]}">DELIVERY PIPELINE:   HARDWARE FRAME   .   REST API LAYER   .   OFFLINE CLIENT   .   PRODUCTION CLOUD</text>
</svg>
'''


def render_footer(theme_name):
    t = THEMES[theme_name]
    w, h = 880, 56
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Footer divider for Rahul Kumar Mahato">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <polygon points="28,28 33.5,22.5 39,28 33.5,33.5" fill="{t["gold"]}"/>
  <text x="50" y="32.5" font-family="{FONT_SERIF}" font-size="14" font-weight="700" fill="{t["ink"]}">Rahul Kumar Mahato</text>
  <text x="{w / 2:.1f}" y="31.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.6" letter-spacing="1.15" fill="{t["ink_muted"]}">VTU CSE &apos;27  |  BANGALORE</text>
  <text x="{w - 24}" y="31.5" text-anchor="end" font-family="{FONT_MONO}" font-size="9.2" letter-spacing="0.55" fill="{t["gold"]}">AUTO-UPDATED VIA GITHUB ACTIONS</text>
</svg>
'''


def write_asset(filename, content):
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    path = ASSETS_DIR / filename
    path.write_text(content, encoding="utf-8", newline="\n")
    return path


def resolve_profile_data(username, offline=False, strict=False):
    if offline:
        return load_sample_data()

    token = os.environ.get("PROFILE_GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    if not token:
        if strict:
            raise RuntimeError("No PROFILE_GH_TOKEN or GITHUB_TOKEN found in strict mode.")
        print("Notice: No GitHub token set; generating offline preview SVGs from sample_data.json.")
        return load_sample_data()

    try:
        user = graphql_request(token, username)
        return transform_graphql_user(user, username)
    except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError, TimeoutError, json.JSONDecodeError) as exc:
        if strict:
            raise
        print(f"Warning: Live GraphQL fetch failed ({exc}); falling back to sample_data.json.")
        return load_sample_data()


def main():
    parser = argparse.ArgumentParser(description="Generate dual-theme GitHub profile SVGs.")
    parser.add_argument("--username", default=os.environ.get("GITHUB_USERNAME", "AashishSingh0"))
    parser.add_argument("--offline", action="store_true", help="Force local sample data without network calls.")
    parser.add_argument("--strict", action="store_true", help="Fail non-zero if live GitHub GraphQL fetch fails.")
    args = parser.parse_args()

    data = resolve_profile_data(args.username, offline=args.offline, strict=args.strict)

    written = []
    for theme in ("light", "dark"):
        written.append(write_asset(f"hero-{theme}.svg", render_hero(data, theme)))
        for slug, index, title, subtitle in SECTIONS:
            written.append(write_asset(f"section-{slug}-{theme}.svg", render_section_header(slug, index, title, subtitle, theme)))
        written.append(write_asset(f"bento-{theme}.svg", render_bento(data, theme)))
        for proj in PROJECTS:
            written.append(write_asset(f"project-{proj['slug']}-{theme}.svg", render_project_card(proj, theme)))
        written.append(write_asset(f"contrib-3d-{theme}.svg", render_contrib_3d(data, theme)))
        written.append(write_asset(f"stack-{theme}.svg", render_stack(theme)))
        written.append(write_asset(f"footer-{theme}.svg", render_footer(theme)))

    mode = "PREVIEW (sample data)" if data.get("is_sample") else "LIVE (GitHub GraphQL)"
    print(f"Generated {len(written)} SVGs in {ASSETS_DIR} using {mode}.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
