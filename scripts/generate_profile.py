#!/usr/bin/env python3
"""
Generate dual-theme (Light / Dark) contribution-square editorial SVGs
for the AashishSingh0 GitHub profile.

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

WEEKDAY_DISPLAY = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
WEEKDAY_FULL = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Crisp 5x7 bitmap font for monumental "RAHUL" display matrix
FONT_5X7 = {
    "R": [
        "11110",
        "10001",
        "10001",
        "11110",
        "10100",
        "10010",
        "10001",
    ],
    "A": [
        "01110",
        "10001",
        "10001",
        "11111",
        "10001",
        "10001",
        "10001",
    ],
    "H": [
        "10001",
        "10001",
        "10001",
        "11111",
        "10001",
        "10001",
        "10001",
    ],
    "U": [
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "01110",
    ],
    "L": [
        "10000",
        "10000",
        "10000",
        "10000",
        "10000",
        "10000",
        "11111",
    ],
}

# Crisp 5x5 bitmap font for secondary "KUMAR MAHATO" matrix line
FONT_5X5 = {
    "K": ["10001", "10010", "11100", "10010", "10001"],
    "U": ["10001", "10001", "10001", "10001", "01110"],
    "M": ["10001", "11011", "10101", "10001", "10001"],
    "A": ["01110", "10001", "11111", "10001", "10001"],
    "R": ["11110", "10001", "11110", "10010", "10001"],
    "H": ["10001", "10001", "11111", "10001", "10001"],
    "T": ["11111", "00100", "00100", "00100", "00100"],
    "O": ["01110", "10001", "10001", "10001", "01110"],
}

# 17x17 contribution-square pixel monogram ("RM" inside subtle architectural frame)
RM_MOSAIC = [
    "11100000000000111",
    "10000000000000001",
    "10000000000000001",
    "00000000000000000",
    "00111100010001000",
    "00100010011011000",
    "00100010010101000",
    "00111100010001000",
    "00101000010001000",
    "00100100010001000",
    "00100010010001000",
    "00000000000000000",
    "00000111111100000",
    "00000000000000000",
    "10000000000000001",
    "10000000000000001",
    "11100000000000111",
]

THEMES = {
    "light": {
        "bg": "#FAF7F2",
        "bg_alt": "#F1EBE0",
        "surface": "#FFFDF9",
        "border": "#DDD2BE",
        "border_strong": "#C5B498",
        "ink": "#1F1710",
        "ink_secondary": "#564738",
        "ink_muted": "#82715E",
        "gold": "#956E22",
        "gold_bright": "#C4973A",
        "gold_flash": "#DFB861",
        "gold_soft": "#ECE0C5",
        "gold_glow": "#D4AE5D",
        "pill_bg": "#F1E8D5",
        "pill_border": "#D6C29C",
        "track": "#EAE2D3",
        "sq_empty": "#EFE8DC",
        "sq_dim": "#E5DAC7",
        # 5 contribution-square intensity levels (0..4)
        "levels": ["#EDE6DA", "#E1CAA0", "#CAA153", "#9F7626", "#644512"],
        "lang_palette": ["#8C661E", "#5C4324", "#C39B4D", "#3B2E22", "#A48B62", "#7C6D58"],
        "status_live": "#276449",
        "status_live_bg": "#E5EFE9",
        "status_preview": "#87621D",
        "status_preview_bg": "#F2E8D3",
    },
    "dark": {
        "bg": "#0F0D0B",
        "bg_alt": "#15120F",
        "surface": "#181511",
        "border": "#2E271E",
        "border_strong": "#463B2B",
        "ink": "#F6F0E6",
        "ink_secondary": "#CCC0AA",
        "ink_muted": "#928573",
        "gold": "#DCB96F",
        "gold_bright": "#F0D696",
        "gold_flash": "#FFF0C2",
        "gold_soft": "#2A2215",
        "gold_glow": "#DFBF75",
        "pill_bg": "#221C13",
        "pill_border": "#483B26",
        "track": "#252019",
        "sq_empty": "#1B1712",
        "sq_dim": "#241E17",
        "levels": ["#221E18", "#504124", "#866B33", "#BD9748", "#EDD084"],
        "lang_palette": ["#E9C97E", "#BA954B", "#8D7038", "#D2C3A6", "#6F5B3D", "#9B8F7A"],
        "status_live": "#79C59A",
        "status_live_bg": "#17271F",
        "status_preview": "#E0C078",
        "status_preview_bg": "#261F13",
    },
}

SECTIONS = [
    ("metrics", "01", "ENGINEERING METRICS", "Square-built telemetry, streaks, and stack mix"),
    ("projects", "02", "FEATURED PROJECTS", "Selected production systems, IoT, and core builds"),
    ("activity", "03", "CONTRIBUTION LANDSCAPE", "52-week animated contribution-square heatmap"),
    ("stack", "04", "TECHNICAL STACK", "Grouped tools from sensor frames to cloud APIs"),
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
        "items": [
            ("Python", 5),
            ("FastAPI", 5),
            ("Flask", 4),
            ("SQLAlchemy", 4),
            ("REST APIs", 5),
            ("JWT Auth", 4),
        ],
    },
    {
        "index": "02",
        "title": "FRONTEND & PWA",
        "icon": "layers",
        "items": [
            ("React 19", 5),
            ("Vite", 4),
            ("Tailwind CSS", 5),
            ("JavaScript", 5),
            ("IndexedDB", 4),
            ("Offline Sync", 4),
        ],
    },
    {
        "index": "03",
        "title": "DATA & DATABASES",
        "icon": "database",
        "items": [
            ("PostgreSQL", 5),
            ("MySQL (3NF)", 5),
            ("SQL Triggers", 4),
            ("Indexing", 4),
            ("NumPy", 4),
            ("Pandas", 4),
        ],
    },
    {
        "index": "04",
        "title": "AI, IOT & SYSTEMS",
        "icon": "chip",
        "items": [
            ("Scikit-Learn", 5),
            ("MobileNetV2", 4),
            ("OpenCV", 4),
            ("RS485 Modbus", 4),
            ("Java Swing", 4),
            ("Git & Linux", 5),
        ],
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
                "weekday": (cur.weekday() + 1) % 7,
            }
        )
        cur += dt.timedelta(days=1)
        idx += 1
    return days


def compute_calendar_stats(days):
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
    longest = run = active_days = peak_count = 0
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
    data.update(
        {
            "calendar_days": days,
            "total_contributions": total_contrib,
            "total_commits": max(1, int(total_contrib * 0.86)),
            "restricted_contributions": 0,
            "current_streak": stats["current_streak"],
            "longest_streak": stats["longest_streak"],
            "active_days": stats["active_days"],
            "peak_count": stats["peak_count"],
            "peak_date": stats["peak_date"],
            "weekday_mon_sun": stats["weekday_mon_sun"],
            "best_weekday": stats["best_weekday"],
            "total_days": stats["total_days"],
            "updated_label": format_updated_stamp(),
            "is_sample": True,
            "data_label": "Preview Data",
            "languages_source": "Core Stack Mix",
        }
    )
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
            contributions(first: 1, orderBy: {field: OCCURRED_AT, direction: DESC}) {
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
            "User-Agent": "AashishSingh0-profile-generator/3.0",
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

    # Strict privacy guard: never expose private repository names, PR titles, or issue titles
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


def render_bitmap_text(text, font_map, x0, y0, sq, gap, rx, t, wave_dur=5.2, col_step=0.09, base_level=3):
    """Render text out of animated contribution squares with a smooth diagonal light wave."""
    parts = []
    pitch = sq + gap
    col_offset = 0
    base_fill = t["levels"][base_level]
    bright_fill = t["levels"][4]
    flash_fill = t["gold_flash"]

    for ch in text:
        if ch == " ":
            col_offset += 2
            continue
        glyph = font_map.get(ch)
        if not glyph:
            continue
        width_cols = len(glyph[0])
        for r, row_bits in enumerate(glyph):
            for c, bit in enumerate(row_bits):
                gx = col_offset + c
                px = x0 + gx * pitch
                py = y0 + r * pitch
                if bit == "1":
                    delay = round((gx * col_step + r * 0.05) % wave_dur, 2)
                    # Always visible at frame 0; wave lights each square sequentially
                    parts.append(
                        f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="{rx}" fill="{base_fill}">'
                        f'<animate attributeName="fill" values="{base_fill};{bright_fill};{flash_fill};{bright_fill};{base_fill}" '
                        f'keyTimes="0;0.14;0.24;0.36;1" dur="{wave_dur}s" begin="{delay}s" repeatCount="indefinite"/>'
                        f"</rect>"
                    )
                else:
                    parts.append(
                        f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="{rx}" fill="{t["sq_dim"]}" opacity="0.55"/>'
                    )
        col_offset += width_cols + 1
    return "".join(parts)


def render_hero(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 316
    uid = f"hero-{theme_name}"

    # Monumental "RAHUL" (29 cols x 7 rows)
    rahul_svg = render_bitmap_text("RAHUL", FONT_5X7, 46, 64, 13.4, 2.5, 2.6, t, wave_dur=5.4, col_step=0.11, base_level=3)
    # Crisp flush "KUMAR MAHATO" (67 cols x 5 rows -> ~459px wide, aligned to RAHUL)
    sub_name_svg = render_bitmap_text("KUMAR MAHATO", FONT_5X5, 46, 186, 5.65, 1.25, 1.2, t, wave_dur=5.4, col_step=0.055, base_level=2)

    # Right 17x17 contribution-square pixel monogram ("RM")
    rng = random.Random(20261223)
    mx0, my0, m_sq, m_gap = 608, 44, 10.6, 2.0
    m_pitch = m_sq + m_gap
    mosaic_parts = []
    for r, row_bits in enumerate(RM_MOSAIC):
        for c, bit in enumerate(row_bits):
            px = mx0 + c * m_pitch
            py = my0 + r * m_pitch
            if bit == "1":
                delay = round(((c + r) * 0.11) % 4.8, 2)
                base_col = t["levels"][3] if (2 <= r <= 12) else t["levels"][2]
                mosaic_parts.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{m_sq}" height="{m_sq}" rx="2.1" fill="{base_col}">'
                    f'<animate attributeName="fill" values="{base_col};{t["levels"][4]};{t["gold_flash"]};{t["levels"][4]};{base_col}" '
                    f'keyTimes="0;0.12;0.22;0.34;1" dur="4.8s" begin="{delay}s" repeatCount="indefinite"/>'
                    f"</rect>"
                )
            else:
                roll = rng.random()
                if roll < 0.18:
                    c_bg = t["levels"][1]
                    delay = round(rng.uniform(0, 4.5), 2)
                    mosaic_parts.append(
                        f'<rect x="{px:.1f}" y="{py:.1f}" width="{m_sq}" height="{m_sq}" rx="2.1" fill="{t["sq_empty"]}" opacity="0.9">'
                        f'<animate attributeName="fill" values="{t["sq_empty"]};{c_bg};{t["sq_empty"]}" dur="4.6s" begin="{delay}s" repeatCount="indefinite"/>'
                        f"</rect>"
                    )
                else:
                    mosaic_parts.append(
                        f'<rect x="{px:.1f}" y="{py:.1f}" width="{m_sq}" height="{m_sq}" rx="2.1" fill="{t["sq_empty"]}" opacity="0.72"/>'
                    )

    # Credential pills aligned cleanly under role line
    badge_items = [
        ("CGPA 9.24", 104),
        ("5+ Projects", 112),
        ("3 Live Apps", 112),
        ("VTU CSE '27", 110),
    ]
    pills_svg = []
    px = 46
    for label, bw in badge_items:
        pills_svg.append(
            f'<rect x="{px}" y="264" width="{bw}" height="28" rx="7" fill="{t["surface"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
            f'<rect x="{px + 9}" y="275" width="6" height="6" rx="1.4" fill="{t["gold"]}"/>'
            f'<text x="{px + bw / 2 + 5:.1f}" y="281.8" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" letter-spacing="0.3" fill="{t["ink"]}">{esc(label)}</text>'
        )
        px += bw + 10

    # Tiny live building-blocks pulse inside eyebrow pill
    eyebrow_squares = []
    for i in range(4):
        d = round(i * 0.35, 2)
        eyebrow_squares.append(
            f'<rect x="{280 + i * 9}" y="34" width="6" height="6" rx="1.4" fill="{t["levels"][2]}">'
            f'<animate attributeName="fill" values="{t["levels"][1]};{t["levels"][4]};{t["levels"][1]}" dur="2.2s" begin="{d}s" repeatCount="indefinite"/>'
            f"</rect>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Rahul Kumar Mahato, Software Engineer, VTU CSE 27, Bangalore">
  <defs>
    <clipPath id="{uid}-clip">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="20"/>
    </clipPath>
    <pattern id="{uid}-sqbg" width="16" height="16" patternUnits="userSpaceOnUse">
      <rect x="1.5" y="1.5" width="13" height="13" rx="2.5" fill="none" stroke="{t["sq_dim"]}" stroke-width="0.7" opacity="0.55"/>
    </pattern>
    <radialGradient id="{uid}-aura" cx="78%" cy="48%" r="42%">
      <stop offset="0%" stop-color="{t["gold_glow"]}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{t["gold_glow"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-sweep" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["gold"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["gold_flash"]}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t["gold"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#{uid}-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{t["bg"]}"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-sqbg)" opacity="0.52"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-aura)"/>
    <line x1="566" y1="26" x2="566" y2="290" stroke="{t["border"]}" stroke-width="1" opacity="0.7"/>
    <rect x="-260" y="{h - 3.5}" width="260" height="3" fill="url(#{uid}-sweep)">
      <animate attributeName="x" values="-260;880" dur="6.8s" repeatCount="indefinite"/>
    </rect>
  </g>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>

  <!-- Eyebrow pill with animated contribution squares -->
  <rect x="46" y="25" width="280" height="24" rx="6" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="57" y="33.5" width="7" height="7" rx="1.6" fill="{t["status_live"]}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/>
  </rect>
  <text x="72" y="40.8" font-family="{FONT_MONO}" font-size="9.6" font-weight="600" letter-spacing="0.9" fill="{t["ink_secondary"]}">OPEN TO SWE &amp; ML  |  @AASHISHSINGH0</text>
  {"".join(eyebrow_squares)}

  <!-- Contribution-square pixel display name -->
  <g aria-hidden="true">
    {rahul_svg}
    {sub_name_svg}
  </g>

  <!-- Subtitle & credential badges -->
  <text x="46" y="248" font-family="{FONT_SANS}" font-size="15.8" font-weight="600" fill="{t["ink_secondary"]}">{esc(data["subtitle"])}</text>
  {"".join(pills_svg)}

  <!-- Right 17x17 contribution-square monogram mosaic -->
  <rect x="594" y="30" width="240" height="240" rx="16" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>
  <g>{"".join(mosaic_parts)}</g>
  <text x="714" y="286" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="600" letter-spacing="1.2" fill="{t["ink_muted"]}">PIXEL MOSAIC  |  EST. 2022</text>
</svg>
'''


def render_section_header(slug, index, title, subtitle, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 44
    sq_pulse = []
    for i in range(5):
        d = round(i * 0.28, 2)
        sq_pulse.append(
            f'<rect x="{258 + i * 10}" y="18" width="7.2" height="7.2" rx="1.6" fill="{t["levels"][2]}">'
            f'<animate attributeName="fill" values="{t["levels"][1]};{t["levels"][4]};{t["levels"][1]}" dur="2.8s" begin="{d}s" repeatCount="indefinite"/>'
            f"</rect>"
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
  <rect x="0" y="12" width="28" height="20" rx="5" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.9"/>
  <text x="14" y="25.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="0.4" fill="{t["gold"]}">{esc(index)}</text>
  <text x="40" y="25.8" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" letter-spacing="1.7" fill="{t["ink"]}">{esc(title)}</text>
  {"".join(sq_pulse)}
  <line x1="316" y1="21.6" x2="546" y2="21.6" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="545" y="19.1" width="5" height="5" rx="1.2" fill="{t["gold"]}"/>
  <text x="{w - 2}" y="25.6" text-anchor="end" font-family="{FONT_SANS}" font-size="11" fill="{t["ink_muted"]}">{esc(subtitle)}</text>
</svg>
'''


def build_square_sparkline(days, x, y, t):
    """12-week stacked contribution-square sparkline (6 rows tall max)."""
    recent = days[-84:] if len(days) >= 84 else days
    buckets = []
    chunk = max(1, math.ceil(len(recent) / 12))
    for i in range(0, len(recent), chunk):
        buckets.append(sum(d["count"] for d in recent[i : i + chunk]))
    buckets = buckets[-12:]
    if len(buckets) < 12:
        buckets = [0] * (12 - len(buckets)) + buckets
    vmax = max(buckets) or 1
    sq, gap = 8.4, 2.6
    pitch = sq + gap
    rows = 6
    parts = []
    for c, val in enumerate(buckets):
        filled = int(round((val / vmax) * rows)) if val > 0 else 0
        for r in range(rows):
            px = x + c * pitch
            py = y + (rows - 1 - r) * pitch
            if r < filled:
                lvl = min(4, 1 + int((r / max(1, rows - 1)) * 3))
                base_col = t["levels"][lvl]
                delay = round(c * 0.14 + r * 0.04, 2)
                parts.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="1.8" fill="{base_col}">'
                    f'<animate attributeName="fill" values="{base_col};{t["levels"][4]};{base_col}" '
                    f'dur="3.8s" begin="{delay}s" repeatCount="indefinite"/>'
                    f"</rect>"
                )
            else:
                parts.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="1.8" fill="{t["sq_empty"]}"/>'
                )
    return "".join(parts)


def render_streak_matrix(x, y, cur_val, lng_val, t):
    """Compact 2x7 contribution-square streak matrix strips."""
    parts = []
    sq, gap = 9.2, 2.8
    pitch = sq + gap
    # Current streak strip (14 squares scaled to longest or 14)
    total_cur_cells = 14
    lit_cur = min(total_cur_cells, cur_val if cur_val <= total_cur_cells else int(round((cur_val / max(1, lng_val)) * total_cur_cells)))
    for i in range(total_cur_cells):
        px = x + i * pitch
        if i < lit_cur:
            lvl = 4 if i == lit_cur - 1 else (3 if i >= lit_cur - 4 else 2)
            base_col = t["levels"][lvl]
            delay = round(i * 0.12, 2)
            parts.append(
                f'<rect x="{px:.1f}" y="{y}" width="{sq}" height="{sq}" rx="2" fill="{base_col}">'
                f'<animate attributeName="fill" values="{base_col};{t["gold_flash"]};{base_col}" dur="3.4s" begin="{delay}s" repeatCount="indefinite"/>'
                f"</rect>"
            )
        else:
            parts.append(f'<rect x="{px:.1f}" y="{y}" width="{sq}" height="{sq}" rx="2" fill="{t["sq_empty"]}"/>')
    return "".join(parts)


def render_bento(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 420
    is_sample = bool(data.get("is_sample"))
    status_color = t["status_preview"] if is_sample else t["status_live"]
    status_bg = t["status_preview_bg"] if is_sample else t["status_live_bg"]
    status_text = esc(data.get("data_label", "Live Sync").upper())

    total_contrib = int(data["total_contributions"])
    total_commits = int(data["total_commits"])
    restricted = int(data.get("restricted_contributions") or 0)
    if restricted > 0 and total_commits > 0:
        commit_sub = f"Public: {total_commits:,}  |  Private: {restricted:,}"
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

    spark_svg = build_square_sparkline(data.get("calendar_days", []), 218, 86, t)
    streak_strip = render_streak_matrix(400, 138, cur_streak, lng_streak, t)

    # Mini 4x10 activity density square grid inside Activity Rhythm tile
    rng = random.Random(202607)
    rhythm_squares = []
    density_lit = max(3, int(round((active_days / total_days) * 40)))
    for i in range(40):
        c = i % 10
        r = i // 10
        rx_p = 636 + c * 9.8
        ry_p = 140 + r * 4.4
        # Distribute lit squares nicely
        if rng.random() < (density_lit / 40.0):
            lvl = rng.choice([2, 3, 4])
            rhythm_squares.append(f'<rect x="{rx_p:.1f}" y="{ry_p:.1f}" width="7.4" height="3.2" rx="0.9" fill="{t["levels"][lvl]}"/>')
        else:
            rhythm_squares.append(f'<rect x="{rx_p:.1f}" y="{ry_p:.1f}" width="7.4" height="3.2" rx="0.9" fill="{t["sq_empty"]}"/>')

    # Discrete 39-square waffle Language Mix bar (contribution-square style!)
    langs = (data.get("languages") or FALLBACK_LANGUAGES)[:6]
    total_pct = sum(float(l["percent"]) for l in langs) or 100.0
    total_cells = 39
    alloc = []
    for idx, lang in enumerate(langs):
        exact = (float(lang["percent"]) / total_pct) * total_cells
        alloc.append((idx, max(1, int(round(exact)))))
    # Adjust total cells to match 39 precisely
    diff = total_cells - sum(v for _, v in alloc)
    if diff != 0 and alloc:
        alloc[0] = (alloc[0][0], max(1, alloc[0][1] + diff))
    waffle_cells = []
    ci = 0
    for idx, count_c in alloc:
        color = t["lang_palette"][idx % len(t["lang_palette"])]
        for _ in range(count_c):
            if ci >= total_cells:
                break
            wx = 44 + ci * 11.2
            delay = round(ci * 0.06, 2)
            waffle_cells.append(
                f'<rect x="{wx:.1f}" y="218" width="9" height="14" rx="2.2" fill="{color}">'
                f'<animate attributeName="opacity" values="0.88;1;0.88" dur="3.6s" begin="{delay}s" repeatCount="indefinite"/>'
                f"</rect>"
            )
            ci += 1

    legend_svg = []
    for idx, lang in enumerate(langs):
        col = idx % 3
        row = idx // 3
        lx = 44 + col * 149
        ly = 256 + row * 22
        color = t["lang_palette"][idx % len(t["lang_palette"])]
        name = sanitize_text(lang["name"], 13)
        pct = f"{float(lang['percent']):.1f}%"
        legend_svg.append(
            f'<g>'
            f'<rect x="{lx}" y="{ly - 8}" width="8.5" height="8.5" rx="2" fill="{color}"/>'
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
        sy = 222 + row * 40
        snap_svg.append(
            f'<g>'
            f'<text x="{sx}" y="{sy}" font-family="{FONT_MONO}" font-size="9" letter-spacing="0.8" fill="{t["ink_muted"]}">{esc(item["label"].upper())}</text>'
            f'<text x="{sx}" y="{sy + 18}" font-family="{FONT_SERIF}" font-size="16" font-weight="700" fill="{t["ink"]}">{esc(item["value"])}</text>'
            f"</g>"
        )

    activity = data.get("recent_activity") or []
    act_svg = []
    if len(activity) > 1:
        act_svg.append(
            f'<line x1="106" y1="336" x2="106" y2="{336 + (min(3, len(activity)) - 1) * 23}" stroke="{t["border_strong"]}" stroke-width="1" opacity="0.7"/>'
        )
    for idx, item in enumerate(activity[:3]):
        ry = 340 + idx * 23
        date_txt = sanitize_text(item.get("date", ""), 10)
        kind_txt = sanitize_text(item.get("kind", "EVENT"), 8).upper()
        body_txt = sanitize_text(item.get("text", ""), 74)
        sq_fill = t["levels"][4] if idx == 0 else t["levels"][2]
        act_svg.append(
            f'<g>'
            f'<text x="94" y="{ry}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.8" fill="{t["ink_muted"]}">{esc(date_txt)}</text>'
            f'<rect x="102" y="{ry - 8}" width="8" height="8" rx="1.8" fill="{sq_fill}"/>'
            f'<rect x="120" y="{ry - 10.5}" width="60" height="14.5" rx="4" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.8"/>'
            f'<text x="150" y="{ry - 0.3}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.4" font-weight="700" letter-spacing="0.45" fill="{t["gold"]}">{esc(kind_txt)}</text>'
            f'<text x="194" y="{ry}" font-family="{FONT_SANS}" font-size="11.6" fill="{t["ink_secondary"]}">{esc(body_txt)}</text>'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub engineering metrics, streaks, activity cadence, and recent activity">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>

  <text x="26" y="31" font-family="{FONT_MONO}" font-size="10" font-weight="600" letter-spacing="1.2" fill="{t["ink_muted"]}">UPDATED  {esc(data.get("updated_label", "").upper())}</text>
  <text x="220" y="31" font-family="{FONT_MONO}" font-size="9.4" letter-spacing="0.6" fill="{t["gold"]}">PRIVATE REPO NAMES HIDDEN</text>

  <rect x="742" y="15" width="114" height="22" rx="6" fill="{status_bg}" stroke="{status_color}" stroke-width="0.85"/>
  <rect x="753" y="22.5" width="7" height="7" rx="1.6" fill="{status_color}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.5s" repeatCount="indefinite"/>
  </rect>
  <text x="767" y="29.5" font-family="{FONT_MONO}" font-size="9.1" font-weight="700" letter-spacing="0.75" fill="{status_color}">{status_text}</text>

  <!-- Row 1 Tile A: Contributions + Stacked Square Sparkline -->
  <rect x="24" y="48" width="344" height="122" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="44" y="72" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="1.05" fill="{t["ink_muted"]}">CONTRIBUTIONS (1Y)</text>
  <text x="348" y="72" text-anchor="end" font-family="{FONT_MONO}" font-size="8.6" font-weight="600" letter-spacing="0.6" fill="{t["gold"]}">12W BLOCKS</text>
  <text x="44" y="122" font-family="{FONT_SERIF}" font-size="42" font-weight="700" fill="{t["ink"]}">{total_contrib:,}</text>
  <text x="44" y="150" font-family="{FONT_SANS}" font-size="11.2" fill="{t["ink_secondary"]}">{esc(commit_sub)}</text>
  <g>{spark_svg}</g>

  <!-- Row 1 Tile B: Coding Streak Matrix -->
  <rect x="380" y="48" width="224" height="122" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="400" y="72" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="1.05" fill="{t["ink_muted"]}">CODING STREAK (DAYS)</text>
  <text x="400" y="112" font-family="{FONT_SERIF}" font-size="34" font-weight="700" fill="{t["ink"]}">{cur_streak}</text>
  <text x="400" y="128" font-family="{FONT_MONO}" font-size="8.6" font-weight="600" fill="{t["ink_muted"]}">CURRENT</text>
  <line x1="490" y1="84" x2="490" y2="128" stroke="{t["border"]}" stroke-width="1"/>
  <text x="506" y="112" font-family="{FONT_SERIF}" font-size="34" font-weight="700" fill="{t["gold"]}">{lng_streak}</text>
  <text x="506" y="128" font-family="{FONT_MONO}" font-size="8.6" font-weight="600" fill="{t["ink_muted"]}">LONGEST</text>
  <g>{streak_strip}</g>
  <text x="400" y="160" font-family="{FONT_MONO}" font-size="8.1" fill="{t["ink_muted"]}">Active streak blocks</text>

  <!-- Row 1 Tile C: Activity Rhythm -->
  <rect x="616" y="48" width="240" height="122" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="636" y="72" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="1.05" fill="{t["ink_muted"]}">ACTIVITY RHYTHM</text>
  <text x="636" y="112" font-family="{FONT_SERIF}" font-size="34" font-weight="700" fill="{t["ink"]}">{active_days}</text>
  <text x="636" y="128" font-family="{FONT_SANS}" font-size="10.4" fill="{t["ink_secondary"]}">Active ({active_pct}%)</text>
  <line x1="738" y1="84" x2="738" y2="128" stroke="{t["border"]}" stroke-width="1"/>
  <text x="754" y="112" font-family="{FONT_SERIF}" font-size="34" font-weight="700" fill="{t["gold"]}">{peak_count}</text>
  <text x="754" y="128" font-family="{FONT_SANS}" font-size="10.4" fill="{t["ink_secondary"]}">Peak ({esc(peak_date)})</text>
  <g>{"".join(rhythm_squares)}</g>
  <text x="836" y="159" text-anchor="end" font-family="{FONT_MONO}" font-size="8.2" fill="{t["ink_muted"]}">Best: {esc(data.get("best_weekday", "Monday")[:3].upper())}</text>

  <!-- Row 2 Tile D: Contribution-Square Waffle Language Bar -->
  <rect x="24" y="182" width="478" height="110" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="44" y="204" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="1.05" fill="{t["ink_muted"]}">LANGUAGE MIX</text>
  <text x="482" y="204" text-anchor="end" font-family="{FONT_MONO}" font-size="8.8" font-weight="600" letter-spacing="0.6" fill="{t["gold"]}">{esc(data.get("languages_source", "Core Stack Mix").upper())}</text>
  <g>{"".join(waffle_cells)}</g>
  {"".join(legend_svg)}

  <!-- Row 2 Tile E: Profile Snapshot -->
  <rect x="514" y="182" width="342" height="110" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="534" y="204" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="1.05" fill="{t["ink_muted"]}">PROFILE SNAPSHOT</text>
  <line x1="674" y1="218" x2="674" y2="274" stroke="{t["border"]}" stroke-width="0.9" opacity="0.7"/>
  {"".join(snap_svg)}

  <!-- Row 3: Square-Node Activity Feed -->
  <rect x="24" y="304" width="832" height="96" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="44" y="322" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" letter-spacing="1.2" fill="{t["gold"]}">RECENT ACTIVITY</text>
  <text x="836" y="322" text-anchor="end" font-family="{FONT_MONO}" font-size="8.4" letter-spacing="0.5" fill="{t["ink_muted"]}">AUTO-UPDATED  |  ANONYMIZED PRIVATE COUNTS</text>
  {"".join(act_svg)}
</svg>
'''


def render_pixel_glyph(kind, t):
    """6x6 pixel contribution-square domain icons for Featured Project cards."""
    grids = {
        "geofence": [
            "011110",
            "100001",
            "101101",
            "101101",
            "100001",
            "011110",
        ],
        "sensor": [
            "000100",
            "001100",
            "111011",
            "001010",
            "000110",
            "111111",
        ],
        "schema": [
            "110011",
            "110011",
            "011110",
            "001100",
            "011110",
            "011110",
        ],
        "mvc": [
            "111111",
            "100001",
            "000000",
            "110111",
            "110101",
            "110111",
        ],
    }
    grid = grids.get(kind, grids["geofence"])
    parts = []
    sq, gap = 9.0, 2.2
    pitch = sq + gap
    x0, y0 = 338, 55
    for r, row in enumerate(grid):
        for c, bit in enumerate(row):
            px = x0 + c * pitch
            py = y0 + r * pitch
            if bit == "1":
                delay = round((r + c) * 0.22, 2)
                base_col = t["levels"][3] if (kind != "geofence" or (r in (2, 3) and c in (2, 3))) else t["levels"][2]
                parts.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2" fill="{base_col}">'
                    f'<animate attributeName="fill" values="{base_col};{t["levels"][4]};{base_col}" dur="3.6s" begin="{delay}s" repeatCount="indefinite"/>'
                    f"</rect>"
                )
            else:
                parts.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2" fill="{t["sq_empty"]}"/>')
    return "".join(parts)


def render_project_card(proj, theme_name):
    t = THEMES[theme_name]
    w, h = 432, 214
    uid = f"proj-{proj['slug']}-{theme_name}"
    pills = []
    px = 24
    for tag in proj["tags"]:
        pw = max(62, len(tag) * 7.2 + 20)
        pills.append(
            f'<rect x="{px:.1f}" y="168" width="{pw:.1f}" height="24" rx="6" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.9"/>'
            f'<text x="{px + pw / 2:.1f}" y="183.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{t["ink_secondary"]}">{esc(tag)}</text>'
        )
        px += pw + 7

    status_w = max(72, len(proj["status"]) * 6.8 + 18)
    status_x = w - 24 - status_w

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(proj["title"])} project card">
  <defs>
    <clipPath id="{uid}-clip">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16"/>
    </clipPath>
    <radialGradient id="{uid}-wash" cx="92%" cy="18%" r="55%">
      <stop offset="0%" stop-color="{t["gold_glow"]}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t["gold_glow"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g clip-path="url(#{uid}-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{t["bg"]}"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-wash)"/>
    <rect x="24" y="0" width="56" height="3" rx="1.5" fill="{t["gold"]}"/>
  </g>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>

  <text x="24" y="34" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="1.05" fill="{t["gold"]}">{esc(proj["index"])}  |  {esc(proj["category"])}</text>
  <rect x="{status_x:.1f}" y="18" width="{status_w:.1f}" height="21" rx="6" fill="{t["surface"]}" stroke="{t["gold"]}" stroke-width="0.9"/>
  <text x="{status_x + status_w / 2:.1f}" y="31.6" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="0.75" fill="{t["gold"]}">{esc(proj["status"])}</text>

  <text x="24" y="72" font-family="{FONT_SERIF}" font-size="22.5" font-weight="700" fill="{t["ink"]}">{esc(proj["title"])}</text>
  <text x="24" y="96" font-family="{FONT_SANS}" font-size="11.8" fill="{t["ink_secondary"]}">{esc(proj["desc_lines"][0])}</text>
  <text x="24" y="114" font-family="{FONT_SANS}" font-size="11.8" fill="{t["ink_secondary"]}">{esc(proj["desc_lines"][1])}</text>

  <g>{render_pixel_glyph(proj["kind"], t)}</g>

  <line x1="24" y1="134" x2="{w - 24}" y2="134" stroke="{t["border"]}" stroke-width="0.9"/>
  <text x="24" y="154" font-family="{FONT_MONO}" font-size="10.1" font-weight="600" letter-spacing="0.3" fill="{t["gold"]}">{esc(proj["metric"])}</text>

  {"".join(pills)}
  <text x="{w - 24}" y="183.5" text-anchor="end" font-family="{FONT_MONO}" font-size="9.3" font-weight="600" letter-spacing="0.4" fill="{t["ink_muted"]}">Case Study</text>
</svg>
'''


def render_contrib_matrix(data, theme_name):
    """Signature animated 52-week contribution-square heatmap with wave sheen & pixel weekday strip."""
    t = THEMES[theme_name]
    w, h = 880, 314
    days = sorted(data.get("calendar_days") or [], key=lambda d: d["date"])
    if not days:
        days = build_sample_calendar(dt.date.today())

    first_date = dt.date.fromisoformat(days[0]["date"])
    grid_start = first_date - dt.timedelta(days=(first_date.weekday() + 1) % 7)
    cell_map = {}
    max_week = max_count = active_days = 0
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

    # Grid geometry: fills card horizontally with symmetric left/right breathing room
    x0, y0 = 58, 102
    sq, gap = 12.0, 2.6
    pitch = sq + gap

    # Weekday labels on left edge
    day_labels = []
    for r, lbl in ((1, "MON"), (3, "WED"), (5, "FRI")):
        day_labels.append(
            f'<text x="50" y="{y0 + r * pitch + 9.2:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="8.4" font-weight="600" fill="{t["ink_muted"]}">{lbl}</text>'
        )

    month_labels = []
    seen_months = set()
    last_lx = -999.0
    cells = []
    for c in range(visible_weeks):
        wk_idx = start_wk + c
        top_entry = cell_map.get((wk_idx, 0))
        if top_entry and top_entry[1]:
            dt_obj = top_entry[1]
            key = (dt_obj.year, dt_obj.month)
            lx = x0 + c * pitch
            if key not in seen_months and dt_obj.day <= 10 and (lx - last_lx) >= 34:
                seen_months.add(key)
                month_labels.append(
                    f'<text x="{lx:.1f}" y="{y0 - 9}" font-family="{FONT_MONO}" font-size="8.6" font-weight="600" fill="{t["ink_muted"]}">{esc(dt_obj.strftime("%b").upper())}</text>'
                )
                last_lx = lx

        for r in range(7):
            entry = cell_map.get((wk_idx, r))
            if entry is None:
                continue
            cnt, _ = entry
            lvl = level_for(cnt)
            px = x0 + c * pitch
            py = y0 + r * pitch
            color = t["levels"][lvl]
            if lvl >= 3:
                # Subtle living shimmer across active peak contribution squares
                delay = round((c * 0.12 + r * 0.08) % 6.0, 2)
                cells.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2.5" fill="{color}">'
                    f'<animate attributeName="fill" values="{color};{t["levels"][4]};{t["gold_flash"] if lvl == 4 else t["levels"][4]};{color}" '
                    f'keyTimes="0;0.14;0.24;1" dur="6.2s" begin="{delay}s" repeatCount="indefinite"/>'
                    f"</rect>"
                )
            elif lvl in (1, 2):
                cells.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2.5" fill="{color}"/>')
            else:
                cells.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2.5" fill="{color}" opacity="0.88"/>')

    # Bottom stacked-square weekday distribution strip
    wd_max = max(weekday_mon_sun) or 1
    best_wd_idx = max(range(7), key=lambda i: weekday_mon_sun[i])
    wd_svg = []
    for i, label in enumerate(WEEKDAY_DISPLAY):
        val = weekday_mon_sun[i]
        lit = max(1, int(round((val / wd_max) * 4))) if val > 0 else 0
        bx = 44 + i * 40
        for row_i in range(4):
            by = 264 - row_i * 6.5
            fill = (
                (t["levels"][4] if i == best_wd_idx else t["levels"][min(3, row_i + 1)])
                if row_i < lit
                else t["sq_empty"]
            )
            wd_svg.append(f'<rect x="{bx}" y="{by:.1f}" width="22" height="4.8" rx="1.2" fill="{fill}"/>')
        wd_svg.append(
            f'<text x="{bx + 11}" y="282" text-anchor="middle" font-family="{FONT_MONO}" font-size="7.8" font-weight="600" fill="{t["ink_muted"]}">{label}</text>'
        )

    swatches = []
    sx = 736
    for lvl in range(5):
        swatches.append(f'<rect x="{sx}" y="27" width="12" height="12" rx="2.6" fill="{t["levels"][lvl]}"/>')
        sx += 16

    total_contrib = int(data["total_contributions"])
    avg_active = total_contrib / max(1, active_days)
    start_lbl = dt.date.fromisoformat(days[0]["date"]).strftime("%b %Y")
    end_lbl = dt.date.fromisoformat(days[-1]["date"]).strftime("%b %Y")
    peak_note = f"Peak day: {max_count} ({peak_date})" if peak_date else "Peak day: 0"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Animated 52-week contribution-square heatmap showing {total_contrib} contributions">
  <defs>
    <clipPath id="cm-clip-{theme_name}">
      <rect x="{x0}" y="{y0}" width="{visible_weeks * pitch:.1f}" height="{7 * pitch:.1f}" rx="4"/>
    </clipPath>
    <linearGradient id="cm-wave-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["gold_flash"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["gold_flash"]}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{t["gold_flash"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>

  <text x="28" y="34" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" letter-spacing="1.2" fill="{t["ink_muted"]}">{esc(start_lbl.upper())} TO {esc(end_lbl.upper())}</text>
  <text x="28" y="64" font-family="{FONT_SERIF}" font-size="25" font-weight="700" fill="{t["ink"]}">{total_contrib:,} contributions</text>
  <text x="266" y="63" font-family="{FONT_SANS}" font-size="12" fill="{t["ink_muted"]}">Square-by-square activity map</text>

  <text x="728" y="37" text-anchor="end" font-family="{FONT_MONO}" font-size="9" fill="{t["ink_muted"]}">LESS</text>
  {"".join(swatches)}
  <text x="822" y="37" font-family="{FONT_MONO}" font-size="9" fill="{t["ink_muted"]}">MORE</text>

  <rect x="656" y="48" width="196" height="22" rx="6" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="0.9"/>
  <text x="754" y="62.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.3" font-weight="600" fill="{t["gold"]}">{esc(peak_note)}</text>

  <!-- 52-week contribution-square heatmap -->
  <rect x="24" y="80" width="832" height="140" rx="12" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="0.9"/>
  <g>{"".join(month_labels)}</g>
  <g>{"".join(day_labels)}</g>
  <g>{"".join(cells)}</g>
  <g clip-path="url(#cm-clip-{theme_name})">
    <rect x="-120" y="{y0}" width="120" height="{7 * pitch:.1f}" fill="url(#cm-wave-{theme_name})">
      <animate attributeName="x" values="-120;880" dur="7.5s" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- Bottom pixel weekday strip & summary -->
  <rect x="24" y="232" width="832" height="60" rx="12" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="0.9"/>
  <g>{"".join(wd_svg)}</g>
  <line x1="340" y1="244" x2="340" y2="280" stroke="{t["border"]}" stroke-width="0.9"/>

  <text x="368" y="256" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="0.8" fill="{t["ink_muted"]}">ACTIVE DAYS</text>
  <text x="368" y="276" font-family="{FONT_SERIF}" font-size="17" font-weight="700" fill="{t["ink"]}">{active_days}</text>

  <text x="498" y="256" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="0.8" fill="{t["ink_muted"]}">AVG / ACTIVE DAY</text>
  <text x="498" y="276" font-family="{FONT_SERIF}" font-size="17" font-weight="700" fill="{t["ink"]}">{avg_active:.1f}</text>

  <text x="650" y="256" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="0.8" fill="{t["ink_muted"]}">PEAK WEEKDAY</text>
  <text x="650" y="276" font-family="{FONT_SERIF}" font-size="17" font-weight="700" fill="{t["gold"]}">{esc(WEEKDAY_FULL[best_wd_idx])}</text>

  <text x="836" y="266" text-anchor="end" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="0.8" fill="{t["gold"]}">{esc(data.get("data_label", "Live Sync").upper())}</text>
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
    w, h = 880, 272
    cols_svg = []
    col_w = 199
    gutter = 12
    for idx, grp in enumerate(STACK_GROUPS):
        cx = 24 + idx * (col_w + gutter)
        items_svg = []
        for r_idx, (item, dots) in enumerate(grp["items"]):
            iy = 88 + r_idx * 22.5
            meter = []
            for di in range(5):
                mx = cx + col_w - 50 + di * 7.2
                mcol = t["levels"][3 if di < dots else 0]
                meter.append(f'<rect x="{mx:.1f}" y="{iy - 6.8}" width="5.2" height="5.2" rx="1.2" fill="{mcol}"/>')
            items_svg.append(
                f'<rect x="{cx + 12}" y="{iy - 12.8}" width="{col_w - 24}" height="18.8" rx="5" fill="{t["bg_alt"]}" stroke="{t["border"]}" stroke-width="0.65"/>'
                f'<text x="{cx + 21}" y="{iy}" font-family="{FONT_SANS}" font-size="10.6" font-weight="500" fill="{t["ink_secondary"]}">{esc(item)}</text>'
                f'{"".join(meter)}'
            )
        cols_svg.append(
            f'<g>'
            f'<rect x="{cx}" y="22" width="{col_w}" height="202" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>'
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
  <text x="{w / 2:.1f}" y="250" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.1" letter-spacing="1.05" fill="{t["ink_muted"]}">DELIVERY PIPELINE:   HARDWARE FRAME   .   REST API LAYER   .   OFFLINE CLIENT   .   PRODUCTION CLOUD</text>
</svg>
'''


def render_footer(theme_name):
    t = THEMES[theme_name]
    w, h = 880, 56
    sq = []
    for i in range(3):
        d = round(i * 0.4, 2)
        sq.append(
            f'<rect x="{26 + i * 9}" y="24" width="6.5" height="6.5" rx="1.4" fill="{t["levels"][min(4, i + 2)]}">'
            f'<animate attributeName="fill" values="{t["levels"][2]};{t["levels"][4]};{t["levels"][2]}" dur="3s" begin="{d}s" repeatCount="indefinite"/>'
            f"</rect>"
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Footer divider for Rahul Kumar Mahato">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  {"".join(sq)}
  <text x="62" y="32" font-family="{FONT_SERIF}" font-size="14" font-weight="700" fill="{t["ink"]}">Rahul Kumar Mahato</text>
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
    parser = argparse.ArgumentParser(description="Generate dual-theme contribution-square GitHub profile SVGs.")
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
        written.append(write_asset(f"contrib-3d-{theme}.svg", render_contrib_matrix(data, theme)))
        written.append(write_asset(f"stack-{theme}.svg", render_stack(theme)))
        written.append(write_asset(f"footer-{theme}.svg", render_footer(theme)))

    mode = "PREVIEW (sample data)" if data.get("is_sample") else "LIVE (GitHub GraphQL)"
    print(f"Generated {len(written)} SVGs in {ASSETS_DIR} using {mode}.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"::error::{exc}", file=sys.stderr)
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
