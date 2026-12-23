#!/usr/bin/env python3
"""
Generate sleek, editorial-minimal dual-theme (Light / Dark) SVGs
for the AashishSingh0 GitHub profile.

Pure Python standard library (zero pip dependencies).
Fetches live statistics via the GitHub GraphQL API when a token is available,
and falls back to scripts/sample_data.json for offline local preview.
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

WEEKDAY_FULL = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

THEMES = {
    "light": {
        "bg": "#FBF8F3",
        "surface": "#FFFFFF",
        "border": "#E5DDD0",
        "divider": "#E8E0D4",
        "ink": "#191410",
        "ink_secondary": "#55493C",
        "ink_muted": "#8A7D6E",
        "gold": "#9A7328",
        "gold_bright": "#C49A45",
        "gold_glow": "#D9B972",
        "track": "#EFE9DF",
        "levels": ["#EFE9DF", "#E4CFA5", "#CCA65B", "#9F7729", "#5F4112"],
        "lang_palette": ["#9A7328", "#4A3B2B", "#C59F53", "#7C6D5A", "#B5A48B", "#CFC3B0"],
        "live": "#22694A",
        "live_bg": "#E7F2EC",
        "preview": "#8C6821",
        "preview_bg": "#F4ECDB",
    },
    "dark": {
        "bg": "#0D0C0A",
        "surface": "#141210",
        "border": "#26221C",
        "divider": "#26221C",
        "ink": "#F6F1E8",
        "ink_secondary": "#BDB2A0",
        "ink_muted": "#7F7567",
        "gold": "#D9B872",
        "gold_bright": "#EED49B",
        "gold_glow": "#D9B872",
        "track": "#1E1B16",
        "levels": ["#1D1A15", "#4A3D24", "#856A33", "#BE984B", "#EBD08A"],
        "lang_palette": ["#E2C37C", "#B4924F", "#877148", "#CFC2AE", "#695C47", "#958A79"],
        "live": "#6EC997",
        "live_bg": "#15261D",
        "preview": "#D9B872",
        "preview_bg": "#241E14",
    },
}

PROJECTS = [
    {
        "slug": "hajri",
        "num": "01",
        "category": "FULL-STACK & PWA",
        "status": "LIVE",
        "is_live": True,
        "title": "Hajri",
        "desc_lines": [
            "Multi-tenant attendance and workforce payroll",
            "PWA with Haversine GPS geofencing and sync.",
        ],
        "metric": "300m GPS Fence  .  0% Offline Punch Loss",
        "stack": "FastAPI  .  React 19  .  PostgreSQL",
    },
    {
        "slug": "soilcortex",
        "num": "02",
        "category": "IOT & APPLIED ML",
        "status": "LIVE + IOT",
        "is_live": True,
        "title": "SoilCortex",
        "desc_lines": [
            "RS485 Modbus soil telemetry paired with crop",
            "ML, leaf disease vision, and voice guidance.",
        ],
        "metric": "99.5% RF Accuracy  .  8 Voice Languages",
        "stack": "Python  .  Scikit-Learn  .  OpenCV",
    },
    {
        "slug": "library",
        "num": "03",
        "category": "DATABASE ENGINEERING",
        "status": "MYSQL 3NF",
        "is_live": False,
        "title": "Library Management",
        "desc_lines": [
            "Normalized 3NF relational database managing",
            "circulation, triggers, fines, and ACID audits.",
        ],
        "metric": "Third Normal Form  .  Strict ACID Compliance",
        "stack": "MySQL  .  SQL Triggers  .  Indexing",
    },
    {
        "slug": "elearning",
        "num": "04",
        "category": "SYSTEMS & DESKTOP",
        "status": "JAVA MVC",
        "is_live": False,
        "title": "Desktop E-Learning",
        "desc_lines": [
            "Multi-threaded desktop learning platform with",
            "MVC architecture, role views, and timed quizzes.",
        ],
        "metric": "MVC Pattern  .  Thread-Safe File I/O",
        "stack": "Java  .  Java Swing  .  Concurrency",
    },
]

STACK_GROUPS = [
    ("01", "BACKEND", ["Python  .  FastAPI", "Flask  .  SQLAlchemy", "REST APIs  .  JWT Auth"]),
    ("02", "FRONTEND", ["React 19  .  Vite", "Tailwind  .  JavaScript", "IndexedDB  .  PWAs"]),
    ("03", "DATABASE", ["PostgreSQL  .  MySQL", "3NF Schema  .  Triggers", "Indexing  .  NumPy"]),
    ("04", "AI & IOT", ["Scikit-Learn  .  OpenCV", "MobileNetV2  .  Modbus", "Java Swing  .  Linux"]),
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


def sanitize_text(text, max_len=60):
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
            "User-Agent": "AashishSingh0-profile-generator/5.0",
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
                events.append((occurred, {"date": format_short_date(occurred), "text": "Commits in a private repository"}))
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
            text = "Pull request in a private repository"
        else:
            text = f"Opened PR in {sanitize_text(repo.get('name') or 'repo', 26)}"
        events.append((occurred, {"date": format_short_date(occurred), "text": text}))

    for node in (contrib.get("issueContributions") or {}).get("nodes") or []:
        iss = node.get("issue") or {}
        repo = iss.get("repository") or {}
        occurred = node.get("occurredAt", "")
        if not occurred:
            continue
        if repo.get("isPrivate") is not False:
            text = "Issue updated in a private repository"
        else:
            text = f"Updated issue in {sanitize_text(repo.get('name') or 'repo', 26)}"
        events.append((occurred, {"date": format_short_date(occurred), "text": text}))

    events.sort(key=lambda pair: pair[0], reverse=True)
    recent_activity = [item for _, item in events[:3]]

    day_noun = "day" if stats["active_days"] == 1 else "days"
    derived = []
    if restricted_count > 0:
        derived.append({"date": "1Y LOG", "text": f"{restricted_count:,} private contributions counted"})
    if stats["peak_count"] > 0:
        derived.append({"date": (stats["peak_date"] or "Peak").title(), "text": f"Peak day reached {stats['peak_count']} contributions"})
    derived.append({"date": "Cadence", "text": f"Most active on {stats['best_weekday']} ({stats['active_days']} {day_noun})"})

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


def render_hero(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 336
    uid = f"hero-{theme_name}"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Rahul Kumar Mahato, Software Engineer, VTU CSE 27, Bangalore">
  <defs>
    <clipPath id="{uid}-clip">
      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="24"/>
    </clipPath>
    <radialGradient id="{uid}-glow" cx="82%" cy="46%" r="52%">
      <stop offset="0%" stop-color="{t["gold_glow"]}" stop-opacity="0.22"/>
      <stop offset="55%" stop-color="{t["gold_glow"]}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{t["gold_glow"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{uid}-glow-l" cx="12%" cy="0%" r="46%">
      <stop offset="0%" stop-color="{t["gold_glow"]}" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="{t["gold_glow"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-sheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["gold"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["gold_bright"]}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{t["gold"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#{uid}-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{t["bg"]}"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-glow)"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-glow-l)"/>
    <rect x="-260" y="{h - 2.5}" width="260" height="2" fill="url(#{uid}-sheen)">
      <animate attributeName="x" values="-260;880" dur="8s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="24" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>

  <!-- Minimal top status line -->
  <circle cx="58" cy="54" r="4" fill="{t["live"]}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.8s" repeatCount="indefinite"/>
  </circle>
  <text x="72" y="58.2" font-family="{FONT_MONO}" font-size="11.6" font-weight="600" letter-spacing="1.4" fill="{t["ink_muted"]}">OPEN TO SWE &amp; ML  .  @{esc(data["username"].upper())}</text>

  <!-- Monumental sleek editorial display typography -->
  <text x="54" y="138" font-family="{FONT_SERIF}" font-size="60" font-weight="700" letter-spacing="-1.6" fill="{t["ink"]}">Rahul Kumar</text>
  <text x="54" y="196" font-family="{FONT_SERIF}" font-size="60" font-weight="700" letter-spacing="-1.6" fill="{t["gold"]}">Mahato</text>

  <!-- Clean role & value statement -->
  <text x="56" y="238" font-family="{FONT_SANS}" font-size="18.5" font-weight="600" letter-spacing="-0.1" fill="{t["ink_secondary"]}">{esc(data["subtitle"])}</text>
  <text x="56" y="264" font-family="{FONT_SANS}" font-size="14" fill="{t["ink_muted"]}">Multi-tenant cloud platforms, offline-first PWAs, and edge-to-cloud AI systems.</text>

  <!-- Quiet inline editorial stats (no clunky boxes!) -->
  <text x="56" y="302" font-family="{FONT_SERIF}" font-size="21" font-weight="700" fill="{t["ink"]}">9.24</text>
  <text x="112" y="301" font-family="{FONT_MONO}" font-size="11" letter-spacing="0.8" fill="{t["ink_muted"]}">CGPA</text>
  <line x1="168" y1="285" x2="168" y2="305" stroke="{t["divider"]}" stroke-width="1.2"/>

  <text x="190" y="302" font-family="{FONT_SERIF}" font-size="21" font-weight="700" fill="{t["ink"]}">5+</text>
  <text x="224" y="301" font-family="{FONT_MONO}" font-size="11" letter-spacing="0.8" fill="{t["ink_muted"]}">PROJECTS</text>
  <line x1="312" y1="285" x2="312" y2="305" stroke="{t["divider"]}" stroke-width="1.2"/>

  <text x="334" y="302" font-family="{FONT_SERIF}" font-size="21" font-weight="700" fill="{t["ink"]}">3</text>
  <text x="354" y="301" font-family="{FONT_MONO}" font-size="11" letter-spacing="0.8" fill="{t["ink_muted"]}">LIVE APPS</text>

  <!-- Sculptural minimalist orbital complication (whisper-quiet luxury motion) -->
  <g transform="translate(718, 168)">
    <circle r="118" fill="none" stroke="{t["divider"]}" stroke-width="1" opacity="0.7"/>
    <g>
      <circle r="92" fill="none" stroke="{t["gold"]}" stroke-width="1" stroke-dasharray="160 120" opacity="0.45"/>
      <circle cx="92" cy="0" r="3.4" fill="{t["gold_bright"]}"/>
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="38s" repeatCount="indefinite"/>
    </g>
    <g transform="rotate(-28)">
      <ellipse rx="108" ry="36" fill="none" stroke="{t["gold"]}" stroke-width="1" opacity="0.42"/>
      <circle r="3" fill="{t["gold_bright"]}">
        <animateMotion dur="11s" repeatCount="indefinite" path="M -108 0 A 108 36 0 1 0 108 0 A 108 36 0 1 0 -108 0"/>
      </circle>
    </g>
    <g transform="rotate(34)">
      <ellipse rx="84" ry="26" fill="none" stroke="{t["border"]}" stroke-width="1" opacity="0.85"/>
    </g>
    <circle r="30" fill="{t["surface"]}" stroke="{t["gold"]}" stroke-width="1.2" opacity="0.92"/>
    <text x="0" y="6" text-anchor="middle" font-family="{FONT_SERIF}" font-size="18" font-weight="700" letter-spacing="1.2" fill="{t["gold"]}">RM</text>
    <circle r="40" fill="none" stroke="{t["gold_bright"]}" stroke-width="0.9" opacity="0.35">
      <animate attributeName="r" values="34;48;34" dur="5.2s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.45;0.05;0.45" dur="5.2s" repeatCount="indefinite"/>
    </circle>
  </g>
</svg>
'''


def render_bento(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 296
    uid = f"bento-{theme_name}"
    is_sample = bool(data.get("is_sample"))
    status_color = t["preview"] if is_sample else t["live"]
    status_bg = t["preview_bg"] if is_sample else t["live_bg"]
    status_text = esc(str(data.get("data_label", "LIVE SYNC")).upper())

    total_contrib = int(data["total_contributions"])
    total_commits = int(data["total_commits"])
    restricted = int(data.get("restricted_contributions") or 0)
    if restricted > 0 and total_commits > 0:
        contrib_sub = f"{total_commits:,} public  .  {restricted:,} private"
    elif restricted > 0:
        contrib_sub = f"Includes {restricted:,} private counts"
    else:
        contrib_sub = f"{total_commits:,} commits recorded"

    cur_streak = int(data["current_streak"])
    lng_streak = int(data["longest_streak"])
    active_days = int(data.get("active_days") or 0)
    total_days = max(1, int(data.get("total_days") or 365))
    peak_count = int(data.get("peak_count") or 0)
    active_pct_str = "<1%" if (0 < active_days and (active_days / total_days) < 0.01) else f"{int(round((active_days / total_days) * 100.0))}%"
    day_noun = "day" if active_days == 1 else "days"

    langs = (data.get("languages") or FALLBACK_LANGUAGES)[:5]
    bar_x, bar_y, bar_w, bar_h = 42, 198, 376, 9
    total_pct = sum(float(l["percent"]) for l in langs) or 100.0
    cur_x = bar_x
    segs = []
    for idx, lang in enumerate(langs):
        sw = (float(lang["percent"]) / total_pct) * bar_w
        if idx == len(langs) - 1:
            sw = max(0.0, (bar_x + bar_w) - cur_x)
        segs.append(f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{sw + 0.5:.1f}" height="{bar_h}" fill="{t["lang_palette"][idx % len(t["lang_palette"])]}"/>')
        cur_x += sw

    legend = []
    for idx, lang in enumerate(langs):
        col = idx % 3
        row = idx // 3
        lx = 42 + col * 130
        ly = 232 + row * 26
        c = t["lang_palette"][idx % len(t["lang_palette"])]
        nm = sanitize_text(lang["name"], 11)
        legend.append(
            f'<circle cx="{lx + 4}" cy="{ly - 4}" r="3.8" fill="{c}"/>'
            f'<text x="{lx + 14}" y="{ly}" font-family="{FONT_SANS}" font-size="12.6" font-weight="600" fill="{t["ink"]}">{esc(nm)}</text>'
            f'<text x="{lx + 118}" y="{ly}" text-anchor="end" font-family="{FONT_MONO}" font-size="11.2" fill="{t["ink_muted"]}">{float(lang["percent"]):.0f}%</text>'
        )

    acts = []
    for idx, item in enumerate((data.get("recent_activity") or [])[:3]):
        ay = 207 + idx * 28
        dt_lbl = sanitize_text(item.get("date", ""), 10)
        txt = sanitize_text(item.get("text", ""), 48)
        acts.append(
            f'<text x="466" y="{ay}" font-family="{FONT_MONO}" font-size="10.8" font-weight="600" fill="{t["gold"]}">{esc(dt_lbl)}</text>'
            f'<text x="530" y="{ay}" font-family="{FONT_SANS}" font-size="12.6" fill="{t["ink_secondary"]}">{esc(txt)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub engineering metrics, language mix, and recent activity">
  <defs>
    <clipPath id="{uid}-bar">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4.5"/>
    </clipPath>
  </defs>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.2"/>

  <!-- Status pill -->
  <rect x="734" y="20" width="118" height="24" rx="12" fill="{status_bg}"/>
  <circle cx="749" cy="32" r="3.2" fill="{status_color}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.6s" repeatCount="indefinite"/>
  </circle>
  <text x="760" y="36" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" letter-spacing="0.8" fill="{status_color}">{status_text}</text>

  <!-- Open 4-column editorial KPI row (zero nested boxes!) -->
  <text x="42" y="38" font-family="{FONT_MONO}" font-size="10.8" font-weight="600" letter-spacing="1.2" fill="{t["ink_muted"]}">CONTRIBUTIONS (1Y)</text>
  <text x="42" y="96" font-family="{FONT_SERIF}" font-size="52" font-weight="700" fill="{t["ink"]}">{total_contrib:,}</text>
  <text x="42" y="122" font-family="{FONT_SANS}" font-size="13" fill="{t["ink_muted"]}">{esc(contrib_sub)}</text>

  <line x1="278" y1="34" x2="278" y2="124" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="304" y="38" font-family="{FONT_MONO}" font-size="10.8" font-weight="600" letter-spacing="1.2" fill="{t["ink_muted"]}">CURRENT STREAK</text>
  <text x="304" y="96" font-family="{FONT_SERIF}" font-size="50" font-weight="700" fill="{t["ink"]}">{cur_streak}</text>
  <text x="304" y="122" font-family="{FONT_SANS}" font-size="13" fill="{t["ink_muted"]}">{"day" if cur_streak == 1 else "days"} active</text>

  <line x1="482" y1="34" x2="482" y2="124" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="508" y="38" font-family="{FONT_MONO}" font-size="10.8" font-weight="600" letter-spacing="1.2" fill="{t["ink_muted"]}">LONGEST STREAK</text>
  <text x="508" y="96" font-family="{FONT_SERIF}" font-size="50" font-weight="700" fill="{t["gold"]}">{lng_streak}</text>
  <text x="508" y="122" font-family="{FONT_SANS}" font-size="13" fill="{t["ink_muted"]}">best run</text>

  <line x1="686" y1="34" x2="686" y2="124" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="712" y="64" font-family="{FONT_MONO}" font-size="10.4" font-weight="600" letter-spacing="1.1" fill="{t["ink_muted"]}">ACTIVE / PEAK</text>
  <text x="712" y="96" font-family="{FONT_SERIF}" font-size="36" font-weight="700" fill="{t["ink"]}">{active_days}<tspan font-family="{FONT_SANS}" font-size="18" font-weight="400" fill="{t["ink_muted"]}"> / {peak_count}</tspan></text>
  <text x="712" y="122" font-family="{FONT_SANS}" font-size="12.6" fill="{t["ink_muted"]}">{active_days} {day_noun} ({active_pct_str})</text>

  <!-- Crisp single horizontal divider -->
  <line x1="42" y1="146" x2="838" y2="146" stroke="{t["divider"]}" stroke-width="1"/>

  <!-- Bottom Left: Language Mix -->
  <text x="42" y="178" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" letter-spacing="1.2" fill="{t["ink_muted"]}">LANGUAGE MIX</text>
  <text x="418" y="178" text-anchor="end" font-family="{FONT_MONO}" font-size="10.4" font-weight="600" fill="{t["gold"]}">{esc(str(data.get("languages_source", "Core Stack Mix")).upper())}</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4.5" fill="{t["track"]}"/>
  <g clip-path="url(#{uid}-bar)">{"".join(segs)}</g>
  {"".join(legend)}

  <!-- Bottom Right: Recent Activity -->
  <line x1="442" y1="166" x2="442" y2="270" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="466" y="178" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" letter-spacing="1.2" fill="{t["ink_muted"]}">RECENT ACTIVITY</text>
  <text x="838" y="178" text-anchor="end" font-family="{FONT_MONO}" font-size="10" fill="{t["ink_muted"]}">PRIVATE NAMES HIDDEN</text>
  {"".join(acts)}
</svg>
'''


def render_project_card(proj, theme_name):
    t = THEMES[theme_name]
    w, h = 432, 232
    uid = f"proj-{proj['slug']}-{theme_name}"
    dot_color = t["live"] if proj["is_live"] else t["gold"]
    status_color = t["live"] if proj["is_live"] else t["gold"]
    dot_cx = 402 - (len(proj["status"]) * 7.2) - 10
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(proj["title"])} project card">
  <defs>
    <clipPath id="{uid}-clip">
      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="20"/>
    </clipPath>
    <radialGradient id="{uid}-wash" cx="95%" cy="0%" r="60%">
      <stop offset="0%" stop-color="{t["gold_glow"]}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t["gold_glow"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g clip-path="url(#{uid}-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{t["surface"]}"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-wash)"/>
  </g>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>

  <!-- Quiet eyebrow & status dot -->
  <text x="30" y="38" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="1.0" fill="{t["ink_muted"]}">{esc(proj["num"])}  .  {esc(proj["category"])}</text>
  <circle cx="{dot_cx:.1f}" cy="34" r="3.4" fill="{dot_color}"/>
  <text x="402" y="38" text-anchor="end" font-family="{FONT_MONO}" font-size="10.4" font-weight="700" letter-spacing="0.8" fill="{status_color}">{esc(proj["status"])}</text>

  <!-- Large confident title & description -->
  <text x="30" y="84" font-family="{FONT_SERIF}" font-size="31" font-weight="700" letter-spacing="-0.5" fill="{t["ink"]}">{esc(proj["title"])}</text>
  <text x="30" y="116" font-family="{FONT_SANS}" font-size="14.8" fill="{t["ink_secondary"]}">{esc(proj["desc_lines"][0])}</text>
  <text x="30" y="138" font-family="{FONT_SANS}" font-size="14.8" fill="{t["ink_secondary"]}">{esc(proj["desc_lines"][1])}</text>

  <!-- Impact metric -->
  <text x="30" y="172" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="0.2" fill="{t["gold"]}">{esc(proj["metric"])}</text>

  <!-- Quiet hairline footer -->
  <line x1="30" y1="188" x2="402" y2="188" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="30" y="212" font-family="{FONT_MONO}" font-size="11" fill="{t["ink_muted"]}">{esc(proj["stack"])}</text>
  <text x="402" y="212" text-anchor="end" font-family="{FONT_SANS}" font-size="11.8" font-weight="600" fill="{t["ink"]}">Case Study</text>
</svg>
'''


def render_contrib_heatmap(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 266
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

    x0, y0 = 62, 92
    sq, gap = 12.2, 2.55
    pitch = sq + gap

    day_labels = [
        f'<text x="50" y="{y0 + r * pitch + 10:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.8" fill="{t["ink_muted"]}">{lbl}</text>'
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
                    f'<text x="{lx:.1f}" y="{y0 - 11}" font-family="{FONT_MONO}" font-size="10.2" fill="{t["ink_muted"]}">{esc(dt_obj.strftime("%b"))}</text>'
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
            cells.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="3" fill="{t["levels"][lvl]}"/>')

    swatches = []
    sx = 730
    for lvl in range(5):
        swatches.append(f'<rect x="{sx}" y="35" width="13" height="13" rx="3" fill="{t["levels"][lvl]}"/>')
        sx += 17

    total_contrib = int(data["total_contributions"])
    best_wd = WEEKDAY_FULL[max(range(7), key=lambda i: weekday_mon_sun[i])]
    day_noun = "day" if active_days == 1 else "days"
    avg_active = total_contrib / max(1, active_days)
    start_lbl = dt.date.fromisoformat(days[0]["date"]).strftime("%b %Y")
    end_lbl = dt.date.fromisoformat(days[-1]["date"]).strftime("%b %Y")
    footer_meta = f"Peak: {max_count} ({peak_date})   .   {active_days} active {day_noun}   .   Avg: {avg_active:.1f}/day   .   Best: {best_wd}"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="52-week GitHub contribution heatmap showing {total_contrib} contributions">
  <defs>
    <clipPath id="hm-clip-{theme_name}">
      <rect x="{x0}" y="{y0}" width="{visible_weeks * pitch:.1f}" height="{7 * pitch:.1f}" rx="4"/>
    </clipPath>
    <linearGradient id="hm-wave-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["gold_glow"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["gold_glow"]}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t["gold_glow"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.2"/>

  <text x="38" y="48" font-family="{FONT_SERIF}" font-size="25" font-weight="700" fill="{t["ink"]}">{total_contrib:,} <tspan font-family="{FONT_SANS}" font-size="16" font-weight="400" fill="{t["ink_muted"]}">contributions in the last year</tspan></text>

  <text x="720" y="46" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" fill="{t["ink_muted"]}">Less</text>
  {"".join(swatches)}
  <text x="820" y="46" font-family="{FONT_MONO}" font-size="10.2" fill="{t["ink_muted"]}">More</text>

  <g>{"".join(month_labels)}</g>
  <g>{"".join(day_labels)}</g>
  <g>{"".join(cells)}</g>
  <g clip-path="url(#hm-clip-{theme_name})">
    <rect x="-140" y="{y0}" width="140" height="{7 * pitch:.1f}" fill="url(#hm-wave-{theme_name})">
      <animate attributeName="x" values="-140;880" dur="8.5s" repeatCount="indefinite"/>
    </rect>
  </g>

  <line x1="38" y1="214" x2="842" y2="214" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="38" y="241" font-family="{FONT_MONO}" font-size="11" fill="{t["ink_muted"]}">{esc(start_lbl)} to {esc(end_lbl)}</text>
  <text x="842" y="241" text-anchor="end" font-family="{FONT_SANS}" font-size="12.6" font-weight="500" fill="{t["ink_secondary"]}">{esc(footer_meta)}</text>
</svg>
'''


def render_stack(theme_name):
    t = THEMES[theme_name]
    w, h = 880, 178
    cols = []
    for idx, (num, title, lines) in enumerate(STACK_GROUPS):
        cx = 40 + idx * 212
        if idx > 0:
            cols.append(f'<line x1="{cx - 20}" y1="36" x2="{cx - 20}" y2="146" stroke="{t["divider"]}" stroke-width="1"/>')
        cols.append(
            f'<text x="{cx}" y="48" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" letter-spacing="1.2" fill="{t["gold"]}">{num}  {esc(title)}</text>'
            f'<text x="{cx}" y="82" font-family="{FONT_SANS}" font-size="14" font-weight="600" fill="{t["ink"]}">{esc(lines[0])}</text>'
            f'<text x="{cx}" y="108" font-family="{FONT_SANS}" font-size="13.6" fill="{t["ink_secondary"]}">{esc(lines[1])}</text>'
            f'<text x="{cx}" y="134" font-family="{FONT_SANS}" font-size="13.6" fill="{t["ink_muted"]}">{esc(lines[2])}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Grouped engineering technology stack">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  {"".join(cols)}
</svg>
'''


def render_footer(theme_name):
    t = THEMES[theme_name]
    w, h = 880, 56
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Footer for Rahul Kumar Mahato">
  <line x1="0" y1="0.8" x2="{w}" y2="0.8" stroke="{t["divider"]}" stroke-width="1.1"/>
  <text x="4" y="36" font-family="{FONT_SERIF}" font-size="16" font-weight="700" fill="{t["ink"]}">Rahul Kumar Mahato</text>
  <text x="{w / 2:.1f}" y="35" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" letter-spacing="1.0" fill="{t["ink_muted"]}">VTU CSE &apos;27  .  BANGALORE</text>
  <text x="{w - 4}" y="35" text-anchor="end" font-family="{FONT_MONO}" font-size="10.8" font-weight="600" fill="{t["gold"]}">UPDATED DAILY</text>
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
    parser = argparse.ArgumentParser(description="Generate editorial-minimal GitHub profile SVGs.")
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
        written.append(write_asset(f"contrib-3d-{theme}.svg", render_contrib_heatmap(data, theme)))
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
