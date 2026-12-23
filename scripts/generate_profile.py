#!/usr/bin/env python3
"""
Generate rich, dual-theme (Light / Dark) burgundy-crimson GitHub profile SVGs
for AashishSingh0 combining the visual aesthetics inside both reference reels:
  - Hero: velvety burgundy gradient, italic serif masthead, glowing orbital RM frame
  - 01 ABOUT: expanded macOS terminal + stacked primary/ecosystem language cards
  - 02 PROJECTS: 4 full-width showcase cards with real metrics + animated flow diagrams
  - 03 STACK: expanded 3x2 capability matrix (24 verified tools & competencies)
  - 04 CREDENTIALS: education timeline (VTU 9.24) + NPTEL IIT certs + E-Cell Rank 133
  - 05 COMMIT LOG: 52-week crimson heatmap with honest notice when public history is sparse
  - FOOTER: anonymized recent activity + animated segmented "$ git push origin main" bar

Outputs to assets/v8/ so GitHub camo displays every update immediately.
Pure Python standard library (zero pip dependencies).
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import html
import json
import math
import os
import random
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets" / "v8"
SCRIPTS_DIR = Path(__file__).resolve().parent
SAMPLE_DATA_PATH = SCRIPTS_DIR / "sample_data.json"
GRAPHQL_URL = "https://api.github.com/graphql"

FONT_SERIF = "Georgia, 'Times New Roman', serif"
FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

WEEKDAY_FULL = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

THEMES = {
    "light": {
        "bg": "#FCF6F8",
        "card": "#FFFFFF",
        "card_tint": "#FAF0F4",
        "card_deep": "#F2DCE5",
        "hero_a": "#FFFDFD",
        "hero_b": "#F7E5EC",
        "hero_c": "#ECCAD8",
        "border": "#E2C3D0",
        "border_accent": "#C94777",
        "divider": "#E8CFD9",
        "ink": "#200C15",
        "ink_secondary": "#593042",
        "ink_muted": "#8A5E71",
        "accent": "#A3194B",
        "accent_bright": "#D42A68",
        "accent_glow": "#E54B83",
        "accent_soft": "#F6E2EA",
        "btn_bg": "#A3194B",
        "btn_text": "#FFFFFF",
        "term_bg": "#1B0C13",
        "term_bar": "#29121D",
        "term_text": "#F7ECF0",
        "term_dim": "#A98294",
        "term_prompt": "#FF6B9D",
        "levels": ["#F1E4EA", "#E8B3C6", "#D2658D", "#A61C4F", "#610D2C"],
        "live": "#1B7A50",
        "live_bg": "#E2F2EA",
        "preview": "#9A1949",
        "preview_bg": "#F5DCE6",
    },
    "dark": {
        "bg": "#0B0709",
        "card": "#140B10",
        "card_tint": "#1D0E16",
        "card_deep": "#2A121F",
        "hero_a": "#140910",
        "hero_b": "#3D0B24",
        "hero_c": "#6E1337",
        "border": "#3A1B2A",
        "border_accent": "#B8295E",
        "divider": "#351927",
        "ink": "#FCF3F6",
        "ink_secondary": "#DFC2CE",
        "ink_muted": "#A17C8C",
        "accent": "#F03878",
        "accent_bright": "#FF6EA2",
        "accent_glow": "#FF2E74",
        "accent_soft": "#341222",
        "btn_bg": "#E52B6B",
        "btn_text": "#FFFFFF",
        "term_bg": "#0F080C",
        "term_bar": "#1C0E16",
        "term_text": "#F9EEF2",
        "term_dim": "#9F7788",
        "term_prompt": "#FF6EA2",
        "levels": ["#1B1117", "#59132E", "#961E4A", "#D92A68", "#FF639A"],
        "live": "#5ED698",
        "live_bg": "#11281D",
        "preview": "#FF6EA2",
        "preview_bg": "#2E101E",
    },
}

PROJECTS = [
    {
        "slug": "hajri",
        "num": "01",
        "category": "FULL-STACK  .  PWA  .  PRODUCTION",
        "status": "LIVE APP",
        "is_live": True,
        "title": "Hajri",
        "desc_lines": [
            "Multi-tenant attendance & payroll SaaS with 4-tier RBAC,",
            "dual calendar (BS & AD), and 3-language localization.",
        ],
        "kpis": [("300m", "Haversine fence"), ("0%", "offline punch loss"), ("4-tier", "RBAC payroll")],
        "tags": ["FastAPI", "React 19", "PostgreSQL", "IndexedDB", "JWT"],
        "flow": [("GPS + Selfie", "Mobile PWA"), ("Haversine", "300m Fence"), ("Offline Queue", "IndexedDB"), ("FastAPI + PG", "Payroll API")],
    },
    {
        "slug": "soilcortex",
        "num": "02",
        "category": "EDGE IOT  .  APPLIED ML  .  PRODUCTION",
        "status": "LIVE + HW",
        "is_live": True,
        "title": "SoilCortex",
        "desc_lines": [
            "7-in-1 RS485 Modbus NPK & DHT11 telemetry with crop ML,",
            "MobileNetV2 leaf diagnosis, and APMC Mandi ROI engine.",
        ],
        "kpis": [("99.5%", "RF crop accuracy"), ("7-in-1", "Modbus sensors"), ("8", "voice languages")],
        "tags": ["Python", "Flask", "Scikit-Learn", "OpenCV", "Modbus"],
        "flow": [("RS485 NPK", "Modbus RTU"), ("AI Core API", "Flask Engine"), ("RF + Vision", "MobileNetV2"), ("Voice UI", "8 Languages")],
    },
    {
        "slug": "library",
        "num": "03",
        "category": "DATABASE ENGINEERING  .  MYSQL",
        "status": "MYSQL 3NF",
        "is_live": False,
        "title": "Library Management",
        "desc_lines": [
            "Fully normalized 3NF RDBMS managing book circulation,",
            "membership tiers, automated penalty triggers, and audits.",
        ],
        "kpis": [("3NF", "normal form"), ("ACID", "strict integrity"), ("SQL", "auto triggers")],
        "tags": ["MySQL", "Triggers", "Procedures", "Indexes", "XAMPP"],
        "flow": [("3NF Schema", "Core Entities"), ("FK Checks", "Constraints"), ("SQL Triggers", "Fine Engine"), ("ACID Commit", "Audit Index")],
    },
    {
        "slug": "elearning",
        "num": "04",
        "category": "SYSTEMS & DESKTOP  .  JAVA",
        "status": "JAVA MVC",
        "is_live": False,
        "title": "Desktop E-Learning",
        "desc_lines": [
            "Multi-threaded Swing desktop learning app with role auth,",
            "timed assessments, and background score serialization.",
        ],
        "kpis": [("MVC", "clean pattern"), ("Multi", "thread workers"), ("Swing", "desktop GUI")],
        "tags": ["Java", "Java Swing", "OOP", "Threads", "File I/O"],
        "flow": [("Swing Views", "Role UI"), ("MVC Ctrl", "Event Bus"), ("Worker Thread", "Quiz Timer"), ("File Persist", "Safe Scores")],
    },
]

SKILL_CARDS = [
    ("Python & Backend", "FastAPI  .  Flask  .  Node.js", "SQLAlchemy  .  REST APIs  .  JWT Auth"),
    ("Frontend & Mobile", "React 19  .  Vite  .  Tailwind CSS", "JavaScript (ES6+)  .  IndexedDB  .  PWAs"),
    ("Databases & Cloud", "PostgreSQL  .  MySQL  .  SQLite", "3NF  .  Triggers  .  ThingSpeak Cloud"),
    ("Applied ML & Vision", "Scikit-Learn  .  Random Forest", "MobileNetV2  .  OpenCV  .  Pandas"),
    ("Edge IoT & Systems", "RS485 Modbus RTU  .  NPK Probes", "Java  .  Java Swing  .  8-Lang Voice"),
    ("Core CS & Tooling", "DSA  .  OOP  .  RBAC  .  Multi-Tenant", "Git  .  Actions  .  Postman  .  Linux"),
]

EDUCATION = [
    ("2023 to 2027", "B.E. Computer Science & Engineering", "R R Institute of Technology (VTU), Bangalore", "CGPA 9.24 / 10"),
    ("2021 to 2023", "Higher Secondary (+2 / PUC, PCMC)", "Xavier International School", "71.75% Aggregate"),
    ("2021", "Secondary Education Examination (Class X)", "Education Home Higher Secondary School", "100% (4.0 GPA)"),
]

MILESTONES = [
    ("IIT KANPUR  .  NPTEL", "Data Structures & Algorithms", "Elite Grade  .  12-week rigorous course (2025)"),
    ("IIT MADRAS  .  NPTEL", "Python for Data Science", "Elite Grade  .  4-week intensive course (2026)"),
    ("IIT BOMBAY E-CELL NETWORK", "Lead, RRIT E-Cell", "National Entrepreneurship Challenge Rank 133 (2025)"),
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


def sanitize_text(text, max_len=82):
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
        base_prob = 0.58 if not is_weekend else 0.38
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
            "data_label": "PREVIEW DATA",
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
            "User-Agent": "AashishSingh0-profile-generator/8.0",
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
                events.append((occurred, {"date": format_short_date(occurred), "text": "Contributed commits to a private repository"}))
        else:
            rname = sanitize_text(repo.get("name") or "profile", 26)
            noun = "push" if count == 1 else "pushes"
            events.append((occurred, {"date": format_short_date(occurred), "text": f"Updated {rname} ({count} {noun})"}))

    for node in (contrib.get("pullRequestContributions") or {}).get("nodes") or []:
        pr = node.get("pullRequest") or {}
        repo = pr.get("repository") or {}
        occurred = node.get("occurredAt", "")
        if not occurred:
            continue
        if repo.get("isPrivate") is not False:
            text = "Opened a pull request in a private repository"
        else:
            text = f"Opened a PR in {sanitize_text(repo.get('name') or 'repo', 26)}"
        events.append((occurred, {"date": format_short_date(occurred), "text": text}))

    for node in (contrib.get("issueContributions") or {}).get("nodes") or []:
        iss = node.get("issue") or {}
        repo = iss.get("repository") or {}
        occurred = node.get("occurredAt", "")
        if not occurred:
            continue
        if repo.get("isPrivate") is not False:
            text = "Updated an issue in a private repository"
        else:
            text = f"Updated an issue in {sanitize_text(repo.get('name') or 'repo', 26)}"
        events.append((occurred, {"date": format_short_date(occurred), "text": text}))

    events.sort(key=lambda pair: pair[0], reverse=True)
    recent_activity = [item for _, item in events[:3]]

    day_noun = "day" if stats["active_days"] == 1 else "days"
    derived = []
    if restricted_count > 0:
        derived.append({"date": "1Y LOG", "text": f"{restricted_count:,} private contributions recorded anonymously"})
    if stats["peak_count"] > 0:
        derived.append({"date": (stats["peak_date"] or "Peak").title(), "text": f"Peak output day reached {stats['peak_count']} contributions"})
    derived.append({"date": "Cadence", "text": f"Most active on {stats['best_weekday']} ({stats['active_days']} active {day_noun})"})

    for item in derived:
        if len(recent_activity) >= 3:
            break
        if all(item["text"] != existing["text"] for existing in recent_activity):
            recent_activity.append(item)

    return {
        "is_sample": False,
        "data_label": "LIVE SYNC",
        "username": username,
        "display_name": "Rahul Kumar Mahato",
        "subtitle": "Software Engineer | VTU CSE '27 | Bangalore",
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
        "calendar_days": days,
        "updated_label": format_updated_stamp(),
    }


def load_avatar_data_uri(theme_name):
    """Load local studio-blended portrait JPEG as an embedded SVG data URI."""
    path = SCRIPTS_DIR / f"avatar-{theme_name}.jpg"
    if not path.exists():
        return ""
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def render_hero(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 356
    uid = f"hero8-{theme_name}"
    avatar_uri = load_avatar_data_uri(theme_name)
    rng = random.Random(202699)
    orbit_squares = []
    for i in range(14):
        ang = (i / 14.0) * math.tau
        rad = rng.choice([108, 122, 134])
        ox = math.cos(ang) * rad
        oy = math.sin(ang) * rad
        sz = rng.choice([6, 7, 8])
        col = t["levels"][rng.choice([2, 3, 4])]
        delay = round(i * 0.25, 2)
        orbit_squares.append(
            f'<rect x="{ox - sz / 2:.1f}" y="{oy - sz / 2:.1f}" width="{sz}" height="{sz}" rx="1.6" fill="{col}" opacity="0.72">'
            f'<animate attributeName="opacity" values="0.25;0.95;0.25" dur="3.8s" begin="{delay}s" repeatCount="indefinite"/>'
            f"</rect>"
        )
    hi = t["accent_bright"] if theme_name == "dark" else t["accent"]
    if avatar_uri:
        portrait_inner = (
            f'<clipPath id="{uid}-avatar-clip"><circle cx="0" cy="0" r="72"/></clipPath>'
            f'<circle r="74" fill="{t["card"]}" stroke="{t["accent_bright"]}" stroke-width="2.2"/>'
            f'<image href="{avatar_uri}" x="-72" y="-72" width="144" height="144" '
            f'preserveAspectRatio="xMidYMid slice" clip-path="url(#{uid}-avatar-clip)"/>'
        )
    else:
        portrait_inner = (
            f'<circle r="72" fill="{t["card"]}" stroke="{t["accent_bright"]}" stroke-width="2"/>'
            f'<text x="0" y="13" text-anchor="middle" font-family="{FONT_SERIF}" font-size="38" font-style="italic" font-weight="700" fill="{hi}">RM</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Rahul Kumar Mahato, Software Engineer, VTU CSE 27, Bangalore">
  <defs>
    <clipPath id="{uid}-clip">
      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="20"/>
    </clipPath>
    <linearGradient id="{uid}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t["hero_a"]}"/>
      <stop offset="52%" stop-color="{t["hero_b"]}"/>
      <stop offset="100%" stop-color="{t["hero_c"]}"/>
    </linearGradient>
    <radialGradient id="{uid}-aura" cx="79%" cy="46%" r="50%">
      <stop offset="0%" stop-color="{t["accent_glow"]}" stop-opacity="0.42"/>
      <stop offset="52%" stop-color="{t["accent_glow"]}" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="{t["accent_glow"]}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="{uid}-dots" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.95" fill="{t["accent_bright"]}" opacity="0.16"/>
    </pattern>
    <linearGradient id="{uid}-sheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["accent_bright"]}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t["accent"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#{uid}-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-bg)"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-dots)"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-aura)">
      <animate attributeName="opacity" values="0.78;1;0.78" dur="5.8s" repeatCount="indefinite"/>
    </rect>
    <rect x="-260" y="{h - 3.5}" width="260" height="3.5" fill="url(#{uid}-sheen)">
      <animate attributeName="x" values="-260;880" dur="6.8s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="none" stroke="{t["border_accent"]}" stroke-width="1.2" opacity="0.82"/>

  <rect x="52" y="44" width="9" height="9" rx="2" fill="{t["accent"]}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>
  </rect>
  <text x="70" y="52.5" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" letter-spacing="1.4" fill="{t["ink_secondary"]}">OPEN TO SWE &amp; ML  .  @{esc(data["username"].upper())}</text>

  <text x="50" y="130" font-family="{FONT_SERIF}" font-size="58" font-weight="700" letter-spacing="-1.2" fill="{t["ink"]}">Rahul Kumar</text>
  <text x="50" y="190" font-family="{FONT_SERIF}" font-size="58" font-style="italic" font-weight="700" letter-spacing="-1.0" fill="{hi}">Mahato.</text>

  <text x="52" y="226" font-family="{FONT_MONO}" font-size="12.2" font-weight="700" letter-spacing="1.15" fill="{t["ink_secondary"]}">SOFTWARE ENGINEER  |  VTU CSE &apos;27  |  BANGALORE</text>
  <text x="52" y="252" font-family="{FONT_SANS}" font-size="14.6" fill="{t["ink_muted"]}">Building multi-tenant cloud platforms, offline PWAs, and edge AI systems.</text>

  <text x="52" y="280" font-family="{FONT_MONO}" font-size="11.4" font-weight="700" fill="{hi}">CGPA 9.24   .   5+ PROJECTS   .   3 LIVE APPS   .   2x ELITE NPTEL</text>

  <rect x="52" y="296" width="138" height="34" rx="17" fill="{t["btn_bg"]}"/>
  <text x="121" y="317.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" letter-spacing="1.1" fill="{t["btn_text"]}">PORTFOLIO</text>

  <rect x="202" y="296" width="122" height="34" rx="17" fill="{t["card"]}" stroke="{t["border_accent"]}" stroke-width="1.15"/>
  <text x="263" y="317.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" letter-spacing="1.1" fill="{t["ink"]}">EMAIL</text>

  <g transform="translate(716, 174)">
    <g>{"".join(orbit_squares)}</g>
    <circle r="102" fill="none" stroke="{t["accent_bright"]}" stroke-width="1" stroke-dasharray="4 7" opacity="0.6">
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="42s" repeatCount="indefinite"/>
    </circle>
    <g>
      <circle r="86" fill="none" stroke="{t["accent"]}" stroke-width="1.5" stroke-dasharray="145 200" opacity="0.82"/>
      <circle cx="86" cy="0" r="4.5" fill="{t["accent_bright"]}"/>
      <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="16s" repeatCount="indefinite"/>
    </g>
    {portrait_inner}
    <circle cx="56" cy="48" r="9.5" fill="{t["card"]}"/>
    <circle cx="56" cy="48" r="5.5" fill="{t["live"]}">
      <animate attributeName="opacity" values="1;0.4;1" dur="2.1s" repeatCount="indefinite"/>
    </circle>
    <text x="0" y="150" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" letter-spacing="1.4" fill="{t["ink_muted"]}">BLR  .  INDIA</text>
  </g>
</svg>
'''


def render_about(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 326
    hi = t["accent_bright"] if theme_name == "dark" else t["accent"]
    langs = (data.get("languages") or FALLBACK_LANGUAGES)[:2]
    l1 = langs[0]
    l2 = langs[1] if len(langs) > 1 else {"name": "JavaScript", "percent": 24.5}

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="01 About Rahul Kumar Mahato">
  <rect x="4" y="10" width="10" height="10" rx="2" fill="{t["accent"]}"/>
  <text x="22" y="20" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.4" fill="{t["accent"]}">01  ABOUT</text>
  <text x="112" y="20" font-family="{FONT_MONO}" font-size="10.4" fill="{t["ink_muted"]}">git log --graph</text>
  <text x="4" y="56" font-family="{FONT_SERIF}" font-size="33" font-weight="700" fill="{t["ink"]}">Hello, I&apos;m <tspan font-style="italic" fill="{hi}">Rahul.</tspan></text>
  <line x1="296" y1="47" x2="876" y2="47" stroke="{t["divider"]}" stroke-width="1"/>

  <rect x="0.75" y="76" width="548" height="248" rx="16" fill="{t["term_bg"]}" stroke="{t["border_accent"]}" stroke-width="1.15" opacity="0.98"/>
  <rect x="1.5" y="76.8" width="546.5" height="32" rx="15" fill="{t["term_bar"]}"/>
  <rect x="1.5" y="96" width="546.5" height="13" fill="{t["term_bar"]}"/>
  <circle cx="22" cy="92" r="5" fill="#FF5F56"/>
  <circle cx="40" cy="92" r="5" fill="#FFBD2E"/>
  <circle cx="58" cy="92" r="5" fill="#27C93F"/>
  <text x="274" y="96" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" fill="{t["term_dim"]}">rahul@bangalore:~</text>

  <text x="24" y="132" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{t["term_prompt"]}">$ whoami</text>
  <text x="24" y="151" font-family="{FONT_MONO}" font-size="11.8" fill="{t["term_text"]}">Rahul Kumar Mahato | Software Engineer, Bangalore</text>

  <text x="24" y="177" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{t["term_prompt"]}">$ cat education.txt</text>
  <text x="24" y="196" font-family="{FONT_MONO}" font-size="11.8" fill="{t["term_text"]}">B.E. CSE, RRIT (VTU &apos;27) | CGPA 9.24 / 10</text>

  <text x="24" y="222" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{t["term_prompt"]}">$ cat leadership.txt</text>
  <text x="24" y="241" font-family="{FONT_MONO}" font-size="11.8" fill="{t["term_text"]}">Lead, RRIT E-Cell (IIT Bombay) | NEC Rank 133</text>

  <text x="24" y="267" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{t["term_prompt"]}">$ cat focus.txt</text>
  <text x="24" y="286" font-family="{FONT_MONO}" font-size="11.8" fill="{t["term_text"]}">Cloud SaaS . Offline PWAs . Modbus IoT . Applied ML</text>

  <text x="24" y="309" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{t["term_prompt"]}">$ <tspan fill="{t["live"]}">open_to_swe_ml_roles</tspan><tspan fill="{t["term_prompt"]}"> _</tspan>
    <animate attributeName="opacity" values="1;0.3;1" dur="1.5s" repeatCount="indefinite"/>
  </text>

  <!-- Stacked highlight cards -->
  <rect x="568" y="76" width="311" height="75" rx="14" fill="{t["card_tint"]}" stroke="{t["border_accent"]}" stroke-width="1.15"/>
  <rect x="568" y="91" width="4.5" height="45" rx="2.2" fill="{t["accent"]}"/>
  <text x="590" y="99" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" letter-spacing="1.1" fill="{hi}">PRIMARY LANGUAGE</text>
  <text x="590" y="128" font-family="{FONT_SERIF}" font-size="25" font-style="italic" font-weight="700" fill="{t["ink"]}">{esc(l1["name"])}</text>
  <text x="854" y="126" text-anchor="end" font-family="{FONT_MONO}" font-size="15.5" font-weight="700" fill="{hi}">{float(l1["percent"]):.1f}%</text>
  <text x="590" y="143" font-family="{FONT_SANS}" font-size="10.8" fill="{t["ink_muted"]}">FastAPI, Flask, ML &amp; Modbus telemetry</text>

  <rect x="568" y="162" width="311" height="75" rx="14" fill="{t["card_tint"]}" stroke="{t["border"]}" stroke-width="1.15"/>
  <rect x="568" y="177" width="4.5" height="45" rx="2.2" fill="{t["accent_bright"]}" opacity="0.85"/>
  <text x="590" y="185" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" letter-spacing="1.1" fill="{t["ink_muted"]}">CORE ECOSYSTEM</text>
  <text x="590" y="214" font-family="{FONT_SERIF}" font-size="25" font-style="italic" font-weight="700" fill="{t["ink"]}">{esc(l2["name"])}</text>
  <text x="854" y="212" text-anchor="end" font-family="{FONT_MONO}" font-size="15.5" font-weight="700" fill="{hi}">{float(l2["percent"]):.1f}%</text>
  <text x="590" y="229" font-family="{FONT_SANS}" font-size="10.8" fill="{t["ink_muted"]}">React 19 PWAs, IndexedDB &amp; UI systems</text>

  <rect x="568" y="248" width="311" height="76" rx="14" fill="{t["card_deep"]}" stroke="{t["border_accent"]}" stroke-width="1.05"/>
  <rect x="568" y="263" width="4.5" height="46" rx="2.2" fill="{t["live"]}"/>
  <text x="590" y="272" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" letter-spacing="1.1" fill="{t["live"]}">SHIPPING RECORD</text>
  <text x="590" y="301" font-family="{FONT_SERIF}" font-size="25" font-style="italic" font-weight="700" fill="{t["ink"]}">5+ Projects</text>
  <text x="854" y="299" text-anchor="end" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{t["live"]}">3 LIVE</text>
  <text x="590" y="315" font-family="{FONT_SANS}" font-size="10.8" fill="{t["ink_muted"]}">Production SaaS, IoT, RDBMS &amp; Desktop</text>
</svg>
'''


def render_projects_header(theme_name):
    t = THEMES[theme_name]
    hi = t["accent_bright"] if theme_name == "dark" else t["accent"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="64" viewBox="0 0 880 64" role="img" aria-label="02 Featured Projects">
  <rect x="4" y="10" width="10" height="10" rx="2" fill="{t["accent"]}"/>
  <text x="22" y="20" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.4" fill="{t["accent"]}">02  PROJECTS</text>
  <text x="134" y="20" font-family="{FONT_MONO}" font-size="10.4" fill="{t["ink_muted"]}">gh repo list --pinned</text>
  <text x="4" y="56" font-family="{FONT_SERIF}" font-size="33" font-weight="700" fill="{t["ink"]}">Things I&apos;ve <tspan font-style="italic" fill="{hi}">shipped.</tspan></text>
  <line x1="330" y1="47" x2="876" y2="47" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="876" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="10.4" font-weight="600" fill="{t["ink_muted"]}">CLICK ANY CARD FOR CASE STUDY</text>
</svg>
'''


def render_flow_diagram(flow_steps, x0, y0, t):
    parts = []
    coords = [(x0, y0), (x0 + 162, y0), (x0 + 162, y0 + 78), (x0, y0 + 78)]
    nw, nh = 136, 52
    paths = [
        f"M {x0 + nw} {y0 + 26} H {x0 + 162}",
        f"M {x0 + 162 + nw / 2:.0f} {y0 + nh} V {y0 + 78}",
        f"M {x0 + 162} {y0 + 78 + 26} H {x0 + nw}",
    ]
    for idx, d in enumerate(paths):
        parts.append(f'<path d="{d}" fill="none" stroke="{t["border_accent"]}" stroke-width="1.5" opacity="0.8"/>')
        parts.append(
            f'<circle r="3.4" fill="{t["accent_bright"]}">'
            f'<animateMotion dur="{2.2 + idx * 0.4:.1f}s" repeatCount="indefinite" path="{d}"/>'
            f"</circle>"
        )
    for idx, ((title, sub), (nx, ny)) in enumerate(zip(flow_steps, coords)):
        stroke_c = t["accent_bright"] if idx in (0, 3) else t["border_accent"]
        fill_c = t["card_deep"] if idx == 3 else t["card"]
        parts.append(
            f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="10" fill="{fill_c}" stroke="{stroke_c}" stroke-width="1.15"/>'
            f'<text x="{nx + nw / 2}" y="{ny + 22}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="{t["ink"]}">{esc(title)}</text>'
            f'<text x="{nx + nw / 2}" y="{ny + 39}" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.4" fill="{t["ink_muted"]}">{esc(sub)}</text>'
        )
    return "".join(parts)


def render_project_wide(proj, theme_name):
    t = THEMES[theme_name]
    hi = t["accent_bright"] if theme_name == "dark" else t["accent"]
    w, h = 880, 232
    uid = f"proj8-{proj['slug']}-{theme_name}"
    dot_col = t["live"] if proj["is_live"] else t["accent_bright"]

    kpis_svg = []
    for i, (num, lbl) in enumerate(proj["kpis"]):
        kx = 34 + i * 154
        if i > 0:
            kpis_svg.append(f'<line x1="{kx - 16}" y1="134" x2="{kx - 16}" y2="174" stroke="{t["divider"]}" stroke-width="1"/>')
        kpis_svg.append(
            f'<text x="{kx}" y="158" font-family="{FONT_SERIF}" font-size="25" font-weight="700" fill="{hi}">{esc(num)}</text>'
            f'<text x="{kx}" y="174" font-family="{FONT_MONO}" font-size="9.8" fill="{t["ink_muted"]}">{esc(lbl)}</text>'
        )

    pills = []
    px = 34
    for tag in proj["tags"]:
        pw = max(58, len(tag) * 7.2 + 18)
        pills.append(
            f'<rect x="{px:.1f}" y="189" width="{pw:.1f}" height="24" rx="12" fill="{t["accent_soft"]}" stroke="{t["border_accent"]}" stroke-width="0.9"/>'
            f'<text x="{px + pw / 2:.1f}" y="204.8" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.8" font-weight="700" fill="{t["ink_secondary"]}">{esc(tag)}</text>'
        )
        px += pw + 7

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(proj["title"])} project showcase card">
  <defs>
    <clipPath id="{uid}-clip">
      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18"/>
    </clipPath>
    <linearGradient id="{uid}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t["card"]}"/>
      <stop offset="65%" stop-color="{t["card_tint"]}"/>
      <stop offset="100%" stop-color="{t["card_deep"]}"/>
    </linearGradient>
    <radialGradient id="{uid}-glow" cx="84%" cy="50%" r="44%">
      <stop offset="0%" stop-color="{t["accent_glow"]}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{t["accent_glow"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g clip-path="url(#{uid}-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-bg)"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-glow)"/>
    <rect x="0" y="0" width="5" height="{h}" fill="{t["accent"]}"/>
  </g>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="none" stroke="{t["border_accent"]}" stroke-width="1.1" opacity="0.78"/>

  <text x="34" y="34" font-family="{FONT_MONO}" font-size="10.4" font-weight="700" letter-spacing="1.2" fill="{t["ink_muted"]}">{esc(proj["num"])}  .  {esc(proj["category"])}</text>
  <circle cx="442" cy="30" r="3.6" fill="{dot_col}"/>
  <text x="452" y="34" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="0.8" fill="{dot_col}">{esc(proj["status"])}</text>

  <text x="34" y="74" font-family="{FONT_SERIF}" font-size="34" font-style="italic" font-weight="700" fill="{t["ink"]}">{esc(proj["title"])}</text>
  <text x="34" y="100" font-family="{FONT_SANS}" font-size="13.2" fill="{t["ink_secondary"]}">{esc(proj["desc_lines"][0])}</text>
  <text x="34" y="118" font-family="{FONT_SANS}" font-size="13.2" fill="{t["ink_secondary"]}">{esc(proj["desc_lines"][1])}</text>

  {"".join(kpis_svg)}
  {"".join(pills)}

  <line x1="534" y1="24" x2="534" y2="208" stroke="{t["divider"]}" stroke-width="1"/>
  {render_flow_diagram(proj["flow"], 558, 51, t)}
</svg>
'''


def render_skills_grid(theme_name):
    t = THEMES[theme_name]
    hi = t["accent_bright"] if theme_name == "dark" else t["accent"]
    w, h = 880, 276
    cards = []
    cw, ch, gx, gy = 282, 92, 17, 16
    for idx, (title, line1, line2) in enumerate(SKILL_CARDS):
        col = idx % 3
        row = idx // 3
        cx = col * (cw + gx)
        cy = 74 + row * (ch + gy)
        cards.append(
            f'<rect x="{cx + 0.75:.1f}" y="{cy}" width="{cw - 1.5:.1f}" height="{ch}" rx="14" fill="{t["card_tint"]}" stroke="{t["border"]}" stroke-width="1.15"/>'
            f'<rect x="{cx + 18:.1f}" y="{cy}" width="48" height="3.2" rx="1.6" fill="{t["accent"]}"/>'
            f'<text x="{cx + 20:.1f}" y="{cy + 30}" font-family="{FONT_SERIF}" font-size="17" font-weight="700" fill="{t["ink"]}">{esc(title)}</text>'
            f'<text x="{cx + 20:.1f}" y="{cy + 55}" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" fill="{hi}">{esc(line1)}</text>'
            f'<text x="{cx + 20:.1f}" y="{cy + 74}" font-family="{FONT_SANS}" font-size="11.2" fill="{t["ink_muted"]}">{esc(line2)}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="03 Technical Stack 3x2 grid">
  <rect x="4" y="10" width="10" height="10" rx="2" fill="{t["accent"]}"/>
  <text x="22" y="20" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.4" fill="{t["accent"]}">03  STACK</text>
  <text x="108" y="20" font-family="{FONT_MONO}" font-size="10.4" fill="{t["ink_muted"]}">ls ~/stack | wc -l 24</text>
  <text x="4" y="56" font-family="{FONT_SERIF}" font-size="33" font-weight="700" fill="{t["ink"]}">Tools of the <tspan font-style="italic" fill="{hi}">craft.</tspan></text>
  <line x1="278" y1="47" x2="876" y2="47" stroke="{t["divider"]}" stroke-width="1"/>
  {"".join(cards)}
</svg>
'''


def render_credentials(theme_name):
    """NEW 04 CREDENTIALS section: Education Timeline + IIT/NPTEL & E-Cell Rank 133."""
    t = THEMES[theme_name]
    hi = t["accent_bright"] if theme_name == "dark" else t["accent"]
    w, h = 880, 316

    edu_svg = []
    # Connecting vertical crimson timeline spine
    edu_svg.append(f'<line x1="34" y1="126" x2="34" y2="270" stroke="{t["border_accent"]}" stroke-width="1.5" opacity="0.65"/>')
    for idx, (period, degree, school, score) in enumerate(EDUCATION):
        ey = 122 + idx * 72
        dot_fill = t["accent_bright"] if idx == 0 else t["card"]
        edu_svg.append(
            f'<circle cx="34" cy="{ey + 4}" r="5.5" fill="{dot_fill}" stroke="{t["accent"]}" stroke-width="1.8"/>'
            f'<text x="52" y="{ey}" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{hi}">{esc(period)}</text>'
            f'<text x="404" y="{ey}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" fill="{t["live"] if idx == 0 else t["ink_secondary"]}">{esc(score)}</text>'
            f'<text x="52" y="{ey + 21}" font-family="{FONT_SERIF}" font-size="15.5" font-weight="700" fill="{t["ink"]}">{esc(degree)}</text>'
            f'<text x="52" y="{ey + 39}" font-family="{FONT_SANS}" font-size="11.6" fill="{t["ink_muted"]}">{esc(school)}</text>'
        )

    ms_svg = []
    for idx, (eyebrow, title, detail) in enumerate(MILESTONES):
        my = 76 + idx * 80
        ms_svg.append(
            f'<rect x="448" y="{my}" width="431" height="70" rx="14" fill="{t["card_tint"]}" stroke="{t["border_accent"] if idx < 2 else t["border"]}" stroke-width="1.1"/>'
            f'<rect x="448" y="{my + 16}" width="4" height="38" rx="2" fill="{t["accent"] if idx < 2 else t["live"]}"/>'
            f'<text x="470" y="{my + 22}" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" letter-spacing="1.0" fill="{hi if idx < 2 else t["live"]}">{esc(eyebrow)}</text>'
            f'<text x="470" y="{my + 43}" font-family="{FONT_SERIF}" font-size="17" font-style="italic" font-weight="700" fill="{t["ink"]}">{esc(title)}</text>'
            f'<text x="470" y="{my + 60}" font-family="{FONT_SANS}" font-size="11.4" fill="{t["ink_muted"]}">{esc(detail)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="04 Credentials, Education, Certifications, and Leadership">
  <rect x="4" y="10" width="10" height="10" rx="2" fill="{t["accent"]}"/>
  <text x="22" y="20" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.4" fill="{t["accent"]}">04  CREDENTIALS</text>
  <text x="156" y="20" font-family="{FONT_MONO}" font-size="10.4" fill="{t["ink_muted"]}">cat milestones.log</text>
  <text x="4" y="56" font-family="{FONT_SERIF}" font-size="33" font-weight="700" fill="{t["ink"]}">Education &amp; <tspan font-style="italic" fill="{hi}">honors.</tspan></text>
  <line x1="336" y1="47" x2="876" y2="47" stroke="{t["divider"]}" stroke-width="1"/>

  <rect x="0.75" y="76" width="428" height="230" rx="16" fill="{t["card_tint"]}" stroke="{t["border"]}" stroke-width="1.15"/>
  <text x="26" y="102" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="1.2" fill="{hi}">EDUCATION TIMELINE</text>
  {"".join(edu_svg)}

  {"".join(ms_svg)}
</svg>
'''


def render_commit_log(data, theme_name):
    t = THEMES[theme_name]
    hi = t["accent_bright"] if theme_name == "dark" else t["accent"]
    w, h = 880, 356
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

    x0, y0 = 60, 186
    sq, gap = 12.2, 2.55
    pitch = sq + gap

    day_labels = [
        f'<text x="48" y="{y0 + r * pitch + 10:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.6" fill="{t["ink_muted"]}">{lbl}</text>'
        for r, lbl in ((1, "Mon"), (3, "Wed"), (5, "Fri"))
    ]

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
                    f'<text x="{lx:.1f}" y="{y0 - 10}" font-family="{FONT_MONO}" font-size="10" fill="{t["ink_muted"]}">{esc(dt_obj.strftime("%b"))}</text>'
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
            if lvl >= 3:
                delay = round((c * 0.09 + r * 0.06) % 4.8, 2)
                cells.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2.6" fill="{t["levels"][lvl]}">'
                    f'<animate attributeName="fill" values="{t["levels"][lvl]};{t["accent_bright"]};{t["levels"][lvl]}" dur="4.8s" begin="{delay}s" repeatCount="indefinite"/>'
                    f"</rect>"
                )
            else:
                cells.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2.6" fill="{t["levels"][lvl]}"/>')

    total_contrib = int(data["total_contributions"])
    cur_streak = int(data["current_streak"])
    lng_streak = int(data["longest_streak"])
    best_wd = WEEKDAY_FULL[max(range(7), key=lambda i: weekday_mon_sun[i])]
    day_noun = "day" if active_days == 1 else "days"
    avg_active = total_contrib / max(1, active_days)
    is_sample = bool(data.get("is_sample"))
    status_col = t["preview"] if is_sample else t["live"]
    status_bg = t["preview_bg"] if is_sample else t["live_bg"]
    status_lbl = esc(str(data.get("data_label", "LIVE SYNC")).upper())

    # Honest, clean explanation overlay ONLY when public-only feed is sparse (<10 active days)
    notice_svg = ""
    if not is_sample and active_days < 10 and int(data.get("restricted_contributions") or 0) == 0:
        notice_svg = (
            f'<rect x="76" y="206" width="668" height="62" rx="12" fill="{t["card"]}" stroke="{t["border_accent"]}" stroke-width="1" opacity="0.94"/>'
            f'<rect x="92" y="222" width="8" height="8" rx="2" fill="{t["accent"]}"/>'
            f'<text x="110" y="230" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["ink"]}">Only public activity visible right now ({total_contrib} contributions).</text>'
            f'<text x="110" y="252" font-family="{FONT_SANS}" font-size="11.4" fill="{t["ink_muted"]}">Enable &quot;Include private contributions on my profile&quot; in GitHub Settings (keeps repos private).</text>'
        )

    swatches = []
    sx = 738
    for lvl in range(5):
        swatches.append(f'<rect x="{sx}" y="315" width="11" height="11" rx="2.5" fill="{t["levels"][lvl]}"/>')
        sx += 15

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="05 Commit Log crimson contribution heatmap">
  <defs>
    <clipPath id="cl8-clip-{theme_name}">
      <rect x="{x0}" y="{y0}" width="{visible_weeks * pitch:.1f}" height="{7 * pitch:.1f}" rx="4"/>
    </clipPath>
    <linearGradient id="cl8-wave-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["accent_glow"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["accent_glow"]}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{t["accent_glow"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect x="4" y="10" width="10" height="10" rx="2" fill="{t["accent"]}"/>
  <text x="22" y="20" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.4" fill="{t["accent"]}">05  COMMIT LOG</text>
  <text x="148" y="20" font-family="{FONT_MONO}" font-size="10.4" fill="{t["ink_muted"]}">streak --graph</text>
  <text x="4" y="56" font-family="{FONT_SERIF}" font-size="33" font-weight="700" fill="{t["ink"]}">A year of <tspan font-style="italic" fill="{hi}">building.</tspan></text>
  <line x1="298" y1="47" x2="876" y2="47" stroke="{t["divider"]}" stroke-width="1"/>

  <rect x="0.75" y="74" width="{w - 1.5}" height="278" rx="18" fill="{t["card_tint"]}" stroke="{t["border_accent"]}" stroke-width="1.15"/>

  <text x="34" y="104" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="1.2" fill="{t["ink_muted"]}">COMMIT LOG  .  52-WEEK ACTIVITY</text>
  <text x="34" y="132" font-family="{FONT_SERIF}" font-size="22" font-style="italic" font-weight="700" fill="{t["ink"]}">One square at a time.</text>

  <rect x="34" y="140" width="96" height="18" rx="9" fill="{status_bg}"/>
  <circle cx="46" cy="149" r="2.8" fill="{status_col}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.5s" repeatCount="indefinite"/>
  </circle>
  <text x="55" y="152.3" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" letter-spacing="0.6" fill="{status_col}">{status_lbl}</text>

  <text x="506" y="130" text-anchor="end" font-family="{FONT_SERIF}" font-size="31" font-weight="700" fill="{t["ink"]}">{total_contrib:,}</text>
  <text x="506" y="148" text-anchor="end" font-family="{FONT_MONO}" font-size="9.4" fill="{t["ink_muted"]}">CONTRIBS</text>

  <text x="612" y="130" text-anchor="end" font-family="{FONT_SERIF}" font-size="31" font-weight="700" fill="{hi}">{cur_streak}</text>
  <text x="612" y="148" text-anchor="end" font-family="{FONT_MONO}" font-size="9.4" fill="{t["ink_muted"]}">STREAK</text>

  <text x="724" y="130" text-anchor="end" font-family="{FONT_SERIF}" font-size="31" font-weight="700" fill="{t["ink"]}">{lng_streak}</text>
  <text x="724" y="148" text-anchor="end" font-family="{FONT_MONO}" font-size="9.4" fill="{t["ink_muted"]}">LONGEST</text>

  <text x="844" y="130" text-anchor="end" font-family="{FONT_SERIF}" font-size="31" font-weight="700" fill="{hi}">{active_days}</text>
  <text x="844" y="148" text-anchor="end" font-family="{FONT_MONO}" font-size="9.4" fill="{t["ink_muted"]}">ACTIVE {day_noun.upper()}</text>

  <g>{"".join(month_labels)}</g>
  <g>{"".join(day_labels)}</g>
  <g>{"".join(cells)}</g>
  <g clip-path="url(#cl8-clip-{theme_name})">
    <rect x="-140" y="{y0}" width="140" height="{7 * pitch:.1f}" fill="url(#cl8-wave-{theme_name})">
      <animate attributeName="x" values="-140;880" dur="6.8s" repeatCount="indefinite"/>
    </rect>
  </g>
  {notice_svg}

  <line x1="34" y1="302" x2="846" y2="302" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="34" y="325" font-family="{FONT_MONO}" font-size="10.4" fill="{t["ink_muted"]}">Peak: {max_count} ({esc(peak_date)})   .   Avg: {avg_active:.1f}/day   .   Best: {esc(best_wd)}   .   Private names hidden</text>
  <text x="728" y="325" text-anchor="end" font-family="{FONT_MONO}" font-size="9.6" fill="{t["ink_muted"]}">Less</text>
  {"".join(swatches)}
  <text x="818" y="325" font-family="{FONT_MONO}" font-size="9.6" fill="{t["ink_muted"]}">More</text>
</svg>
'''


def render_glance_footer(data, theme_name):
    t = THEMES[theme_name]
    hi = t["accent_bright"] if theme_name == "dark" else t["accent"]
    w, h = 880, 218
    acts = []
    for idx, item in enumerate((data.get("recent_activity") or [])[:3]):
        ay = 64 + idx * 24
        dt_lbl = sanitize_text(item.get("date", ""), 10)
        txt = sanitize_text(item.get("text", ""), 84)
        acts.append(
            f'<rect x="38" y="{ay - 8}" width="7.5" height="7.5" rx="1.6" fill="{t["accent"] if idx == 0 else t["border_accent"]}"/>'
            f'<text x="58" y="{ay}" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="{hi}">{esc(dt_lbl)}</text>'
            f'<text x="136" y="{ay}" font-family="{FONT_SANS}" font-size="13" fill="{t["ink_secondary"]}">{esc(txt)}</text>'
        )

    seg_blocks = []
    for i in range(54):
        bx = 6 + i * 16.0
        col = t["accent_bright"] if i >= 44 else t["accent"]
        delay = round(i * 0.055, 2)
        seg_blocks.append(
            f'<rect x="{bx:.1f}" y="176" width="12.5" height="12" rx="2.2" fill="{col}">'
            f'<animate attributeName="fill" values="{col};{t["accent_bright"]};{t["levels"][1]};{col}" keyTimes="0;0.2;0.78;1" dur="4.2s" begin="{delay}s" repeatCount="indefinite"/>'
            f"</rect>"
        )

    total_contrib = int(data["total_contributions"])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Recent activity and git push status footer">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="128" rx="18" fill="{t["card_tint"]}" stroke="{t["border"]}" stroke-width="1.15"/>
  <rect x="34" y="23" width="8.5" height="8.5" rx="1.8" fill="{t["accent"]}"/>
  <text x="50" y="32" font-family="{FONT_MONO}" font-size="10.6" font-weight="700" letter-spacing="1.4" fill="{hi}">RECENT ACTIVITY</text>
  <text x="846" y="32" text-anchor="end" font-family="{FONT_MONO}" font-size="9.8" fill="{t["ink_muted"]}">UPDATED {esc(data.get("updated_label", "").upper())}  .  ANONYMIZED</text>
  {"".join(acts)}

  <text x="6" y="162" font-family="{FONT_MONO}" font-size="11.4" font-weight="700" fill="{hi}">$ git push origin main</text>
  <text x="874" y="162" text-anchor="end" font-family="{FONT_MONO}" font-size="10.6" fill="{t["ink_muted"]}">objects: 100% ({total_contrib:,} contributions), done.</text>

  <g>{"".join(seg_blocks)}</g>

  <text x="6" y="210" font-family="{FONT_SERIF}" font-size="14" font-style="italic" font-weight="700" fill="{t["ink"]}">Rahul Kumar Mahato</text>
  <text x="874" y="209" text-anchor="end" font-family="{FONT_MONO}" font-size="10.4" font-weight="700" fill="{t["live"]}">Everyone, is-live.</text>
</svg>
'''


def write_asset(filename, content):
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    path = ASSETS_DIR / filename
    path.write_text(content, encoding="utf-8", newline="\n")
    return path


def fetch_profile_calendar_fallback(username):
    """Fetch anonymous contribution counts from GitHub's public profile calendar HTML.

    Includes anonymous private contributions whenever the user enables
    "Include private contributions on my profile" in GitHub settings, with zero
    private repository names ever exposed.
    """
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "AashishSingh0-profile-generator/8.0"},
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        page = resp.read().decode("utf-8", errors="replace")

    id_to_date = {}
    for m in re.finditer(r'<td\b([^>]+)>', page):
        attrs = m.group(1)
        dm = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', attrs)
        im = re.search(r'id="([^"]+)"', attrs)
        if dm and im:
            id_to_date[im.group(1)] = dm.group(1)

    counts_by_date = {d: 0 for d in id_to_date.values()}
    for m in re.finditer(r'<tool-tip\b[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', page):
        cid, text = m.group(1), m.group(2).strip()
        date_str = id_to_date.get(cid)
        if not date_str:
            continue
        cm = re.match(r"(\d+)\s+contribution", text, re.IGNORECASE)
        counts_by_date[date_str] = int(cm.group(1)) if cm else 0

    days = []
    for date_str in sorted(counts_by_date):
        dt_obj = dt.date.fromisoformat(date_str)
        days.append(
            {
                "date": date_str,
                "count": counts_by_date[date_str],
                "weekday": (dt_obj.weekday() + 1) % 7,
            }
        )
    return days


def merge_anonymous_calendar_if_higher(data, username):
    """If GraphQL token lacked private visibility, adopt higher anonymous profile counts."""
    if os.environ.get("PROFILE_GH_TOKEN"):
        return data
    try:
        anon_days = fetch_profile_calendar_fallback(username)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError):
        return data
    anon_total = sum(d["count"] for d in anon_days)
    if anon_total <= int(data.get("total_contributions") or 0):
        return data
    stats = compute_calendar_stats(anon_days)
    private_delta = max(0, anon_total - int(data.get("total_contributions") or 0))
    data["calendar_days"] = anon_days
    data["total_contributions"] = anon_total
    data["restricted_contributions"] = int(data.get("restricted_contributions") or 0) + private_delta
    data["current_streak"] = stats["current_streak"]
    data["longest_streak"] = stats["longest_streak"]
    data["active_days"] = stats["active_days"]
    data["peak_count"] = stats["peak_count"]
    data["peak_date"] = stats["peak_date"]
    data["weekday_mon_sun"] = stats["weekday_mon_sun"]
    data["best_weekday"] = stats["best_weekday"]
    data["total_days"] = stats["total_days"]
    return data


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
        data = transform_graphql_user(user, username)
        return merge_anonymous_calendar_if_higher(data, username)
    except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError, TimeoutError, json.JSONDecodeError) as exc:
        if strict:
            raise
        print(f"Warning: Live GraphQL fetch failed ({exc}); falling back to sample_data.json.")
        return load_sample_data()


def main():
    parser = argparse.ArgumentParser(description="Generate v8 rich burgundy-crimson GitHub profile SVGs.")
    parser.add_argument("--username", default=os.environ.get("GITHUB_USERNAME", "AashishSingh0"))
    parser.add_argument("--offline", action="store_true", help="Force local sample data without network calls.")
    parser.add_argument("--strict", action="store_true", help="Fail non-zero if live GitHub GraphQL fetch fails.")
    args = parser.parse_args()

    data = resolve_profile_data(args.username, offline=args.offline, strict=args.strict)

    written = []
    for theme in ("light", "dark"):
        written.append(write_asset(f"hero-{theme}.svg", render_hero(data, theme)))
        written.append(write_asset(f"about-{theme}.svg", render_about(data, theme)))
        written.append(write_asset(f"projects-header-{theme}.svg", render_projects_header(theme)))
        for proj in PROJECTS:
            written.append(write_asset(f"project-{proj['slug']}-{theme}.svg", render_project_wide(proj, theme)))
        written.append(write_asset(f"skills-{theme}.svg", render_skills_grid(theme)))
        written.append(write_asset(f"credentials-{theme}.svg", render_credentials(theme)))
        written.append(write_asset(f"commit-log-{theme}.svg", render_commit_log(data, theme)))
        written.append(write_asset(f"glance-footer-{theme}.svg", render_glance_footer(data, theme)))

    mode = "PREVIEW (sample data)" if data.get("is_sample") else "LIVE (GitHub GraphQL)"
    print(f"Generated {len(written)} SVGs in {ASSETS_DIR} using {mode}.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"::error::{exc}", file=sys.stderr)
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
