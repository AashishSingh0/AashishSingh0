#!/usr/bin/env python3
"""
Generate large-scale, bold, dual-theme (Light / Dark) contribution-square SVGs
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

FONT_5X7 = {
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
}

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
        "ink": "#1D150E",
        "ink_secondary": "#504133",
        "ink_muted": "#7A6A57",
        "gold": "#926A1F",
        "gold_bright": "#C49536",
        "gold_flash": "#E2BB62",
        "gold_soft": "#ECE0C5",
        "gold_glow": "#D4AE5D",
        "pill_bg": "#F1E8D5",
        "pill_border": "#D4BE96",
        "sq_empty": "#EFE8DC",
        "sq_dim": "#E5DAC7",
        "levels": ["#ECE5D8", "#DFC698", "#C89E4F", "#9D7323", "#60410F"],
        "lang_palette": ["#8C661E", "#5C4324", "#C39B4D", "#3B2E22", "#A48B62", "#7C6D58"],
        "status_live": "#226044",
        "status_live_bg": "#E4EFE9",
        "status_preview": "#87621D",
        "status_preview_bg": "#F2E8D3",
    },
    "dark": {
        "bg": "#0F0D0B",
        "bg_alt": "#161310",
        "surface": "#191511",
        "border": "#302920",
        "border_strong": "#493D2D",
        "ink": "#F8F2E8",
        "ink_secondary": "#D0C4AE",
        "ink_muted": "#998C78",
        "gold": "#DDBB70",
        "gold_bright": "#F2D898",
        "gold_flash": "#FFF2C7",
        "gold_soft": "#2A2215",
        "gold_glow": "#DFBF75",
        "pill_bg": "#231D13",
        "pill_border": "#4D3F29",
        "sq_empty": "#1D1913",
        "sq_dim": "#262018",
        "levels": ["#231E18", "#554425", "#8B6F35", "#C29B4A", "#F0D387"],
        "lang_palette": ["#ECCA80", "#BC964B", "#8D7038", "#D4C5A8", "#715D40", "#9E927C"],
        "status_live": "#79C99C",
        "status_live_bg": "#17291F",
        "status_preview": "#E0C078",
        "status_preview_bg": "#261F13",
    },
}

SECTIONS = [
    ("metrics", "01", "ENGINEERING METRICS", "Telemetry, streaks & stack mix"),
    ("projects", "02", "FEATURED PROJECTS", "Live systems, IoT & core builds"),
    ("activity", "03", "CONTRIBUTION LANDSCAPE", "52-week animated heatmap"),
    ("stack", "04", "TECHNICAL STACK", "Sensor frames to cloud APIs"),
]

PROJECTS = [
    {
        "slug": "hajri",
        "index": "01",
        "category": "FULL-STACK & PWA",
        "status": "LIVE APP",
        "title": "Hajri",
        "desc_lines": [
            "Multi-tenant attendance and",
            "payroll PWA with GPS geofence.",
        ],
        "metric": "300m Fence  |  0% Offline Loss",
        "tags": ["FastAPI", "React 19", "Postgres"],
        "kind": "geofence",
    },
    {
        "slug": "soilcortex",
        "index": "02",
        "category": "IOT & ML",
        "status": "LIVE + IOT",
        "title": "SoilCortex",
        "desc_lines": [
            "RS485 Modbus soil telemetry,",
            "crop ML & 8-language voice AI.",
        ],
        "metric": "99.5% RF Acc  |  8 Languages",
        "tags": ["Python", "Scikit-Learn", "OpenCV"],
        "kind": "sensor",
    },
    {
        "slug": "library",
        "index": "03",
        "category": "DATABASE",
        "status": "MYSQL 3NF",
        "title": "Library System",
        "desc_lines": [
            "Normalized 3NF RDBMS with",
            "triggers, fines & ACID audits.",
        ],
        "metric": "3NF Schema  |  ACID Triggers",
        "tags": ["MySQL", "Triggers", "Indexing"],
        "kind": "schema",
    },
    {
        "slug": "elearning",
        "index": "04",
        "category": "SYSTEMS",
        "status": "JAVA MVC",
        "title": "E-Learning App",
        "desc_lines": [
            "Multi-threaded MVC desktop",
            "platform with timed quizzes.",
        ],
        "metric": "MVC Pattern  |  Thread-Safe I/O",
        "tags": ["Java", "Swing GUI", "Threads"],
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
            ("Tailwind", 5),
            ("JavaScript", 5),
            ("IndexedDB", 4),
            ("Offline Sync", 4),
        ],
    },
    {
        "index": "03",
        "title": "DATA & STORAGE",
        "icon": "database",
        "items": [
            ("PostgreSQL", 5),
            ("MySQL 3NF", 5),
            ("Triggers", 4),
            ("Indexing", 4),
            ("NumPy", 4),
            ("Pandas", 4),
        ],
    },
    {
        "index": "04",
        "title": "AI, IOT & SYS",
        "icon": "chip",
        "items": [
            ("Scikit-Learn", 5),
            ("MobileNetV2", 4),
            ("OpenCV", 4),
            ("RS485", 4),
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


def sanitize_text(text, max_len=64):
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
        days.append({"date": cur.isoformat(), "count": count, "weekday": (cur.weekday() + 1) % 7})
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
            "weekday_mon_sun": [0] * 7,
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
            "User-Agent": "AashishSingh0-profile-generator/4.0",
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
        languages = [{"name": name, "percent": round((size / total_b) * 100.0, 1)} for name, size in sorted_langs]
        if len(lang_bytes) > 5:
            shown = sum(item["percent"] for item in languages)
            other_pct = round(max(0.0, 100.0 - shown), 1)
            if other_pct >= 1.0:
                languages.append({"name": "Other", "percent": other_pct})
        languages_source = "GitHub Public"
    else:
        languages = FALLBACK_LANGUAGES
        languages_source = "Core Stack Mix"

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
                events.append((occurred, {"date": format_short_date(occurred), "kind": "COMMIT", "text": "Contributed commits to a private repository"}))
        else:
            rname = sanitize_text(repo.get("name") or "profile repository", 28)
            noun = "push" if count == 1 else "pushes"
            events.append((occurred, {"date": format_short_date(occurred), "kind": "COMMIT", "text": f"Updated {rname} ({count} {noun})"}))

    for node in (contrib.get("pullRequestContributions") or {}).get("nodes") or []:
        pr = node.get("pullRequest") or {}
        repo = pr.get("repository") or {}
        occurred = node.get("occurredAt", "")
        if not occurred:
            continue
        if repo.get("isPrivate") is not False:
            text = "Opened a pull request in a private repository"
        else:
            text = f"Opened a PR in {sanitize_text(repo.get('name') or 'repo', 28)}"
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
            text = f"Updated an issue in {sanitize_text(repo.get('name') or 'repo', 28)}"
        events.append((occurred, {"date": format_short_date(occurred), "kind": "ISSUE", "text": text}))

    events.sort(key=lambda pair: pair[0], reverse=True)
    recent_activity = [item for _, item in events[:3]]

    day_noun = "day" if stats["active_days"] == 1 else "days"
    derived = []
    if restricted_count > 0:
        derived.append({"date": "1Y LOG", "kind": "PRIVATE", "text": f"{restricted_count:,} private contributions counted safely"})
    if stats["peak_count"] > 0:
        derived.append({"date": (stats["peak_date"] or "PEAK").upper(), "kind": "PEAK", "text": f"Peak output day hit {stats['peak_count']} contributions"})
    derived.append({"date": "RHYTHM", "kind": "CADENCE", "text": f"Top day: {stats['best_weekday']} ({stats['active_days']} active {day_noun})"})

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
            {"label": "PORTFOLIO", "value": "5+ Projects"},
            {"label": "PRODUCTION", "value": "3 Live Apps"},
            {"label": "HONORS", "value": "2x Elite NPTEL"},
        ],
        "calendar_days": days,
        "updated_label": format_updated_stamp(),
    }


def render_bitmap_text(text, font_map, x0, y0, sq, gap, rx, t, wave_dur=5.2, col_step=0.09, base_level=3):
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
                    parts.append(
                        f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="{rx}" fill="{base_fill}">'
                        f'<animate attributeName="fill" values="{base_fill};{bright_fill};{flash_fill};{bright_fill};{base_fill}" '
                        f'keyTimes="0;0.14;0.24;0.36;1" dur="{wave_dur}s" begin="{delay}s" repeatCount="indefinite"/>'
                        f"</rect>"
                    )
                else:
                    parts.append(
                        f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="{rx}" fill="{t["sq_dim"]}" opacity="0.52"/>'
                    )
        col_offset += width_cols + 1
    return "".join(parts)


def render_hero(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 376
    uid = f"hero-{theme_name}"

    # Monumental "RAHUL": 29 cols x 18.4 = 530.8px wide x 126px tall
    rahul_svg = render_bitmap_text("RAHUL", FONT_5X7, 36, 70, 15.6, 2.8, 3.0, t, wave_dur=5.4, col_step=0.11, base_level=3)
    # Flush "KUMAR MAHATO": 67 cols x 7.92 = 529.2px wide x 38.2px tall
    sub_name_svg = render_bitmap_text("KUMAR MAHATO", FONT_5X5, 36, 210, 6.5, 1.42, 1.4, t, wave_dur=5.4, col_step=0.055, base_level=2)

    # Large right-side 17x17 contribution-square "RM" mosaic (225.8px inside 250px frame)
    rng = random.Random(20261223)
    mx0, my0, m_sq, m_gap = 618, 66, 11.4, 2.0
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
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{m_sq}" height="{m_sq}" rx="2.3" fill="{base_col}">'
                    f'<animate attributeName="fill" values="{base_col};{t["levels"][4]};{t["gold_flash"]};{t["levels"][4]};{base_col}" '
                    f'keyTimes="0;0.12;0.22;0.34;1" dur="4.8s" begin="{delay}s" repeatCount="indefinite"/>'
                    f"</rect>"
                )
            else:
                if rng.random() < 0.18:
                    c_bg = t["levels"][1]
                    delay = round(rng.uniform(0, 4.5), 2)
                    mosaic_parts.append(
                        f'<rect x="{px:.1f}" y="{py:.1f}" width="{m_sq}" height="{m_sq}" rx="2.3" fill="{t["sq_empty"]}" opacity="0.9">'
                        f'<animate attributeName="fill" values="{t["sq_empty"]};{c_bg};{t["sq_empty"]}" dur="4.6s" begin="{delay}s" repeatCount="indefinite"/>'
                        f"</rect>"
                    )
                else:
                    mosaic_parts.append(
                        f'<rect x="{px:.1f}" y="{py:.1f}" width="{m_sq}" height="{m_sq}" rx="2.3" fill="{t["sq_empty"]}" opacity="0.72"/>'
                    )

    # Big bold credential badges aligned flush across left width
    badge_items = [
        ("CGPA 9.24", 122),
        ("5+ Projects", 130),
        ("3 Live Apps", 130),
        ("VTU CSE '27", 124),
    ]
    pills_svg = []
    px = 36
    for label, bw in badge_items:
        pills_svg.append(
            f'<rect x="{px}" y="306" width="{bw}" height="38" rx="8" fill="{t["surface"]}" stroke="{t["pill_border"]}" stroke-width="1.2"/>'
            f'<rect x="{px + 11}" y="321" width="8" height="8" rx="1.8" fill="{t["gold"]}"/>'
            f'<text x="{px + bw / 2 + 7:.1f}" y="329.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="12.2" font-weight="700" letter-spacing="0.2" fill="{t["ink"]}">{esc(label)}</text>'
        )
        px += bw + 8

    eyebrow_squares = []
    for i in range(4):
        d = round(i * 0.35, 2)
        eyebrow_squares.append(
            f'<rect x="{338 + i * 11}" y="34.5" width="7.5" height="7.5" rx="1.8" fill="{t["levels"][2]}">'
            f'<animate attributeName="fill" values="{t["levels"][1]};{t["levels"][4]};{t["levels"][1]}" dur="2.2s" begin="{d}s" repeatCount="indefinite"/>'
            f"</rect>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Rahul Kumar Mahato, Software Engineer, VTU CSE 27, Bangalore">
  <defs>
    <clipPath id="{uid}-clip">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="20"/>
    </clipPath>
    <pattern id="{uid}-sqbg" width="18" height="18" patternUnits="userSpaceOnUse">
      <rect x="1.5" y="1.5" width="15" height="15" rx="2.8" fill="none" stroke="{t["sq_dim"]}" stroke-width="0.7" opacity="0.5"/>
    </pattern>
    <radialGradient id="{uid}-aura" cx="80%" cy="50%" r="44%">
      <stop offset="0%" stop-color="{t["gold_glow"]}" stop-opacity="0.24"/>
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
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-sqbg)" opacity="0.5"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-aura)"/>
    <line x1="586" y1="24" x2="586" y2="352" stroke="{t["border"]}" stroke-width="1.2" opacity="0.7"/>
    <rect x="-280" y="{h - 4.5}" width="280" height="4" fill="url(#{uid}-sweep)">
      <animate attributeName="x" values="-280;880" dur="6.8s" repeatCount="indefinite"/>
    </rect>
  </g>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="none" stroke="{t["border"]}" stroke-width="1.4"/>

  <rect x="36" y="23" width="356" height="30" rx="8" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>
  <rect x="48" y="33.5" width="9" height="9" rx="2" fill="{t["status_live"]}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/>
  </rect>
  <text x="66" y="42.5" font-family="{FONT_MONO}" font-size="11.4" font-weight="700" letter-spacing="0.8" fill="{t["ink_secondary"]}">OPEN TO SWE &amp; ML  |  @{esc(data["username"].upper())}</text>
  {"".join(eyebrow_squares)}

  <g aria-hidden="true">
    {rahul_svg}
    {sub_name_svg}
  </g>

  <text x="36" y="286" font-family="{FONT_SANS}" font-size="20.5" font-weight="700" fill="{t["ink_secondary"]}">{esc(data["subtitle"])}</text>
  {"".join(pills_svg)}

  <rect x="606" y="54" width="250" height="250" rx="18" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.3"/>
  <g>{"".join(mosaic_parts)}</g>
  <text x="731" y="332" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.4" font-weight="700" letter-spacing="1.2" fill="{t["ink_muted"]}">PIXEL MOSAIC | 2022</text>
</svg>
'''


def render_section_header(slug, index, title, subtitle, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 56
    sq_pulse = []
    for i in range(5):
        d = round(i * 0.28, 2)
        sq_pulse.append(
            f'<rect x="{352 + i * 13}" y="22.5" width="9.8" height="9.8" rx="2.2" fill="{t["levels"][2]}">'
            f'<animate attributeName="fill" values="{t["levels"][1]};{t["levels"][4]};{t["levels"][1]}" dur="2.8s" begin="{d}s" repeatCount="indefinite"/>'
            f"</rect>"
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
  <rect x="0" y="13" width="38" height="28" rx="7" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1.2"/>
  <text x="19" y="31.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{t["gold"]}">{esc(index)}</text>
  <text x="52" y="32.5" font-family="{FONT_MONO}" font-size="15.5" font-weight="700" letter-spacing="1.5" fill="{t["ink"]}">{esc(title)}</text>
  {"".join(sq_pulse)}
  <line x1="424" y1="27.5" x2="584" y2="27.5" stroke="{t["border_strong"]}" stroke-width="1.2"/>
  <rect x="583" y="24" width="7" height="7" rx="1.6" fill="{t["gold"]}"/>
  <text x="{w - 2}" y="32" text-anchor="end" font-family="{FONT_SANS}" font-size="13.8" font-weight="500" fill="{t["ink_muted"]}">{esc(subtitle)}</text>
</svg>
'''


def build_square_sparkline(days, x, y, t):
    recent = days[-84:] if len(days) >= 84 else days
    buckets = []
    chunk = max(1, math.ceil(len(recent) / 10))
    for i in range(0, len(recent), chunk):
        buckets.append(sum(d["count"] for d in recent[i : i + chunk]))
    buckets = buckets[-10:]
    if len(buckets) < 10:
        buckets = [0] * (10 - len(buckets)) + buckets
    vmax = max(buckets) or 1
    sq, gap = 10.6, 3.0
    pitch = sq + gap
    rows = 5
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
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2.2" fill="{base_col}">'
                    f'<animate attributeName="fill" values="{base_col};{t["levels"][4]};{base_col}" dur="3.8s" begin="{delay}s" repeatCount="indefinite"/>'
                    f"</rect>"
                )
            else:
                parts.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2.2" fill="{t["sq_empty"]}"/>')
    return "".join(parts)


def render_streak_matrix(x, y, cur_val, lng_val, t):
    parts = []
    sq, gap = 11.4, 3.2
    pitch = sq + gap
    total_cells = 12
    lit = min(total_cells, cur_val if cur_val <= total_cells else int(round((cur_val / max(1, lng_val)) * total_cells)))
    for i in range(total_cells):
        px = x + i * pitch
        if i < lit:
            lvl = 4 if i == lit - 1 else (3 if i >= lit - 3 else 2)
            base_col = t["levels"][lvl]
            delay = round(i * 0.12, 2)
            parts.append(
                f'<rect x="{px:.1f}" y="{y}" width="{sq}" height="{sq}" rx="2.4" fill="{base_col}">'
                f'<animate attributeName="fill" values="{base_col};{t["gold_flash"]};{base_col}" dur="3.4s" begin="{delay}s" repeatCount="indefinite"/>'
                f"</rect>"
            )
        else:
            parts.append(f'<rect x="{px:.1f}" y="{y}" width="{sq}" height="{sq}" rx="2.4" fill="{t["sq_empty"]}"/>')
    return "".join(parts)


def render_bento(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 520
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
        commit_sub = f"Includes {restricted:,} private counts"
    else:
        commit_sub = f"Commits: {total_commits:,}"

    cur_streak = int(data["current_streak"])
    lng_streak = int(data["longest_streak"])
    active_days = int(data.get("active_days") or 0)
    total_days = max(1, int(data.get("total_days") or 365))
    peak_count = int(data.get("peak_count") or 0)
    peak_date = data.get("peak_date") or "N/A"
    active_pct_str = "<1%" if (0 < active_days and (active_days / total_days) < 0.01) else f"{int(round((active_days / total_days) * 100.0))}%"

    spark_svg = build_square_sparkline(data.get("calendar_days", []), 218, 92, t)
    streak_strip = render_streak_matrix(400, 174, cur_streak, lng_streak, t)

    langs = (data.get("languages") or FALLBACK_LANGUAGES)[:6]
    total_pct = sum(float(l["percent"]) for l in langs) or 100.0
    total_cells = 30
    alloc = [(idx, max(1, int(round((float(lang["percent"]) / total_pct) * total_cells)))) for idx, lang in enumerate(langs)]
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
            wx = 42 + ci * 15.0
            delay = round(ci * 0.07, 2)
            waffle_cells.append(
                f'<rect x="{wx:.1f}" y="264" width="12" height="22" rx="3" fill="{color}">'
                f'<animate attributeName="opacity" values="0.88;1;0.88" dur="3.6s" begin="{delay}s" repeatCount="indefinite"/>'
                f"</rect>"
            )
            ci += 1

    legend_svg = []
    for idx, lang in enumerate(langs):
        col = idx % 3
        row = idx // 3
        lx = 42 + col * 152
        ly = 314 + row * 28
        color = t["lang_palette"][idx % len(t["lang_palette"])]
        name = sanitize_text(lang["name"], 11)
        pct = f"{float(lang['percent']):.1f}%"
        legend_svg.append(
            f'<g>'
            f'<rect x="{lx}" y="{ly - 10.5}" width="11" height="11" rx="2.5" fill="{color}"/>'
            f'<text x="{lx + 17}" y="{ly}" font-family="{FONT_SANS}" font-size="13.5" font-weight="600" fill="{t["ink"]}">{esc(name)}</text>'
            f'<text x="{lx + 142}" y="{ly}" text-anchor="end" font-family="{FONT_MONO}" font-size="12" fill="{t["ink_muted"]}">{esc(pct)}</text>'
            f"</g>"
        )

    highlights = data.get("highlights") or []
    snap_svg = []
    for idx, item in enumerate(highlights[:4]):
        col = idx % 2
        row = idx // 2
        sx = 538 + col * 158
        sy = 272 + row * 50
        snap_svg.append(
            f'<g>'
            f'<text x="{sx}" y="{sy}" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" letter-spacing="0.6" fill="{t["ink_muted"]}">{esc(item["label"].upper())}</text>'
            f'<text x="{sx}" y="{sy + 23}" font-family="{FONT_SERIF}" font-size="20" font-weight="700" fill="{t["ink"]}">{esc(item["value"])}</text>'
            f"</g>"
        )

    activity = data.get("recent_activity") or []
    act_svg = []
    if len(activity) > 1:
        act_svg.append(
            f'<line x1="118" y1="416" x2="118" y2="{416 + (min(3, len(activity)) - 1) * 30}" stroke="{t["border_strong"]}" stroke-width="1.3" opacity="0.75"/>'
        )
    for idx, item in enumerate(activity[:3]):
        ry = 420 + idx * 30
        date_txt = sanitize_text(item.get("date", ""), 8)
        kind_txt = sanitize_text(item.get("kind", "EVENT"), 7).upper()
        body_txt = sanitize_text(item.get("text", ""), 72)
        sq_fill = t["levels"][4] if idx == 0 else t["levels"][2]
        act_svg.append(
            f'<g>'
            f'<text x="102" y="{ry}" text-anchor="end" font-family="{FONT_MONO}" font-size="11.6" font-weight="600" fill="{t["ink_muted"]}">{esc(date_txt)}</text>'
            f'<rect x="113" y="{ry - 10}" width="10" height="10" rx="2.2" fill="{sq_fill}"/>'
            f'<rect x="134" y="{ry - 13.5}" width="72" height="19" rx="5" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.9"/>'
            f'<text x="170" y="{ry}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" letter-spacing="0.4" fill="{t["gold"]}">{esc(kind_txt)}</text>'
            f'<text x="220" y="{ry}" font-family="{FONT_SANS}" font-size="13.8" font-weight="500" fill="{t["ink_secondary"]}">{esc(body_txt)}</text>'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub engineering metrics, streaks, activity cadence, and recent activity">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.3"/>

  <text x="24" y="34" font-family="{FONT_MONO}" font-size="11.8" font-weight="700" letter-spacing="1.0" fill="{t["ink_muted"]}">UPDATED  {esc(data.get("updated_label", "").upper())}</text>
  <text x="252" y="34" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="0.4" fill="{t["gold"]}">PRIVATE NAMES HIDDEN</text>

  <rect x="720" y="15" width="136" height="28" rx="7" fill="{status_bg}" stroke="{status_color}" stroke-width="1"/>
  <rect x="734" y="24.5" width="9" height="9" rx="2" fill="{status_color}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.5s" repeatCount="indefinite"/>
  </rect>
  <text x="752" y="33.5" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" letter-spacing="0.6" fill="{status_color}">{status_text}</text>

  <!-- Row 1 Tile A: Contributions + Large Stacked Square Sparkline -->
  <rect x="22" y="54" width="348" height="148" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>
  <text x="42" y="80" font-family="{FONT_MONO}" font-size="11.4" font-weight="700" letter-spacing="0.9" fill="{t["ink_muted"]}">CONTRIBUTIONS (1Y)</text>
  <text x="352" y="80" text-anchor="end" font-family="{FONT_MONO}" font-size="10.4" font-weight="700" fill="{t["gold"]}">10W</text>
  <text x="42" y="146" font-family="{FONT_SERIF}" font-size="56" font-weight="700" fill="{t["ink"]}">{total_contrib:,}</text>
  <text x="42" y="180" font-family="{FONT_SANS}" font-size="13.8" font-weight="600" fill="{t["ink_secondary"]}">{esc(commit_sub)}</text>
  <g>{spark_svg}</g>

  <!-- Row 1 Tile B: Coding Streak -->
  <rect x="382" y="54" width="222" height="148" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>
  <text x="400" y="80" font-family="{FONT_MONO}" font-size="11.4" font-weight="700" letter-spacing="0.9" fill="{t["ink_muted"]}">CODING STREAK</text>
  <text x="400" y="138" font-family="{FONT_SERIF}" font-size="44" font-weight="700" fill="{t["ink"]}">{cur_streak}</text>
  <text x="400" y="159" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="{t["ink_muted"]}">CURRENT</text>
  <line x1="490" y1="98" x2="490" y2="156" stroke="{t["border"]}" stroke-width="1.1"/>
  <text x="506" y="138" font-family="{FONT_SERIF}" font-size="44" font-weight="700" fill="{t["gold"]}">{lng_streak}</text>
  <text x="506" y="159" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="{t["ink_muted"]}">LONGEST</text>
  <g>{streak_strip}</g>

  <!-- Row 1 Tile C: Activity Rhythm -->
  <rect x="616" y="54" width="242" height="148" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>
  <text x="636" y="80" font-family="{FONT_MONO}" font-size="11.4" font-weight="700" letter-spacing="0.9" fill="{t["ink_muted"]}">ACTIVITY RHYTHM</text>
  <text x="636" y="138" font-family="{FONT_SERIF}" font-size="44" font-weight="700" fill="{t["ink"]}">{active_days}</text>
  <text x="636" y="159" font-family="{FONT_SANS}" font-size="12.5" font-weight="600" fill="{t["ink_secondary"]}">Active ({active_pct_str})</text>
  <line x1="742" y1="98" x2="742" y2="156" stroke="{t["border"]}" stroke-width="1.1"/>
  <text x="758" y="138" font-family="{FONT_SERIF}" font-size="44" font-weight="700" fill="{t["gold"]}">{peak_count}</text>
  <text x="758" y="159" font-family="{FONT_SANS}" font-size="12.5" font-weight="600" fill="{t["ink_secondary"]}">Peak Day</text>
  <text x="636" y="183" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t["ink_muted"]}">{esc(peak_date)}  |  Best: {esc(data.get("best_weekday", "Monday")[:3].upper())}</text>

  <!-- Row 2 Tile D: Large Waffle Language Mix -->
  <rect x="22" y="216" width="484" height="144" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>
  <text x="42" y="244" font-family="{FONT_MONO}" font-size="11.6" font-weight="700" letter-spacing="0.9" fill="{t["ink_muted"]}">LANGUAGE MIX</text>
  <text x="486" y="244" text-anchor="end" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["gold"]}">{esc(data.get("languages_source", "Core Stack Mix").upper())}</text>
  <g>{"".join(waffle_cells)}</g>
  {"".join(legend_svg)}

  <!-- Row 2 Tile E: Profile Snapshot -->
  <rect x="518" y="216" width="340" height="144" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>
  <text x="538" y="244" font-family="{FONT_MONO}" font-size="11.6" font-weight="700" letter-spacing="0.9" fill="{t["ink_muted"]}">PROFILE SNAPSHOT</text>
  <line x1="680" y1="262" x2="680" y2="342" stroke="{t["border"]}" stroke-width="1"/>
  {"".join(snap_svg)}

  <!-- Row 3: Recent Activity Timeline -->
  <rect x="22" y="374" width="836" height="126" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>
  <text x="42" y="396" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" letter-spacing="1.0" fill="{t["gold"]}">RECENT ACTIVITY</text>
  <text x="838" y="396" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" fill="{t["ink_muted"]}">AUTO-UPDATED  |  ANONYMIZED</text>
  {"".join(act_svg)}
</svg>
'''


def render_pixel_glyph(kind, t):
    grids = {
        "geofence": ["011110", "100001", "101101", "101101", "100001", "011110"],
        "sensor": ["000100", "001100", "111011", "001010", "000110", "111111"],
        "schema": ["110011", "110011", "011110", "001100", "011110", "011110"],
        "mvc": ["111111", "100001", "000000", "110111", "110101", "110111"],
    }
    grid = grids.get(kind, grids["geofence"])
    parts = []
    sq, gap = 11.4, 2.5
    pitch = sq + gap
    x0, y0 = 326, 62
    for r, row in enumerate(grid):
        for c, bit in enumerate(row):
            px = x0 + c * pitch
            py = y0 + r * pitch
            if bit == "1":
                delay = round((r + c) * 0.22, 2)
                base_col = t["levels"][3] if (kind != "geofence" or (r in (2, 3) and c in (2, 3))) else t["levels"][2]
                parts.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2.4" fill="{base_col}">'
                    f'<animate attributeName="fill" values="{base_col};{t["levels"][4]};{base_col}" dur="3.6s" begin="{delay}s" repeatCount="indefinite"/>'
                    f"</rect>"
                )
            else:
                parts.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2.4" fill="{t["sq_empty"]}"/>')
    return "".join(parts)


def render_project_card(proj, theme_name):
    t = THEMES[theme_name]
    w, h = 432, 266
    uid = f"proj-{proj['slug']}-{theme_name}"
    pills = []
    px = 22
    for tag in proj["tags"]:
        pw = max(72, len(tag) * 8.8 + 20)
        pills.append(
            f'<rect x="{px:.1f}" y="212" width="{pw:.1f}" height="31" rx="7" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
            f'<text x="{px + pw / 2:.1f}" y="231.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.6" font-weight="700" fill="{t["ink_secondary"]}">{esc(tag)}</text>'
        )
        px += pw + 8

    status_w = max(88, len(proj["status"]) * 8.6 + 20)
    status_x = w - 22 - status_w

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(proj["title"])} project card">
  <defs>
    <clipPath id="{uid}-clip">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18"/>
    </clipPath>
    <radialGradient id="{uid}-wash" cx="92%" cy="18%" r="58%">
      <stop offset="0%" stop-color="{t["gold_glow"]}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{t["gold_glow"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g clip-path="url(#{uid}-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{t["bg"]}"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-wash)"/>
    <rect x="22" y="0" width="68" height="4" rx="2" fill="{t["gold"]}"/>
  </g>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.4"/>

  <text x="22" y="38" font-family="{FONT_MONO}" font-size="11.6" font-weight="700" letter-spacing="0.8" fill="{t["gold"]}">{esc(proj["index"])}  |  {esc(proj["category"])}</text>
  <rect x="{status_x:.1f}" y="19" width="{status_w:.1f}" height="27" rx="7" fill="{t["surface"]}" stroke="{t["gold"]}" stroke-width="1.1"/>
  <text x="{status_x + status_w / 2:.1f}" y="36.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" letter-spacing="0.5" fill="{t["gold"]}">{esc(proj["status"])}</text>

  <text x="22" y="88" font-family="{FONT_SERIF}" font-size="30" font-weight="700" fill="{t["ink"]}">{esc(proj["title"])}</text>
  <text x="22" y="119" font-family="{FONT_SANS}" font-size="15.2" font-weight="500" fill="{t["ink_secondary"]}">{esc(proj["desc_lines"][0])}</text>
  <text x="22" y="141" font-family="{FONT_SANS}" font-size="15.2" font-weight="500" fill="{t["ink_secondary"]}">{esc(proj["desc_lines"][1])}</text>

  <g>{render_pixel_glyph(proj["kind"], t)}</g>

  <line x1="22" y1="164" x2="{w - 22}" y2="164" stroke="{t["border"]}" stroke-width="1.1"/>
  <text x="22" y="193" font-family="{FONT_MONO}" font-size="13.2" font-weight="700" letter-spacing="0.2" fill="{t["gold"]}">{esc(proj["metric"])}</text>

  {"".join(pills)}
  <text x="{w - 22}" y="231.5" text-anchor="end" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" fill="{t["ink_muted"]}">Case Study</text>
</svg>
'''


def render_contrib_matrix(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 384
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

    x0, y0 = 58, 128
    sq, gap = 12.4, 2.1
    pitch = sq + gap

    day_labels = []
    for r, lbl in ((1, "MON"), (3, "WED"), (5, "FRI")):
        day_labels.append(
            f'<text x="52" y="{y0 + r * pitch + 10.2:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" fill="{t["ink_muted"]}">{lbl}</text>'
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
            if key not in seen_months and dt_obj.day <= 10 and (lx - last_lx) >= 42:
                seen_months.add(key)
                month_labels.append(
                    f'<text x="{lx:.1f}" y="{y0 - 11}" font-family="{FONT_MONO}" font-size="10.6" font-weight="700" fill="{t["ink_muted"]}">{esc(dt_obj.strftime("%b").upper())}</text>'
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
                delay = round((c * 0.12 + r * 0.08) % 6.0, 2)
                cells.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2.8" fill="{color}">'
                    f'<animate attributeName="fill" values="{color};{t["levels"][4]};{t["gold_flash"] if lvl == 4 else t["levels"][4]};{color}" '
                    f'keyTimes="0;0.14;0.24;1" dur="6.2s" begin="{delay}s" repeatCount="indefinite"/>'
                    f"</rect>"
                )
            else:
                cells.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2.8" fill="{color}"/>')

    wd_max = max(weekday_mon_sun) or 1
    best_wd_idx = max(range(7), key=lambda i: weekday_mon_sun[i])
    wd_svg = []
    for i, label in enumerate(WEEKDAY_DISPLAY):
        val = weekday_mon_sun[i]
        lit = max(1, int(round((val / wd_max) * 4))) if val > 0 else 0
        bx = 42 + i * 44
        for row_i in range(4):
            by = 326 - row_i * 8.2
            fill = (
                (t["levels"][4] if i == best_wd_idx else t["levels"][min(3, row_i + 1)])
                if row_i < lit
                else t["sq_empty"]
            )
            wd_svg.append(f'<rect x="{bx}" y="{by:.1f}" width="28" height="6.2" rx="1.6" fill="{fill}"/>')
        wd_svg.append(
            f'<text x="{bx + 14}" y="348" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" fill="{t["ink_muted"]}">{label}</text>'
        )

    swatches = []
    sx = 716
    for lvl in range(5):
        swatches.append(f'<rect x="{sx}" y="27" width="15" height="15" rx="3.2" fill="{t["levels"][lvl]}"/>')
        sx += 19

    total_contrib = int(data["total_contributions"])
    avg_active = total_contrib / max(1, active_days)
    start_lbl = dt.date.fromisoformat(days[0]["date"]).strftime("%b %Y")
    end_lbl = dt.date.fromisoformat(days[-1]["date"]).strftime("%b %Y")
    peak_note = f"Peak: {max_count} ({peak_date})" if peak_date else "Peak: 0"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Animated 52-week contribution-square heatmap showing {total_contrib} contributions">
  <defs>
    <clipPath id="cm-clip-{theme_name}">
      <rect x="{x0}" y="{y0}" width="{visible_weeks * pitch:.1f}" height="{7 * pitch:.1f}" rx="4"/>
    </clipPath>
    <linearGradient id="cm-wave-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["gold_flash"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["gold_flash"]}" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="{t["gold_flash"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.3"/>

  <text x="26" y="37" font-family="{FONT_MONO}" font-size="11.4" font-weight="700" letter-spacing="1.0" fill="{t["ink_muted"]}">{esc(start_lbl.upper())} TO {esc(end_lbl.upper())}</text>
  <text x="26" y="76" font-family="{FONT_SERIF}" font-size="34" font-weight="700" fill="{t["ink"]}">{total_contrib:,} contributions</text>

  <text x="706" y="39" text-anchor="end" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="{t["ink_muted"]}">LESS</text>
  {"".join(swatches)}
  <text x="816" y="39" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="{t["ink_muted"]}">MORE</text>

  <rect x="652" y="54" width="204" height="29" rx="7" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="754" y="73" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.8" font-weight="700" fill="{t["gold"]}">{esc(peak_note)}</text>

  <rect x="22" y="96" width="836" height="170" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>
  <g>{"".join(month_labels)}</g>
  <g>{"".join(day_labels)}</g>
  <g>{"".join(cells)}</g>
  <g clip-path="url(#cm-clip-{theme_name})">
    <rect x="-140" y="{y0}" width="140" height="{7 * pitch:.1f}" fill="url(#cm-wave-{theme_name})">
      <animate attributeName="x" values="-140;880" dur="7.5s" repeatCount="indefinite"/>
    </rect>
  </g>

  <rect x="22" y="280" width="836" height="82" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>
  <g>{"".join(wd_svg)}</g>
  <line x1="364" y1="296" x2="364" y2="346" stroke="{t["border"]}" stroke-width="1.1"/>

  <text x="392" y="314" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" letter-spacing="0.6" fill="{t["ink_muted"]}">ACTIVE DAYS</text>
  <text x="392" y="341" font-family="{FONT_SERIF}" font-size="24" font-weight="700" fill="{t["ink"]}">{active_days}</text>

  <text x="530" y="314" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" letter-spacing="0.6" fill="{t["ink_muted"]}">AVG / DAY</text>
  <text x="530" y="341" font-family="{FONT_SERIF}" font-size="24" font-weight="700" fill="{t["ink"]}">{avg_active:.1f}</text>

  <text x="656" y="314" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" letter-spacing="0.6" fill="{t["ink_muted"]}">PEAK DAY</text>
  <text x="656" y="341" font-family="{FONT_SERIF}" font-size="24" font-weight="700" fill="{t["gold"]}">{esc(WEEKDAY_FULL[best_wd_idx])}</text>
</svg>
'''


def render_stack_icon(kind, x, y, color):
    if kind == "server":
        return f'''<g transform="translate({x}, {y})" fill="none" stroke="{color}" stroke-width="1.4" stroke-linejoin="round">
    <rect x="0" y="1" width="16" height="6" rx="1.4"/>
    <rect x="0" y="9" width="16" height="6" rx="1.4"/>
    <circle cx="3.5" cy="4" r="0.8" fill="{color}"/>
    <circle cx="3.5" cy="12" r="0.8" fill="{color}"/>
  </g>'''
    if kind == "layers":
        return f'''<g transform="translate({x}, {y})" fill="none" stroke="{color}" stroke-width="1.4" stroke-linejoin="round">
    <polygon points="8,1 16,5 8,9 0,5"/>
    <polyline points="0,9 8,13 16,9"/>
    <polyline points="0,12.5 8,16 16,12.5"/>
  </g>'''
    if kind == "database":
        return f'''<g transform="translate({x}, {y})" fill="none" stroke="{color}" stroke-width="1.4">
    <ellipse cx="8" cy="3.6" rx="7" ry="2.5"/>
    <path d="M1 3.6 V12.5 C1 14 4.1 15 8 15 C11.9 15 15 14 15 12.5 V3.6"/>
    <path d="M1 8 C1 9.5 4.1 10.5 8 10.5 C11.9 10.5 15 9.5 15 8"/>
  </g>'''
    return f'''<g transform="translate({x}, {y})" fill="none" stroke="{color}" stroke-width="1.4" stroke-linecap="round">
    <rect x="3.5" y="3.5" width="9" height="9" rx="1.8"/>
    <line x1="6.2" y1="0.5" x2="6.2" y2="3.5"/><line x1="9.8" y1="0.5" x2="9.8" y2="3.5"/>
    <line x1="6.2" y1="12.5" x2="6.2" y2="15.5"/><line x1="9.8" y1="12.5" x2="9.8" y2="15.5"/>
    <line x1="0.5" y1="6.2" x2="3.5" y2="6.2"/><line x1="0.5" y1="9.8" x2="3.5" y2="9.8"/>
    <line x1="12.5" y1="6.2" x2="15.5" y2="6.2"/><line x1="12.5" y1="9.8" x2="15.5" y2="9.8"/>
  </g>'''


def render_stack(theme_name):
    t = THEMES[theme_name]
    w, h = 880, 342
    cols_svg = []
    col_w = 200
    gutter = 12
    for idx, grp in enumerate(STACK_GROUPS):
        cx = 22 + idx * (col_w + gutter)
        items_svg = []
        for r_idx, (item, dots) in enumerate(grp["items"]):
            iy = 108 + r_idx * 30.5
            meter = []
            for di in range(5):
                mx = cx + col_w - 50 + di * 6.8
                mcol = t["levels"][3 if di < dots else 0]
                meter.append(f'<rect x="{mx:.1f}" y="{iy - 7.8}" width="5.2" height="5.2" rx="1.2" fill="{mcol}"/>')
            items_svg.append(
                f'<rect x="{cx + 12}" y="{iy - 17.5}" width="{col_w - 24}" height="24.5" rx="6" fill="{t["bg_alt"]}" stroke="{t["border"]}" stroke-width="0.75"/>'
                f'<text x="{cx + 20}" y="{iy - 0.8}" font-family="{FONT_SANS}" font-size="12.6" font-weight="600" fill="{t["ink_secondary"]}">{esc(item)}</text>'
                f'{"".join(meter)}'
            )
        cols_svg.append(
            f'<g>'
            f'<rect x="{cx}" y="22" width="{col_w}" height="266" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>'
            f'{render_stack_icon(grp["icon"], cx + 14, 38, t["gold"])}'
            f'<text x="{cx + 38}" y="51" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" fill="{t["gold"]}">{esc(grp["index"])}</text>'
            f'<text x="{cx + 14}" y="73" font-family="{FONT_MONO}" font-size="12.2" font-weight="700" letter-spacing="0.4" fill="{t["ink"]}">{esc(grp["title"])}</text>'
            f'<line x1="{cx + 14}" y1="81" x2="{cx + col_w - 14}" y2="81" stroke="{t["border"]}" stroke-width="1"/>'
            f'{"".join(items_svg)}'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Grouped engineering technology stack">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.3"/>
  {"".join(cols_svg)}
  <text x="{w / 2:.1f}" y="317" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.4" font-weight="700" letter-spacing="0.9" fill="{t["ink_muted"]}">PIPELINE:  HARDWARE FRAME  .  REST API  .  OFFLINE PWA  .  CLOUD</text>
</svg>
'''


def render_footer(theme_name):
    t = THEMES[theme_name]
    w, h = 880, 72
    sq = []
    for i in range(3):
        d = round(i * 0.4, 2)
        sq.append(
            f'<rect x="{26 + i * 12}" y="31.5" width="9" height="9" rx="2" fill="{t["levels"][min(4, i + 2)]}">'
            f'<animate attributeName="fill" values="{t["levels"][2]};{t["levels"][4]};{t["levels"][2]}" dur="3s" begin="{d}s" repeatCount="indefinite"/>'
            f"</rect>"
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Footer divider for Rahul Kumar Mahato">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  {"".join(sq)}
  <text x="72" y="42" font-family="{FONT_SERIF}" font-size="19" font-weight="700" fill="{t["ink"]}">Rahul Kumar Mahato</text>
  <text x="{w / 2 + 12:.1f}" y="40.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.8" font-weight="700" letter-spacing="1.0" fill="{t["ink_muted"]}">VTU CSE &apos;27  |  BANGALORE</text>
  <text x="{w - 26}" y="40.5" text-anchor="end" font-family="{FONT_MONO}" font-size="11.4" font-weight="700" fill="{t["gold"]}">AUTO-UPDATED DAILY</text>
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
