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

PORTFOLIO_URL = "https://rsrr8799resume.rsrr8799.workers.dev"
PROJECTS_URL = "https://rsrr8799resume.rsrr8799.workers.dev/projects"

FONT_SERIF = "Georgia, 'Times New Roman', serif"
FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

THEMES = {
    "light": {
        "bg": "#FAF7F2",
        "bg_alt": "#F3EEE5",
        "surface": "#FFFDF9",
        "surface_soft": "#F4EFE6",
        "border": "#DFD5C3",
        "border_strong": "#CBBCA2",
        "ink": "#221A13",
        "ink_secondary": "#5C4D3D",
        "ink_muted": "#857563",
        "gold": "#9A7428",
        "gold_bright": "#BA9240",
        "gold_soft": "#ECE1C9",
        "gold_glow": "#D4B162",
        "grid_dot": "#E0D6C4",
        "pill_bg": "#F1E9D8",
        "pill_border": "#D8C6A2",
        "bar_bg": "#EAE2D3",
        "lang_palette": ["#9A7428", "#6B4F2B", "#C29C52", "#463729", "#A88F68", "#7A6A56"],
        # 5-level heatmap palette: top face, left face, right face
        "iso_levels": [
            ("#EDE6DA", "#DDD3C2", "#CFC3B0"),
            ("#E2CCA0", "#CBAF7A", "#B79962"),
            ("#CBA458", "#B08A3F", "#997530"),
            ("#A67D2C", "#8A6520", "#725217"),
            ("#6E4E18", "#583D11", "#442E0B"),
        ],
        "iso_base": "#E3DACB",
        "iso_base_left": "#D5C9B6",
        "iso_base_right": "#C8B9A3",
        "status_live": "#2D6A4F",
        "status_live_bg": "#E6F0EA",
        "status_preview": "#8C6821",
        "status_preview_bg": "#F2E9D5",
    },
    "dark": {
        "bg": "#11100E",
        "bg_alt": "#161411",
        "surface": "#1A1714",
        "surface_soft": "#201C17",
        "border": "#302A21",
        "border_strong": "#443A2C",
        "ink": "#F5EFE4",
        "ink_secondary": "#C9BFA9",
        "ink_muted": "#8F8473",
        "gold": "#D8B76E",
        "gold_bright": "#EBD193",
        "gold_soft": "#292216",
        "gold_glow": "#DFC078",
        "grid_dot": "#26211A",
        "pill_bg": "#231E15",
        "pill_border": "#463A26",
        "bar_bg": "#241F19",
        "lang_palette": ["#E2C278", "#B6934C", "#8C703B", "#D1C1A3", "#6F5D41", "#9B8F7A"],
        "iso_levels": [
            ("#24201A", "#1C1914", "#15130F"),
            ("#544528", "#43361F", "#332917"),
            ("#8A6E35", "#735B2B", "#5D4921"),
            ("#BE9849", "#A17F3B", "#86682F"),
            ("#E8CA7E", "#CBAE64", "#AD914C"),
        ],
        "iso_base": "#1E1B16",
        "iso_base_left": "#171410",
        "iso_base_right": "#12100C",
        "status_live": "#7BC29B",
        "status_live_bg": "#182820",
        "status_preview": "#DFC078",
        "status_preview_bg": "#262015",
    },
}

PROJECTS = [
    {
        "slug": "hajri",
        "index": "01",
        "category": "FULL-STACK & PWA",
        "status": "LIVE APP",
        "title": "Hajri",
        "desc_lines": [
            "Multi-tenant smart attendance and workforce",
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


def sanitize_text(text, max_len=66):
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
    # Start on Sunday 52 weeks back so columns align naturally like GitHub
    days_back = 364 + ((end_date.weekday() + 1) % 7)
    start_date = end_date - dt.timedelta(days=days_back)
    days = []
    cur = start_date
    idx = 0
    while cur <= end_date:
        # Realistic semester / sprint wave with occasional peak bursts
        wave = 0.5 + 0.5 * math.sin(idx / 17.5) * math.cos(idx / 43.0)
        is_weekend = cur.weekday() >= 5
        base_prob = 0.58 if not is_weekend else 0.42
        days_ago = (end_date - cur).days
        # Ensure distinct preview streaks (current=12, longest=24)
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


def compute_streaks(days):
    """Compute current and longest streaks from sorted daily contribution dicts."""
    if not days:
        return 0, 0
    ordered = sorted(days, key=lambda d: d["date"])
    longest = 0
    run = 0
    for d in ordered:
        if d["count"] > 0:
            run += 1
            if run > longest:
                longest = run
        else:
            run = 0

    # Current streak allows today to be 0 if yesterday had activity
    current = 0
    idx = len(ordered) - 1
    if idx >= 0 and ordered[idx]["count"] == 0:
        idx -= 1
    while idx >= 0 and ordered[idx]["count"] > 0:
        current += 1
        idx -= 1
    return current, longest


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
    current_streak, longest_streak = compute_streaks(days)
    total_contrib = sum(d["count"] for d in days)
    data["calendar_days"] = days
    data["total_contributions"] = total_contrib
    data["total_commits"] = max(1, int(total_contrib * 0.86))
    data["current_streak"] = current_streak
    data["longest_streak"] = longest_streak
    data["updated_label"] = format_updated_stamp()
    data["is_sample"] = True
    data["data_label"] = "Preview Data"
    return data


def graphql_request(token, username):
    query = """
    query($login: String!) {
      user(login: $login) {
        login
        name
        publicRepos: repositories(privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) {
          totalCount
        }
        repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false, orderBy: {field: STARGAZERS, direction: DESC}) {
          nodes {
            name
            isPrivate
            stargazerCount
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
          pullRequestContributions(first: 6, orderBy: {field: OCCURRED_AT, direction: DESC}) {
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
          issueContributions(first: 6, orderBy: {field: OCCURRED_AT, direction: DESC}) {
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
            "User-Agent": "AashishSingh0-profile-generator/1.0",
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

    current_streak, longest_streak = compute_streaks(days)
    total_contributions = int(cal.get("totalContributions") or sum(d["count"] for d in days))
    public_commits = int(contrib.get("totalCommitContributions") or 0)
    restricted_count = int(contrib.get("restrictedContributionsCount") or 0)

    public_repos_count = int((user.get("publicRepos") or {}).get("totalCount") or 0)
    repo_nodes = (user.get("repositories") or {}).get("nodes") or []
    total_stars = 0
    lang_bytes = {}
    for repo in repo_nodes:
        # Strict privacy safeguard: ignore any private node defensively
        if repo.get("isPrivate"):
            continue
        total_stars += int(repo.get("stargazerCount") or 0)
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
        # Normalize top-5 sum if there were more than 5 languages
        if len(lang_bytes) > 5:
            shown = sum(item["percent"] for item in languages)
            other_pct = round(max(0.0, 100.0 - shown), 1)
            if other_pct >= 1.0:
                languages.append({"name": "Other", "percent": other_pct})
        languages_source = "GitHub Public"
    else:
        languages = FALLBACK_LANGUAGES
        languages_source = "Portfolio Stack"

    # Build privacy-safe Recent Activity list: NEVER expose private repository names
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
            rname = sanitize_text(repo.get("name") or "public repository", 32)
            noun = "commit" if count == 1 else "commits"
            events.append(
                (
                    occurred,
                    {
                        "date": format_short_date(occurred),
                        "kind": "COMMIT",
                        "text": f"Pushed {count} {noun} to {rname}",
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
            rname = sanitize_text(repo.get("name") or "public repository", 32)
            text = f"Opened a pull request in {rname}"
        events.append(
            (
                occurred,
                {
                    "date": format_short_date(occurred),
                    "kind": "PR",
                    "text": text,
                },
            )
        )

    for node in (contrib.get("issueContributions") or {}).get("nodes") or []:
        iss = node.get("issue") or {}
        repo = iss.get("repository") or {}
        occurred = node.get("occurredAt", "")
        if not occurred:
            continue
        if repo.get("isPrivate") is not False:
            text = "Updated an issue in a private repository"
        else:
            rname = sanitize_text(repo.get("name") or "public repository", 32)
            text = f"Updated an issue in {rname}"
        events.append(
            (
                occurred,
                {
                    "date": format_short_date(occurred),
                    "kind": "ISSUE",
                    "text": text,
                },
            )
        )

    events.sort(key=lambda pair: pair[0], reverse=True)
    recent_activity = [item for _, item in events[:3]]

    if not recent_activity and restricted_count > 0:
        recent_activity.append(
            {
                "date": format_updated_stamp()[:6],
                "kind": "COMMIT",
                "text": f"{restricted_count} private contributions recorded this year",
            }
        )
    if not recent_activity:
        recent_activity = [
            {
                "date": format_updated_stamp()[:6],
                "kind": "SYNC",
                "text": "Connected to GitHub GraphQL profile feed",
            },
            {
                "date": "VTU '27",
                "kind": "FOCUS",
                "text": "Building full-stack platforms, PWAs, and edge IoT systems",
            },
            {
                "date": "LIVE",
                "kind": "SHIP",
                "text": "3 live production apps published on portfolio",
            },
        ]

    # Ensure exactly 3 neat rows in the strip
    fillers = [
        {
            "date": "ACTIVE",
            "kind": "FOCUS",
            "text": "Private repository names are hidden by design",
        },
        {
            "date": "STACK",
            "kind": "SHIP",
            "text": "3 live apps showcased on portfolio",
        },
    ]
    fi = 0
    while len(recent_activity) < 3 and fi < len(fillers):
        recent_activity.append(fillers[fi])
        fi += 1

    return {
        "is_sample": False,
        "data_label": "Live Sync",
        "username": username,
        "display_name": "Rahul Kumar Mahato",
        "subtitle": "Software Engineer | VTU CSE '27 | Bangalore",
        "cgpa": "9.24",
        "projects_count": "5+",
        "live_apps_count": "3",
        "public_repos": public_repos_count,
        "total_stars": total_stars,
        "total_commits": public_commits,
        "restricted_contributions": restricted_count,
        "total_contributions": total_contributions,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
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


def render_hero(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 268
    uid = f"hero-{theme_name}"
    badge_items = [
        ("CGPA 9.24", 104),
        ("5+ Projects", 112),
        ("3 Live Apps", 112),
    ]
    pills_svg = []
    px = 48
    for idx, (label, bw) in enumerate(badge_items):
        delay = f"{0.15 * idx:.2f}s"
        pills_svg.append(
            f'<g class="fade-in" style="animation-delay:{delay}">'
            f'<rect x="{px}" y="206" width="{bw}" height="28" rx="14" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
            f'<text x="{px + bw / 2:.1f}" y="224" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="0.4" fill="{t["gold"]}">{esc(label)}</text>'
            f"</g>"
        )
        px += bw + 10

    # Corner registration ticks
    ticks = (
        f'<path d="M18 32 V18 H32 M848 18 H862 V32 M18 236 V250 H32 M848 250 H862 V236" '
        f'fill="none" stroke="{t["gold"]}" stroke-width="1.2" opacity="0.42"/>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Rahul Kumar Mahato, Software Engineer, VTU CSE 27, Bangalore">
  <defs>
    <clipPath id="{uid}-clip">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18"/>
    </clipPath>
    <pattern id="{uid}-dots" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="{t["grid_dot"]}"/>
    </pattern>
    <radialGradient id="{uid}-glow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["gold_glow"]}" stop-opacity="0.28"/>
      <stop offset="60%" stop-color="{t["gold_glow"]}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{t["gold_glow"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-bar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["gold"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["gold_bright"]}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{t["gold"]}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .fade-in {{
        animation: heroFade 0.8s ease-out both;
      }}
      @keyframes heroFade {{
        from {{ opacity: 0.92; transform: translateY(2px); }}
        to {{ opacity: 1; transform: translateY(0); }}
      }}
    </style>
  </defs>

  <g clip-path="url(#{uid}-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{t["bg"]}"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-dots)" opacity="0.65"/>

    <!-- Subtle vertical editorial hairline -->
    <line x1="600" y1="24" x2="600" y2="244" stroke="{t["border"]}" stroke-width="1" opacity="0.6"/>

    <!-- Ambient glow behind kinetic emblem -->
    <circle cx="738" cy="134" r="138" fill="url(#{uid}-glow)">
      <animate attributeName="opacity" values="0.65;1;0.65" dur="6.5s" repeatCount="indefinite"/>
    </circle>

    <!-- Bottom animated gold hairline -->
    <rect x="-260" y="{h - 4}" width="260" height="3" fill="url(#{uid}-bar)">
      <animate attributeName="x" values="-260;880" dur="7s" repeatCount="indefinite"/>
    </rect>
  </g>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>
  {ticks}

  <!-- Eyebrow pill -->
  <g class="fade-in">
    <rect x="48" y="42" width="234" height="24" rx="12" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
    <circle cx="63" cy="54" r="3.5" fill="{t["gold"]}">
      <animate attributeName="opacity" values="1;0.35;1" dur="2.8s" repeatCount="indefinite"/>
    </circle>
    <text x="75" y="58" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" letter-spacing="1.2" fill="{t["ink_secondary"]}">PROFILE  |  @{esc(data["username"].upper())}</text>
  </g>

  <!-- Hero display name -->
  <text x="48" y="120" font-family="{FONT_SERIF}" font-size="44" font-weight="700" letter-spacing="-0.6" fill="{t["ink"]}">{esc(data["display_name"])}</text>

  <!-- Editorial accent rule -->
  <rect x="48" y="136" width="66" height="2.2" rx="1.1" fill="{t["gold"]}">
    <animate attributeName="width" values="52;88;52" dur="5.2s" repeatCount="indefinite"/>
  </rect>
  <circle cx="144" cy="137.1" r="1.8" fill="{t["gold_bright"]}" opacity="0.7"/>

  <!-- Subtitle -->
  <text x="48" y="166" font-family="{FONT_SANS}" font-size="16" font-weight="500" letter-spacing="0.15" fill="{t["ink_secondary"]}">{esc(data["subtitle"])}</text>
  <text x="48" y="188" font-family="{FONT_SANS}" font-size="12.2" letter-spacing="0.2" fill="{t["ink_muted"]}">Full-Stack Cloud Platforms  |  Offline-First PWAs  |  Edge IoT &amp; Applied ML</text>

  <!-- Metric badges -->
  {"".join(pills_svg)}

  <!-- Right-side kinetic geometric vector emblem -->
  <g transform="translate(738, 134)">
    <!-- Compass ticks -->
    <g stroke="{t["gold"]}" stroke-width="1" opacity="0.45">
      <line x1="0" y1="-98" x2="0" y2="-90"/>
      <line x1="0" y1="90" x2="0" y2="98"/>
      <line x1="-98" y1="0" x2="-90" y2="0"/>
      <line x1="90" y1="0" x2="98" y2="0"/>
    </g>

    <!-- Outer dashed rotating orbit -->
    <g>
      <circle r="84" fill="none" stroke="{t["gold"]}" stroke-width="1" stroke-dasharray="3 7" opacity="0.55"/>
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="44s" repeatCount="indefinite"/>
    </g>

    <!-- Middle counter-rotating ring with satellite nodes -->
    <g>
      <circle r="62" fill="none" stroke="{t["border_strong"]}" stroke-width="1" opacity="0.9"/>
      <circle cx="62" cy="0" r="3.2" fill="{t["gold_bright"]}"/>
      <circle cx="-44" cy="-43.7" r="2.2" fill="{t["gold"]}" opacity="0.7"/>
      <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="28s" repeatCount="indefinite"/>
    </g>

    <!-- Tilted ellipse orbital path -->
    <g transform="rotate(-24)">
      <ellipse rx="72" ry="24" fill="none" stroke="{t["gold"]}" stroke-width="0.9" opacity="0.38"/>
      <circle r="2.8" fill="{t["gold_bright"]}">
        <animateMotion dur="9s" repeatCount="indefinite" path="M -72 0 A 72 24 0 1 0 72 0 A 72 24 0 1 0 -72 0"/>
      </circle>
    </g>

    <!-- Central isometric architectural diamond -->
    <g>
      <polygon points="0,-32 28,-16 0,0 -28,-16" fill="{t["gold_soft"]}" stroke="{t["gold"]}" stroke-width="1.3"/>
      <polygon points="-28,-16 0,0 0,32 -28,16" fill="{t["surface"]}" stroke="{t["gold"]}" stroke-width="1.2" opacity="0.95"/>
      <polygon points="28,-16 0,0 0,32 28,16" fill="{t["bg_alt"]}" stroke="{t["gold"]}" stroke-width="1.2" opacity="0.95"/>
      <polygon points="0,-16 14,-8 0,0 -14,-8" fill="{t["gold"]}" opacity="0.22"/>
      <circle cx="0" cy="0" r="3.6" fill="{t["gold_bright"]}">
        <animate attributeName="r" values="3.1;4.4;3.1" dur="3.6s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.8;1;0.8" dur="3.6s" repeatCount="indefinite"/>
      </circle>
      <animateTransform attributeName="transform" type="translate" values="0,-2;0,3;0,-2" dur="5.8s" repeatCount="indefinite"/>
    </g>

    <text x="0" y="114" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.2" letter-spacing="1.6" fill="{t["ink_muted"]}">EST. 2022  |  BLR</text>
  </g>
</svg>
'''


def build_sparkline_svg(days, x, y, width, height, t):
    """Build a crisp 12-week weekly-totals sparkline inside the metrics tile."""
    recent = days[-84:] if len(days) >= 84 else days
    buckets = []
    chunk = max(1, math.ceil(len(recent) / 12))
    for i in range(0, len(recent), chunk):
        buckets.append(sum(d["count"] for d in recent[i : i + chunk]))
    if len(buckets) < 2:
        buckets = [2, 4, 3, 6, 5, 8]
    vmax = max(buckets) or 1
    step_x = width / max(1, len(buckets) - 1)
    pts = []
    for i, val in enumerate(buckets):
        px = x + i * step_x
        py = y + height - (val / vmax) * (height - 8) - 2
        pts.append((px, py))
    line_d = " ".join(f"{'M' if i == 0 else 'L'} {px:.1f} {py:.1f}" for i, (px, py) in enumerate(pts))
    area_d = f"{line_d} L {pts[-1][0]:.1f} {y + height:.1f} L {pts[0][0]:.1f} {y + height:.1f} Z"
    last_x, last_y = pts[-1]
    return (
        f'<path d="{area_d}" fill="{t["gold"]}" opacity="0.14"/>'
        f'<path d="{line_d}" fill="none" stroke="{t["gold"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="3.4" fill="{t["gold_bright"]}">'
        f'<animate attributeName="r" values="3.0;4.6;3.0" dur="3s" repeatCount="indefinite"/>'
        f"</circle>"
    )


def render_bento(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 404
    uid = f"bento-{theme_name}"
    is_sample = bool(data.get("is_sample"))
    status_color = t["status_preview"] if is_sample else t["status_live"]
    status_bg = t["status_preview_bg"] if is_sample else t["status_live_bg"]
    status_text = esc(data.get("data_label", "Live Sync").upper())

    total_contrib = int(data["total_contributions"])
    total_commits = int(data["total_commits"])
    restricted = int(data.get("restricted_contributions") or 0)
    if restricted > 0:
        commit_sub = f"Public commits: {total_commits:,}  |  Private: {restricted:,}"
        repo_caption = "Private repo names hidden"
    else:
        commit_sub = f"Commits recorded: {total_commits:,}"
        repo_caption = "Non-fork public repos"

    spark_svg = build_sparkline_svg(data.get("calendar_days", []), 218, 92, 126, 46, t)

    # Stacked language bar
    langs = data.get("languages") or FALLBACK_LANGUAGES
    langs = langs[:6]
    bar_x, bar_y, bar_w, bar_h = 44, 214, 438, 12
    bar_segments = []
    cur_x = bar_x
    total_pct = sum(float(l["percent"]) for l in langs) or 100.0
    for idx, lang in enumerate(langs):
        seg_w = (float(lang["percent"]) / total_pct) * bar_w
        if idx == len(langs) - 1:
            seg_w = max(0.0, (bar_x + bar_w) - cur_x)
        color = t["lang_palette"][idx % len(t["lang_palette"])]
        bar_segments.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{seg_w + 0.4:.1f}" height="{bar_h}" fill="{color}"/>'
        )
        cur_x += seg_w

    # Compact 3-column language legend (2 rows max)
    legend_svg = []
    for idx, lang in enumerate(langs):
        col = idx % 3
        row = idx // 3
        lx = 44 + col * 149
        ly = 248 + row * 22
        color = t["lang_palette"][idx % len(t["lang_palette"])]
        name = sanitize_text(lang["name"], 13)
        pct = f"{float(lang['percent']):.1f}%"
        legend_svg.append(
            f'<g>'
            f'<circle cx="{lx + 4}" cy="{ly - 3.5}" r="4" fill="{color}"/>'
            f'<text x="{lx + 14}" y="{ly}" font-family="{FONT_SANS}" font-size="11.2" font-weight="500" fill="{t["ink"]}">{esc(name)}</text>'
            f'<text x="{lx + 140}" y="{ly}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.4" fill="{t["ink_muted"]}">{esc(pct)}</text>'
            f"</g>"
        )

    # Academic / delivery snapshot 2x2 inside Tile E
    highlights = data.get("highlights") or []
    snap_svg = []
    for idx, item in enumerate(highlights[:4]):
        col = idx % 2
        row = idx // 2
        sx = 534 + col * 160
        sy = 216 + row * 40
        snap_svg.append(
            f'<g>'
            f'<text x="{sx}" y="{sy}" font-family="{FONT_MONO}" font-size="9.2" letter-spacing="0.8" fill="{t["ink_muted"]}">{esc(item["label"].upper())}</text>'
            f'<text x="{sx}" y="{sy + 18}" font-family="{FONT_SERIF}" font-size="16" font-weight="700" fill="{t["ink"]}">{esc(item["value"])}</text>'
            f"</g>"
        )

    # Recent activity rows (strictly sanitized)
    activity = data.get("recent_activity") or []
    act_svg = []
    for idx, item in enumerate(activity[:3]):
        ry = 326 + idx * 22
        date_txt = sanitize_text(item.get("date", ""), 10)
        kind_txt = sanitize_text(item.get("kind", "EVENT"), 8).upper()
        body_txt = sanitize_text(item.get("text", ""), 74)
        act_svg.append(
            f'<g>'
            f'<text x="44" y="{ry}" font-family="{FONT_MONO}" font-size="10.2" fill="{t["ink_muted"]}">{esc(date_txt)}</text>'
            f'<rect x="114" y="{ry - 10.5}" width="54" height="14.5" rx="4" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.8"/>'
            f'<text x="141" y="{ry - 0.3}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.6" font-weight="600" letter-spacing="0.5" fill="{t["gold"]}">{esc(kind_txt)}</text>'
            f'<text x="182" y="{ry}" font-family="{FONT_SANS}" font-size="11.6" fill="{t["ink_secondary"]}">{esc(body_txt)}</text>'
            f"</g>"
        )
        if idx < 2:
            act_svg.append(
                f'<line x1="44" y1="{ry + 7}" x2="836" y2="{ry + 7}" stroke="{t["border"]}" stroke-width="0.7" opacity="0.6"/>'
            )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub engineering metrics, top languages, and recent activity">
  <defs>
    <clipPath id="{uid}-bar-clip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6"/>
    </clipPath>
  </defs>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>

  <!-- Section header -->
  <text x="24" y="32" font-family="{FONT_MONO}" font-size="10.4" font-weight="600" letter-spacing="1.6" fill="{t["gold"]}">ENGINEERING METRICS</text>
  <text x="196" y="32" font-family="{FONT_SANS}" font-size="11.2" fill="{t["ink_muted"]}">Updated {esc(data.get("updated_label", ""))}</text>

  <rect x="744" y="16" width="112" height="22" rx="11" fill="{status_bg}" stroke="{status_color}" stroke-width="0.8" opacity="0.95"/>
  <circle cx="758" cy="27" r="3" fill="{status_color}">
    <animate attributeName="opacity" values="1;0.4;1" dur="2.6s" repeatCount="indefinite"/>
  </circle>
  <text x="767" y="30.5" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" letter-spacing="0.8" fill="{status_color}">{status_text}</text>

  <!-- Row 1 Tile A: Contributions & Commits + Sparkline -->
  <rect x="24" y="50" width="344" height="114" rx="13" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="44" y="74" font-family="{FONT_MONO}" font-size="9.6" font-weight="600" letter-spacing="1.1" fill="{t["ink_muted"]}">CONTRIBUTIONS (1Y)</text>
  <text x="44" y="122" font-family="{FONT_SERIF}" font-size="40" font-weight="700" fill="{t["ink"]}">{total_contrib:,}</text>
  <text x="44" y="146" font-family="{FONT_SANS}" font-size="11.4" fill="{t["ink_secondary"]}">{esc(commit_sub)}</text>
  {spark_svg}
  <text x="344" y="74" text-anchor="end" font-family="{FONT_MONO}" font-size="8.8" letter-spacing="0.6" fill="{t["gold"]}">12W TREND</text>

  <!-- Row 1 Tile B: Streaks -->
  <rect x="380" y="50" width="238" height="114" rx="13" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="400" y="74" font-family="{FONT_MONO}" font-size="9.6" font-weight="600" letter-spacing="1.1" fill="{t["ink_muted"]}">CODING STREAK</text>
  <text x="400" y="118" font-family="{FONT_SERIF}" font-size="34" font-weight="700" fill="{t["ink"]}">{int(data["current_streak"])}</text>
  <text x="400" y="135" font-family="{FONT_SANS}" font-size="10.8" fill="{t["ink_secondary"]}">Current days</text>
  <line x1="498" y1="86" x2="498" y2="144" stroke="{t["border"]}" stroke-width="1"/>
  <text x="516" y="118" font-family="{FONT_SERIF}" font-size="34" font-weight="700" fill="{t["gold"]}">{int(data["longest_streak"])}</text>
  <text x="516" y="135" font-family="{FONT_SANS}" font-size="10.8" fill="{t["ink_secondary"]}">Longest days</text>
  <text x="400" y="152" font-family="{FONT_MONO}" font-size="8.8" fill="{t["ink_muted"]}">Daily UTC contribution window</text>

  <!-- Row 1 Tile C: Repos & Stars -->
  <rect x="630" y="50" width="226" height="114" rx="13" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="650" y="74" font-family="{FONT_MONO}" font-size="9.6" font-weight="600" letter-spacing="1.1" fill="{t["ink_muted"]}">OPEN SOURCE</text>
  <text x="650" y="118" font-family="{FONT_SERIF}" font-size="34" font-weight="700" fill="{t["ink"]}">{int(data["public_repos"])}</text>
  <text x="650" y="135" font-family="{FONT_SANS}" font-size="10.8" fill="{t["ink_secondary"]}">Public repos</text>
  <line x1="742" y1="86" x2="742" y2="144" stroke="{t["border"]}" stroke-width="1"/>
  <text x="760" y="118" font-family="{FONT_SERIF}" font-size="34" font-weight="700" fill="{t["gold"]}">{int(data["total_stars"])}</text>
  <text x="760" y="135" font-family="{FONT_SANS}" font-size="10.8" fill="{t["ink_secondary"]}">Total stars</text>
  <text x="650" y="152" font-family="{FONT_MONO}" font-size="8.8" fill="{t["ink_muted"]}">{esc(repo_caption)}</text>

  <!-- Row 2 Tile D: Top Languages -->
  <rect x="24" y="176" width="478" height="106" rx="13" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="44" y="199" font-family="{FONT_MONO}" font-size="9.6" font-weight="600" letter-spacing="1.1" fill="{t["ink_muted"]}">TOP LANGUAGES</text>
  <text x="482" y="199" text-anchor="end" font-family="{FONT_MONO}" font-size="9" letter-spacing="0.6" fill="{t["gold"]}">{esc(data.get("languages_source", "Portfolio Stack").upper())}</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="{t["bar_bg"]}"/>
  <g clip-path="url(#{uid}-bar-clip)">
    {"".join(bar_segments)}
  </g>
  {"".join(legend_svg)}

  <!-- Row 2 Tile E: Academic & Delivery Snapshot -->
  <rect x="514" y="176" width="342" height="106" rx="13" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="534" y="199" font-family="{FONT_MONO}" font-size="9.6" font-weight="600" letter-spacing="1.1" fill="{t["ink_muted"]}">PROFILE SNAPSHOT</text>
  <line x1="674" y1="212" x2="674" y2="266" stroke="{t["border"]}" stroke-width="0.9" opacity="0.7"/>
  {"".join(snap_svg)}

  <!-- Row 3: Auto-updated Recent Activity strip -->
  <rect x="24" y="294" width="832" height="90" rx="13" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="44" y="311" font-family="{FONT_MONO}" font-size="9.2" font-weight="600" letter-spacing="1.2" fill="{t["gold"]}">RECENT ACTIVITY</text>
  <text x="836" y="311" text-anchor="end" font-family="{FONT_MONO}" font-size="8.6" letter-spacing="0.5" fill="{t["ink_muted"]}">AUTO-UPDATED  |  PRIVATE NAMES NEVER DISPLAYED</text>
  {"".join(act_svg)}
</svg>
'''


def render_project_glyph(kind, t):
    """Minimal bespoke domain diagram positioned cleanly at top-right of each project card."""
    if kind == "geofence":
        return f'''<g transform="translate(362, 88)">
    <circle r="30" fill="none" stroke="{t["gold"]}" stroke-width="0.9" stroke-dasharray="3 4" opacity="0.5"/>
    <circle r="19" fill="{t["gold"]}" fill-opacity="0.08" stroke="{t["gold"]}" stroke-width="1.1" opacity="0.8"/>
    <circle r="8" fill="none" stroke="{t["gold_bright"]}" stroke-width="1.1">
      <animate attributeName="r" values="6;27;6" dur="4s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.85;0.08;0.85" dur="4s" repeatCount="indefinite"/>
    </circle>
    <circle r="4" fill="{t["gold_bright"]}"/>
    <line x1="-34" y1="0" x2="-24" y2="0" stroke="{t["border_strong"]}" stroke-width="0.9"/>
    <line x1="24" y1="0" x2="34" y2="0" stroke="{t["border_strong"]}" stroke-width="0.9"/>
  </g>'''
    if kind == "sensor":
        return f'''<g transform="translate(324, 58)">
    <rect x="0" y="0" width="76" height="58" rx="8" fill="{t["bg_alt"]}" stroke="{t["border"]}" stroke-width="1"/>
    <polyline points="8,36 20,36 26,18 34,44 43,24 52,32 68,32" fill="none" stroke="{t["gold"]}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="26" cy="18" r="2.6" fill="{t["gold_bright"]}">
      <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="43" cy="24" r="2.2" fill="{t["gold"]}"/>
    <line x1="10" y1="49" x2="38" y2="49" stroke="{t["border_strong"]}" stroke-width="1.2" stroke-linecap="round"/>
    <circle cx="64" cy="49" r="2.2" fill="{t["gold_bright"]}" opacity="0.85"/>
  </g>'''
    if kind == "schema":
        return f'''<g transform="translate(324, 58)">
    <rect x="2" y="2" width="30" height="22" rx="4" fill="{t["bg_alt"]}" stroke="{t["gold"]}" stroke-width="1.1"/>
    <line x1="6" y1="9" x2="28" y2="9" stroke="{t["gold"]}" stroke-width="1" opacity="0.65"/>
    <line x1="6" y1="15" x2="21" y2="15" stroke="{t["ink_muted"]}" stroke-width="1" opacity="0.7"/>
    <rect x="44" y="2" width="30" height="22" rx="4" fill="{t["bg_alt"]}" stroke="{t["border_strong"]}" stroke-width="1.1"/>
    <line x1="48" y1="9" x2="70" y2="9" stroke="{t["gold"]}" stroke-width="1" opacity="0.65"/>
    <line x1="48" y1="15" x2="64" y2="15" stroke="{t["ink_muted"]}" stroke-width="1" opacity="0.7"/>
    <rect x="23" y="34" width="30" height="22" rx="4" fill="{t["gold_soft"]}" stroke="{t["gold"]}" stroke-width="1.1"/>
    <line x1="27" y1="41" x2="49" y2="41" stroke="{t["gold"]}" stroke-width="1" opacity="0.75"/>
    <line x1="27" y1="47" x2="43" y2="47" stroke="{t["ink_secondary"]}" stroke-width="1" opacity="0.7"/>
    <path d="M17 24 V30 H38 V34 M59 24 V30 H38" fill="none" stroke="{t["gold"]}" stroke-width="1" opacity="0.75"/>
  </g>'''
    # mvc
    return f'''<g transform="translate(324, 58)">
    <rect x="0" y="2" width="76" height="16" rx="4" fill="{t["bg_alt"]}" stroke="{t["gold"]}" stroke-width="1.1"/>
    <circle cx="9" cy="10" r="2.2" fill="{t["gold"]}"/>
    <rect x="17" y="8" width="44" height="4" rx="2" fill="{t["gold"]}" opacity="0.35"/>
    <rect x="0" y="23" width="35" height="32" rx="4" fill="{t["bg_alt"]}" stroke="{t["border_strong"]}" stroke-width="1"/>
    <rect x="41" y="23" width="35" height="32" rx="4" fill="{t["gold_soft"]}" stroke="{t["gold"]}" stroke-width="1"/>
    <line x1="7" y1="33" x2="28" y2="33" stroke="{t["ink_muted"]}" stroke-width="1.3" stroke-linecap="round"/>
    <line x1="7" y1="41" x2="23" y2="41" stroke="{t["ink_muted"]}" stroke-width="1.3" stroke-linecap="round"/>
    <rect x="48" y="32" width="21" height="4.5" rx="2" fill="{t["gold"]}"/>
    <rect x="48" y="42" width="14" height="4.5" rx="2" fill="{t["gold_bright"]}" opacity="0.65">
      <animate attributeName="width" values="10;21;10" dur="3.8s" repeatCount="indefinite"/>
    </rect>
  </g>'''


def render_project_card(proj, theme_name):
    t = THEMES[theme_name]
    w, h = 432, 206
    pills = []
    px = 24
    for tag in proj["tags"]:
        pw = max(62, len(tag) * 7.2 + 20)
        pills.append(
            f'<rect x="{px:.1f}" y="162" width="{pw:.1f}" height="24" rx="6" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.9"/>'
            f'<text x="{px + pw / 2:.1f}" y="177.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.6" font-weight="600" fill="{t["ink_secondary"]}">{esc(tag)}</text>'
        )
        px += pw + 7

    status_w = max(72, len(proj["status"]) * 6.8 + 18)
    status_x = w - 24 - status_w

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(proj["title"])} project card">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  <rect x="24" y="0.75" width="52" height="2.6" rx="1.3" fill="{t["gold"]}"/>

  <!-- Eyebrow & Status -->
  <text x="24" y="32" font-family="{FONT_MONO}" font-size="9.6" font-weight="600" letter-spacing="1.1" fill="{t["gold"]}">{esc(proj["index"])}  |  {esc(proj["category"])}</text>
  <rect x="{status_x:.1f}" y="17" width="{status_w:.1f}" height="21" rx="10.5" fill="{t["surface"]}" stroke="{t["gold"]}" stroke-width="0.85" opacity="0.95"/>
  <text x="{status_x + status_w / 2:.1f}" y="30.6" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" letter-spacing="0.8" fill="{t["gold"]}">{esc(proj["status"])}</text>

  <!-- Title and description -->
  <text x="24" y="70" font-family="{FONT_SERIF}" font-size="22" font-weight="700" fill="{t["ink"]}">{esc(proj["title"])}</text>
  <text x="24" y="94" font-family="{FONT_SANS}" font-size="11.8" fill="{t["ink_secondary"]}">{esc(proj["desc_lines"][0])}</text>
  <text x="24" y="112" font-family="{FONT_SANS}" font-size="11.8" fill="{t["ink_secondary"]}">{esc(proj["desc_lines"][1])}</text>

  <!-- Domain micro-diagram -->
  <g transform="translate(8, 0)">
    {render_project_glyph(proj["kind"], t)}
  </g>

  <!-- Key metric -->
  <line x1="24" y1="128" x2="{w - 24}" y2="128" stroke="{t["border"]}" stroke-width="0.9"/>
  <text x="24" y="148" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" letter-spacing="0.3" fill="{t["gold"]}">{esc(proj["metric"])}</text>

  <!-- Tech pills and quiet CTA text -->
  {"".join(pills)}
  <text x="{w - 24}" y="177.5" text-anchor="end" font-family="{FONT_MONO}" font-size="9.4" font-weight="600" letter-spacing="0.4" fill="{t["ink_muted"]}">Case Study</text>
</svg>
'''


def render_contrib_3d(data, theme_name):
    """Render a mathematically centered 52-week 3D isometric contribution cityscape."""
    t = THEMES[theme_name]
    w, h = 880, 412
    days = sorted(data.get("calendar_days") or [], key=lambda d: d["date"])
    if not days:
        days = build_sample_calendar(dt.date.today())

    # Organize into week columns (0..N-1) and weekday rows (0=Sun..6=Sat)
    first_date = dt.date.fromisoformat(days[0]["date"])
    # Align grid start to Sunday
    grid_start = first_date - dt.timedelta(days=(first_date.weekday() + 1) % 7)
    cell_map = {}
    max_week = 0
    max_count = 0
    active_days = 0
    peak_date = ""
    for d in days:
        cur = dt.date.fromisoformat(d["date"])
        delta = (cur - grid_start).days
        wk = delta // 7
        dow = delta % 7
        cnt = int(d["count"])
        cell_map[(wk, dow)] = (cnt, cur)
        if wk > max_week:
            max_week = wk
        if cnt > 0:
            active_days += 1
        if cnt > max_count:
            max_count = cnt
            peak_date = cur.strftime("%b %d").replace(" 0", " ")

    num_weeks = max_week + 1
    # Limit to last 53 columns for clean aspect ratio
    start_wk = max(0, num_weeks - 53)
    visible_weeks = num_weeks - start_wk

    # Wider, sleeker oblique-isometric camera angle so 52 weeks fill the card richly
    dx = 12.8
    dy = 4.35

    def proj_xy(col, row, z=0.0):
        x = col * dx - row * (dx * 0.92)
        y = col * dy + row * (dy * 1.65) - z
        return x, y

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
        return 6.0 + math.sqrt(cnt / max(1, max_count)) * 42.0

    # Pre-compute bounds across base plinth and all tower tops
    min_x = float("inf")
    max_x = float("-inf")
    min_y = float("inf")
    max_y = float("-inf")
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

    # Fit inside drawable interior box with clean headroom for beacons and apron for month labels
    box_x, box_y, box_w, box_h = 34.0, 84.0, 812.0, 268.0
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

    # Subtle inset plinth slab underneath the whole calendar
    pad = 0.35
    slab_d = 9.0
    b_top = [pt(-pad, -pad, 0), pt(visible_weeks + pad, -pad, 0), pt(visible_weeks + pad, 7 + pad, 0), pt(-pad, 7 + pad, 0)]
    b_left = [pt(-pad, 7 + pad, 0), pt(visible_weeks + pad, 7 + pad, 0), pt(visible_weeks + pad, 7 + pad, -slab_d), pt(-pad, 7 + pad, -slab_d)]
    b_right = [pt(visible_weeks + pad, -pad, 0), pt(visible_weeks + pad, 7 + pad, 0), pt(visible_weeks + pad, 7 + pad, -slab_d), pt(visible_weeks + pad, -pad, -slab_d)]

    polys = [
        f'<polygon points="{fmt_pts(b_left)}" fill="{t["iso_base_left"]}" stroke="{t["border"]}" stroke-width="0.6"/>',
        f'<polygon points="{fmt_pts(b_right)}" fill="{t["iso_base_right"]}" stroke="{t["border"]}" stroke-width="0.6"/>',
        f'<polygon points="{fmt_pts(b_top)}" fill="{t["iso_base"]}" stroke="{t["border"]}" stroke-width="0.6"/>',
    ]

    # Small gap factor so each bar feels architecturally distinct
    g = 0.11
    peak_coords = []
    # Painter's algorithm: sort back-to-front by (col + row)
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
            sw = "0.45" if lvl == 4 else "0.28"
            polys.append(
                f'<polygon points="{fmt_pts([p00t, p10t, p11t, p01t])}" fill="{top_col}" stroke="{stroke}" stroke-width="{sw}"/>'
            )
            if cnt > 0 and cnt == max_count and len(peak_coords) < 2:
                cx = (p00t[0] + p11t[0]) / 2.0
                cy = (p00t[1] + p11t[1]) / 2.0
                peak_coords.append((cx, cy))

    # Subtle animated beacon halo above peak tower(s)
    beacons = []
    for cx, cy in peak_coords:
        beacons.append(
            f'<g>'
            f'<circle cx="{cx:.1f}" cy="{cy - 8:.1f}" r="4.5" fill="none" stroke="{t["gold_bright"]}" stroke-width="1">'
            f'<animate attributeName="r" values="2.5;10;2.5" dur="3.4s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0.9;0.05;0.9" dur="3.4s" repeatCount="indefinite"/>'
            f"</circle>"
            f'<circle cx="{cx:.1f}" cy="{cy - 8:.1f}" r="2.2" fill="{t["gold_bright"]}"/>'
            f"</g>"
        )

    # Month labels anchored cleanly below the front-left plinth apron (never occluded by bars)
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

    # Legend swatches
    swatches = []
    sx = 736
    for lvl in range(5):
        swatches.append(
            f'<rect x="{sx}" y="27" width="12" height="12" rx="3" fill="{t["iso_levels"][lvl][0]}" stroke="{t["border"]}" stroke-width="0.6"/>'
        )
        sx += 16

    total_contrib = int(data["total_contributions"])
    avg_active = total_contrib / max(1, active_days)
    start_lbl = dt.date.fromisoformat(days[0]["date"]).strftime("%b %Y")
    end_lbl = dt.date.fromisoformat(days[-1]["date"]).strftime("%b %Y")
    peak_note = f"Peak day: {max_count} ({peak_date})" if peak_date else "Peak day: 0"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="3D isometric GitHub contribution calendar showing {total_contrib} contributions">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>

  <!-- Header -->
  <text x="28" y="34" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" letter-spacing="1.6" fill="{t["gold"]}">CONTRIBUTION LANDSCAPE</text>
  <text x="28" y="64" font-family="{FONT_SERIF}" font-size="24" font-weight="700" fill="{t["ink"]}">{total_contrib:,} contributions</text>
  <text x="256" y="63" font-family="{FONT_SANS}" font-size="12" fill="{t["ink_muted"]}">52-week isometric activity map</text>

  <!-- Legend & Peak pill -->
  <text x="728" y="37" text-anchor="end" font-family="{FONT_MONO}" font-size="9.4" fill="{t["ink_muted"]}">LESS</text>
  {"".join(swatches)}
  <text x="822" y="37" font-family="{FONT_MONO}" font-size="9.4" fill="{t["ink_muted"]}">MORE</text>

  <rect x="656" y="48" width="196" height="22" rx="11" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="0.9"/>
  <text x="754" y="62.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.4" font-weight="600" fill="{t["gold"]}">{esc(peak_note)}</text>

  <!-- Isometric month markers -->
  <g>
    {"".join(month_labels)}
  </g>

  <!-- 3D Isometric Bars -->
  <g>
    {"".join(polys)}
  </g>

  <!-- Peak day beacon -->
  {"".join(beacons)}

  <!-- Footer stats bar -->
  <line x1="28" y1="376" x2="{w - 28}" y2="376" stroke="{t["border"]}" stroke-width="0.8"/>
  <text x="28" y="395" font-family="{FONT_MONO}" font-size="9.8" fill="{t["ink_muted"]}">{esc(start_lbl)} to {esc(end_lbl)}</text>
  <text x="{w / 2:.1f}" y="395" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.8" fill="{t["ink_secondary"]}">Active days: {active_days}  |  Avg per active day: {avg_active:.1f}</text>
  <text x="{w - 28}" y="395" text-anchor="end" font-family="{FONT_MONO}" font-size="9.6" fill="{t["gold"]}">{esc(data.get("data_label", "Live Sync").upper())}</text>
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
            iy = 112 + r_idx * 21.5
            items_svg.append(
                f'<rect x="{cx + 14}" y="{iy - 12.5}" width="{col_w - 28}" height="18" rx="5" fill="{t["bg_alt"]}" stroke="{t["border"]}" stroke-width="0.65"/>'
                f'<circle cx="{cx + 24}" cy="{iy - 3.5}" r="2" fill="{t["gold"]}"/>'
                f'<text x="{cx + 32}" y="{iy}" font-family="{FONT_SANS}" font-size="10.8" font-weight="500" fill="{t["ink_secondary"]}">{esc(item)}</text>'
            )
        cols_svg.append(
            f'<g>'
            f'<rect x="{cx}" y="52" width="{col_w}" height="192" rx="13" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'{render_stack_icon(grp["icon"], cx + 14, 65, t["gold"])}'
            f'<text x="{cx + 36}" y="76" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="0.8" fill="{t["gold"]}">{esc(grp["index"])}</text>'
            f'<text x="{cx + 14}" y="93" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" letter-spacing="0.6" fill="{t["ink"]}">{esc(grp["title"])}</text>'
            f'<line x1="{cx + 14}" y1="98" x2="{cx + col_w - 14}" y2="98" stroke="{t["border"]}" stroke-width="0.8"/>'
            f'{"".join(items_svg)}'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Grouped engineering technology stack">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  <text x="24" y="32" font-family="{FONT_MONO}" font-size="10.4" font-weight="600" letter-spacing="1.6" fill="{t["gold"]}">TECHNICAL STACK</text>
  <text x="{w - 24}" y="32" text-anchor="end" font-family="{FONT_SANS}" font-size="11.2" fill="{t["ink_muted"]}">Grouped capabilities across cloud, PWA, database, and edge systems</text>
  {"".join(cols_svg)}
</svg>
'''


def render_footer(theme_name):
    t = THEMES[theme_name]
    w, h = 880, 52
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Footer divider for Rahul Kumar Mahato">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <polygon points="28,26 33,21 38,26 33,31" fill="{t["gold"]}"/>
  <text x="48" y="30" font-family="{FONT_SERIF}" font-size="13.5" font-weight="700" fill="{t["ink"]}">Rahul Kumar Mahato</text>
  <text x="{w / 2:.1f}" y="29.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.6" letter-spacing="1.1" fill="{t["ink_muted"]}">VTU CSE &apos;27  |  BANGALORE</text>
  <text x="{w - 24}" y="29.5" text-anchor="end" font-family="{FONT_MONO}" font-size="9.4" letter-spacing="0.5" fill="{t["gold"]}">AUTO-UPDATED VIA GITHUB ACTIONS</text>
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
