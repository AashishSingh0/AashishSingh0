#!/usr/bin/env python3
"""
Generate cinematic, dual-theme (Light / Dark) editorial GitHub profile SVGs
for AashishSingh0 inspired by both reference reels:
  - Rich velvet glowing gradient Hero + orbital frame + italic serif masthead
  - 01 ABOUT: macOS terminal card + stacked language highlight cards
  - 02 PROJECTS: Full-width showcase cards with big serif KPIs + vector flow diagrams
  - 03 SKILLS: Sleek 3x2 capability matrix
  - 04 COMMIT LOG: "A year of building." heatmap with top-right KPIs + wave animation
  - 05 GLANCE: Summary metrics, privacy-safe recent activity, and animated push footer bar

Pure Python standard library (zero pip dependencies).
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
        "bg": "#FAF6EF",
        "card": "#FFFFFF",
        "card_tint": "#F4EDE1",
        "card_deep": "#EFE5D4",
        "border": "#DDD0BA",
        "border_accent": "#C39E56",
        "divider": "#E5DAC8",
        "ink": "#1A130D",
        "ink_secondary": "#524334",
        "ink_muted": "#82715D",
        "accent": "#9E721F",
        "accent_bright": "#C99630",
        "accent_glow": "#DFB861",
        "accent_soft": "#F3E8D1",
        "btn_bg": "#9E721F",
        "btn_text": "#FFFDF8",
        "term_bg": "#1B1612",
        "term_bar": "#261F19",
        "term_text": "#EFE6D8",
        "term_dim": "#9B8D7B",
        "term_prompt": "#DFB861",
        "levels": ["#EFE7D9", "#E5C994", "#CFA34C", "#A0731E", "#5E3F0D"],
        "live": "#1F6E4A",
        "live_bg": "#E4F1EA",
        "preview": "#8C651B",
        "preview_bg": "#F4E9D2",
    },
    "dark": {
        "bg": "#0B0908",
        "card": "#13100E",
        "card_tint": "#1B1611",
        "card_deep": "#241C13",
        "border": "#2E251B",
        "border_accent": "#6E5425",
        "divider": "#2A2218",
        "ink": "#FAF4EA",
        "ink_secondary": "#CDC0AA",
        "ink_muted": "#8C7F6D",
        "accent": "#DFB861",
        "accent_bright": "#F5D994",
        "accent_glow": "#E5BE62",
        "accent_soft": "#282012",
        "btn_bg": "#DFB861",
        "btn_text": "#120F0B",
        "term_bg": "#0F0C0A",
        "term_bar": "#1A1511",
        "term_text": "#F2EADF",
        "term_dim": "#8C7F6D",
        "term_prompt": "#F0CF7F",
        "levels": ["#1C1814", "#4A3A1E", "#876728", "#C4973A", "#F7DB8E"],
        "live": "#6AD199",
        "live_bg": "#12261C",
        "preview": "#DFB861",
        "preview_bg": "#241C11",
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
            "Multi-tenant attendance & workforce payroll SaaS solving",
            "proxy punches and volatile field connectivity.",
        ],
        "kpis": [("300m", "GPS geofence"), ("0%", "punch loss offline"), ("4-tier", "RBAC security")],
        "tags": ["FastAPI", "React 19", "PostgreSQL", "IndexedDB"],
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
            "End-to-end agronomy platform pairing RS485 Modbus NPK",
            "probes with crop ML, leaf vision, and voice guidance.",
        ],
        "kpis": [("99.5%", "RF crop accuracy"), ("7-in-1", "Modbus sensors"), ("8", "voice languages")],
        "tags": ["Python", "Flask", "Scikit-Learn", "OpenCV"],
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
            "Normalized relational RDBMS handling circulation,",
            "membership tiers, penalty triggers, and audit logs.",
        ],
        "kpis": [("3NF", "normal form"), ("ACID", "strict integrity"), ("SQL", "auto triggers")],
        "tags": ["MySQL", "Triggers", "Procedures", "Indexing"],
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
            "Multi-threaded desktop learning platform with clean",
            "role separation, timed quizzes, and file persistence.",
        ],
        "kpis": [("MVC", "clean pattern"), ("Multi", "thread workers"), ("Swing", "desktop GUI")],
        "tags": ["Java", "Java Swing", "OOP", "File I/O"],
        "flow": [("Swing Views", "Role UI"), ("MVC Ctrl", "Event Bus"), ("Worker Thread", "Quiz Timer"), ("File Persist", "Safe Scores")],
    },
]

SKILL_CARDS = [
    ("Python & Backend", "FastAPI  .  Flask  .  SQLAlchemy", "REST APIs  .  JWT Auth  .  RBAC"),
    ("Frontend & Mobile", "React 19  .  Vite  .  Tailwind CSS", "JavaScript  .  IndexedDB  .  PWAs"),
    ("Databases & SQL", "PostgreSQL  .  MySQL (3NF)", "Triggers  .  Procedures  .  Indexing"),
    ("Applied ML & Vision", "Scikit-Learn  .  MobileNetV2", "OpenCV  .  NumPy  .  Pandas"),
    ("Edge IoT & Hardware", "RS485 Modbus RTU  .  NPK Probes", "ThingSpeak  .  8-Lang Voice UI"),
    ("Systems & Tooling", "Java  .  Java Swing  .  MVC", "Git  .  GitHub Actions  .  Linux"),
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
            "User-Agent": "AashishSingh0-profile-generator/6.0",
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


def render_hero(data, theme_name):
    t = THEMES[theme_name]
    w, h = 880, 356
    uid = f"hero-{theme_name}"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Rahul Kumar Mahato, Software Engineer, VTU CSE 27, Bangalore">
  <defs>
    <clipPath id="{uid}-clip">
      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="20"/>
    </clipPath>
    <linearGradient id="{uid}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t["card"]}"/>
      <stop offset="52%" stop-color="{t["card_tint"]}"/>
      <stop offset="100%" stop-color="{t["card_deep"]}"/>
    </linearGradient>
    <radialGradient id="{uid}-aura" cx="79%" cy="46%" r="48%">
      <stop offset="0%" stop-color="{t["accent_glow"]}" stop-opacity="0.34"/>
      <stop offset="55%" stop-color="{t["accent_glow"]}" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="{t["accent_glow"]}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="{uid}-dots" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.9" fill="{t["border_accent"]}" opacity="0.22"/>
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
      <animate attributeName="opacity" values="0.78;1;0.78" dur="6s" repeatCount="indefinite"/>
    </rect>
    <rect x="-260" y="{h - 3}" width="260" height="3" fill="url(#{uid}-sheen)">
      <animate attributeName="x" values="-260;880" dur="7s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="none" stroke="{t["border_accent"]}" stroke-width="1.2" opacity="0.75"/>

  <!-- Status eyebrow -->
  <circle cx="54" cy="48" r="4" fill="{t["live"]}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.5s" repeatCount="indefinite"/>
  </circle>
  <text x="68" y="52.5" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" letter-spacing="1.4" fill="{t["ink_muted"]}">OPEN TO SWE &amp; ML  .  @{esc(data["username"].upper())}</text>

  <!-- Reel 1 inspired dramatic serif + italic display masthead -->
  <text x="50" y="130" font-family="{FONT_SERIF}" font-size="58" font-weight="700" letter-spacing="-1.2" fill="{t["ink"]}">Rahul Kumar</text>
  <text x="50" y="190" font-family="{FONT_SERIF}" font-size="58" font-style="italic" font-weight="700" letter-spacing="-1.0" fill="{t["accent"]}">Mahato.</text>

  <!-- Crisp role & value lines -->
  <text x="52" y="226" font-family="{FONT_MONO}" font-size="12.2" font-weight="700" letter-spacing="1.2" fill="{t["ink_secondary"]}">SOFTWARE ENGINEER  |  VTU CSE &apos;27  |  BANGALORE</text>
  <text x="52" y="252" font-family="{FONT_SANS}" font-size="14.6" fill="{t["ink_muted"]}">Engineering multi-tenant cloud platforms, offline PWAs, and edge AI systems.</text>

  <!-- Inline facts -->
  <text x="52" y="280" font-family="{FONT_MONO}" font-size="11.2" font-weight="600" fill="{t["accent"]}">CGPA 9.24   .   5+ PROJECTS   .   3 LIVE APPS</text>

  <!-- Reel 1 inspired solid pill buttons (strictly Portfolio & Email only, zero arrows!) -->
  <rect x="52" y="296" width="136" height="34" rx="17" fill="{t["btn_bg"]}"/>
  <text x="120" y="317.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.1" fill="{t["btn_text"]}">PORTFOLIO</text>

  <rect x="200" y="296" width="122" height="34" rx="17" fill="{t["card"]}" stroke="{t["border_accent"]}" stroke-width="1.1"/>
  <text x="261" y="317.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.1" fill="{t["accent"]}">EMAIL</text>

  <!-- Right-side glowing orbital portrait-frame emblem (swap to real photo anytime!) -->
  <g transform="translate(716, 174)">
    <circle r="118" fill="none" stroke="{t["border_accent"]}" stroke-width="0.9" opacity="0.35"/>
    <circle r="102" fill="none" stroke="{t["accent"]}" stroke-width="1" stroke-dasharray="4 7" opacity="0.55">
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="42s" repeatCount="indefinite"/>
    </circle>
    <g>
      <circle r="84" fill="none" stroke="{t["accent_bright"]}" stroke-width="1.3" stroke-dasharray="140 200" opacity="0.72"/>
      <circle cx="84" cy="0" r="4" fill="{t["accent_bright"]}"/>
      <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="18s" repeatCount="indefinite"/>
    </g>
    <circle r="66" fill="{t["card"]}" stroke="{t["accent"]}" stroke-width="1.6"/>
    <text x="0" y="13" text-anchor="middle" font-family="{FONT_SERIF}" font-size="38" font-style="italic" font-weight="700" fill="{t["accent"]}">RM</text>
    <circle cx="52" cy="44" r="9" fill="{t["card"]}"/>
    <circle cx="52" cy="44" r="5.5" fill="{t["live"]}">
      <animate attributeName="opacity" values="1;0.45;1" dur="2.2s" repeatCount="indefinite"/>
    </circle>
    <text x="0" y="140" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.6" font-weight="600" letter-spacing="1.4" fill="{t["ink_muted"]}">BLR  .  INDIA</text>
  </g>
</svg>
'''


def render_about(data, theme_name):
    """Reel 1 inspired 01 ABOUT section: macOS terminal card + stacked language cards."""
    t = THEMES[theme_name]
    w, h = 880, 294
    langs = (data.get("languages") or FALLBACK_LANGUAGES)[:2]
    l1 = langs[0]
    l2 = langs[1] if len(langs) > 1 else {"name": "JavaScript", "percent": 24.5}

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="01 About Rahul Kumar Mahato">
  <!-- Section eyebrow + serif heading -->
  <text x="4" y="20" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" letter-spacing="1.6" fill="{t["accent"]}">01  ABOUT</text>
  <text x="4" y="54" font-family="{FONT_SERIF}" font-size="32" font-weight="700" fill="{t["ink"]}">Hello, I&apos;m <tspan font-style="italic" fill="{t["accent"]}">Rahul.</tspan></text>
  <line x1="290" y1="45" x2="876" y2="45" stroke="{t["divider"]}" stroke-width="1"/>

  <!-- Left macOS Terminal Window -->
  <rect x="0.75" y="74" width="548" height="218" rx="16" fill="{t["term_bg"]}" stroke="{t["border_accent"]}" stroke-width="1.1" opacity="0.96"/>
  <rect x="1.5" y="74.8" width="546.5" height="32" rx="15" fill="{t["term_bar"]}"/>
  <rect x="1.5" y="94" width="546.5" height="13" fill="{t["term_bar"]}"/>
  <circle cx="22" cy="90" r="5" fill="#FF5F56"/>
  <circle cx="40" cy="90" r="5" fill="#FFBD2E"/>
  <circle cx="58" cy="90" r="5" fill="#27C93F"/>
  <text x="274" y="94" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" fill="{t["term_dim"]}">rahul@bangalore:~</text>

  <text x="24" y="132" font-family="{FONT_MONO}" font-size="12.2" font-weight="700" fill="{t["term_prompt"]}">$ whoami</text>
  <text x="24" y="152" font-family="{FONT_MONO}" font-size="12" fill="{t["term_text"]}">Rahul Kumar Mahato | Software Engineer</text>

  <text x="24" y="180" font-family="{FONT_MONO}" font-size="12.2" font-weight="700" fill="{t["term_prompt"]}">$ cat education.txt</text>
  <text x="24" y="200" font-family="{FONT_MONO}" font-size="12" fill="{t["term_text"]}">B.E. CSE, VTU &apos;27 | CGPA 9.24 / 10 | 2x Elite NPTEL</text>

  <text x="24" y="228" font-family="{FONT_MONO}" font-size="12.2" font-weight="700" fill="{t["term_prompt"]}">$ cat build_focus.txt</text>
  <text x="24" y="248" font-family="{FONT_MONO}" font-size="12" fill="{t["term_text"]}">Cloud SaaS  .  Offline PWAs  .  RS485 IoT &amp; Applied ML</text>

  <text x="24" y="274" font-family="{FONT_MONO}" font-size="12.2" font-weight="700" fill="{t["term_prompt"]}">$ <tspan fill="{t["live"]}">ready</tspan><tspan fill="{t["term_prompt"]}"> _</tspan>
    <animate attributeName="opacity" values="1;0.35;1" dur="1.6s" repeatCount="indefinite"/>
  </text>

  <!-- Right Stacked Highlight Language Cards (like Reel 1 Java / Python cards) -->
  <rect x="568" y="74" width="311" height="101" rx="16" fill="{t["card_tint"]}" stroke="{t["border_accent"]}" stroke-width="1.1"/>
  <rect x="568" y="92" width="4" height="65" rx="2" fill="{t["accent"]}"/>
  <text x="592" y="102" font-family="{FONT_MONO}" font-size="10.4" font-weight="700" letter-spacing="1.2" fill="{t["accent"]}">PRIMARY LANGUAGE</text>
  <text x="592" y="138" font-family="{FONT_SERIF}" font-size="30" font-style="italic" font-weight="700" fill="{t["ink"]}">{esc(l1["name"])}</text>
  <text x="854" y="136" text-anchor="end" font-family="{FONT_MONO}" font-size="16" font-weight="700" fill="{t["accent"]}">{float(l1["percent"]):.1f}%</text>
  <text x="592" y="159" font-family="{FONT_SANS}" font-size="12" fill="{t["ink_muted"]}">FastAPI, Flask, ML pipelines &amp; Modbus</text>

  <rect x="568" y="191" width="311" height="101" rx="16" fill="{t["card_tint"]}" stroke="{t["border"]}" stroke-width="1.1"/>
  <rect x="568" y="209" width="4" height="65" rx="2" fill="{t["accent_bright"]}" opacity="0.8"/>
  <text x="592" y="219" font-family="{FONT_MONO}" font-size="10.4" font-weight="700" letter-spacing="1.2" fill="{t["ink_muted"]}">CORE ECOSYSTEM</text>
  <text x="592" y="255" font-family="{FONT_SERIF}" font-size="30" font-style="italic" font-weight="700" fill="{t["ink"]}">{esc(l2["name"])}</text>
  <text x="854" y="253" text-anchor="end" font-family="{FONT_MONO}" font-size="16" font-weight="700" fill="{t["accent"]}">{float(l2["percent"]):.1f}%</text>
  <text x="592" y="276" font-family="{FONT_SANS}" font-size="12" fill="{t["ink_muted"]}">React 19 PWAs, IndexedDB &amp; UI systems</text>
</svg>
'''


def render_projects_header(theme_name):
    t = THEMES[theme_name]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="62" viewBox="0 0 880 62" role="img" aria-label="02 Featured Projects">
  <text x="4" y="20" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" letter-spacing="1.6" fill="{t["accent"]}">02  PROJECTS</text>
  <text x="4" y="54" font-family="{FONT_SERIF}" font-size="32" font-weight="700" fill="{t["ink"]}">Things I&apos;ve <tspan font-style="italic" fill="{t["accent"]}">shipped.</tspan></text>
  <line x1="322" y1="45" x2="876" y2="45" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="876" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" fill="{t["ink_muted"]}">5+ PROJECTS  .  3 LIVE APPS</text>
</svg>
'''


def render_flow_diagram(flow_steps, x0, y0, t, slug):
    """Custom glowing vector architecture flowchart on right side of full-width project cards."""
    parts = []
    # 2x2 connected architecture node layout (clean, spacious, zero arrow glyphs!)
    coords = [(x0, y0), (x0 + 162, y0), (x0 + 162, y0 + 78), (x0, y0 + 78)]
    nw, nh = 136, 52

    # Smooth glowing connector lines with animated travelling light dots
    paths = [
        f"M {x0 + nw} {y0 + 26} H {x0 + 162}",
        f"M {x0 + 162 + nw / 2:.0f} {y0 + nh} V {y0 + 78}",
        f"M {x0 + 162} {y0 + 78 + 26} H {x0 + nw}",
    ]
    for idx, d in enumerate(paths):
        parts.append(f'<path d="{d}" fill="none" stroke="{t["border_accent"]}" stroke-width="1.4" opacity="0.72"/>')
        parts.append(
            f'<circle r="3" fill="{t["accent_bright"]}">'
            f'<animateMotion dur="{2.4 + idx * 0.4:.1f}s" repeatCount="indefinite" path="{d}"/>'
            f"</circle>"
        )

    for idx, ((title, sub), (nx, ny)) in enumerate(zip(flow_steps, coords)):
        stroke_c = t["accent"] if idx in (0, 3) else t["border_accent"]
        fill_c = t["card_deep"] if idx == 3 else t["card"]
        parts.append(
            f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="10" fill="{fill_c}" stroke="{stroke_c}" stroke-width="1.1"/>'
            f'<text x="{nx + nw / 2}" y="{ny + 22}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="{t["ink"]}">{esc(title)}</text>'
            f'<text x="{nx + nw / 2}" y="{ny + 39}" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.4" fill="{t["ink_muted"]}">{esc(sub)}</text>'
        )
    return "".join(parts)


def render_project_wide(proj, theme_name):
    """Reel 1 inspired full-width showcase card (880 x 226) with big KPIs & flow diagram."""
    t = THEMES[theme_name]
    w, h = 880, 226
    uid = f"proj-{proj['slug']}-{theme_name}"
    dot_col = t["live"] if proj["is_live"] else t["accent"]

    kpis_svg = []
    for i, (num, lbl) in enumerate(proj["kpis"]):
        kx = 34 + i * 154
        if i > 0:
            kpis_svg.append(f'<line x1="{kx - 16}" y1="132" x2="{kx - 16}" y2="172" stroke="{t["divider"]}" stroke-width="1"/>')
        kpis_svg.append(
            f'<text x="{kx}" y="156" font-family="{FONT_SERIF}" font-size="25" font-weight="700" fill="{t["accent"]}">{esc(num)}</text>'
            f'<text x="{kx}" y="172" font-family="{FONT_MONO}" font-size="9.8" fill="{t["ink_muted"]}">{esc(lbl)}</text>'
        )

    pills = []
    px = 34
    for tag in proj["tags"]:
        pw = max(68, len(tag) * 7.6 + 20)
        pills.append(
            f'<rect x="{px:.1f}" y="186" width="{pw:.1f}" height="24" rx="12" fill="{t["accent_soft"]}" stroke="{t["border_accent"]}" stroke-width="0.8"/>'
            f'<text x="{px + pw / 2:.1f}" y="201.8" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t["ink_secondary"]}">{esc(tag)}</text>'
        )
        px += pw + 8

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(proj["title"])} project showcase card">
  <defs>
    <clipPath id="{uid}-clip">
      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18"/>
    </clipPath>
    <radialGradient id="{uid}-glow" cx="84%" cy="50%" r="42%">
      <stop offset="0%" stop-color="{t["accent_glow"]}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{t["accent_glow"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g clip-path="url(#{uid}-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{t["card_tint"]}"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-glow)"/>
    <rect x="0" y="0" width="5" height="{h}" fill="{t["accent"]}" opacity="0.85"/>
  </g>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="none" stroke="{t["border_accent"]}" stroke-width="1.1" opacity="0.72"/>

  <!-- Left column: eyebrow, huge serif title, wrapped 2-line description, KPIs, tags -->
  <text x="34" y="34" font-family="{FONT_MONO}" font-size="10.4" font-weight="700" letter-spacing="1.2" fill="{t["ink_muted"]}">{esc(proj["num"])}  .  {esc(proj["category"])}</text>
  <circle cx="446" cy="30" r="3.6" fill="{dot_col}"/>
  <text x="456" y="34" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="0.8" fill="{dot_col}">{esc(proj["status"])}</text>

  <text x="34" y="74" font-family="{FONT_SERIF}" font-size="34" font-style="italic" font-weight="700" fill="{t["ink"]}">{esc(proj["title"])}</text>
  <text x="34" y="99" font-family="{FONT_SANS}" font-size="13.2" fill="{t["ink_secondary"]}">{esc(proj["desc_lines"][0])}</text>
  <text x="34" y="117" font-family="{FONT_SANS}" font-size="13.2" fill="{t["ink_secondary"]}">{esc(proj["desc_lines"][1])}</text>

  {"".join(kpis_svg)}
  {"".join(pills)}

  <!-- Vertical separator -->
  <line x1="534" y1="24" x2="534" y2="202" stroke="{t["divider"]}" stroke-width="1"/>

  <!-- Right column: custom glowing architecture flow diagram -->
  {render_flow_diagram(proj["flow"], 558, 48, t, proj["slug"])}
</svg>
'''


def render_skills_grid(theme_name):
    """Reel 1 inspired 03 SKILLS 3x2 grid."""
    t = THEMES[theme_name]
    w, h = 880, 272
    cards = []
    cw, ch, gx, gy = 282, 92, 17, 16
    for idx, (title, line1, line2) in enumerate(SKILL_CARDS):
        col = idx % 3
        row = idx // 3
        cx = col * (cw + gx)
        cy = 72 + row * (ch + gy)
        cards.append(
            f'<rect x="{cx + 0.75:.1f}" y="{cy}" width="{cw - 1.5:.1f}" height="{ch}" rx="14" fill="{t["card_tint"]}" stroke="{t["border"]}" stroke-width="1.1"/>'
            f'<rect x="{cx + 18:.1f}" y="{cy}" width="44" height="3" rx="1.5" fill="{t["accent"]}" opacity="0.85"/>'
            f'<text x="{cx + 20:.1f}" y="{cy + 30}" font-family="{FONT_SERIF}" font-size="17" font-weight="700" fill="{t["ink"]}">{esc(title)}</text>'
            f'<text x="{cx + 20:.1f}" y="{cy + 55}" font-family="{FONT_MONO}" font-size="10.4" font-weight="600" fill="{t["accent"]}">{esc(line1)}</text>'
            f'<text x="{cx + 20:.1f}" y="{cy + 74}" font-family="{FONT_SANS}" font-size="11.4" fill="{t["ink_muted"]}">{esc(line2)}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="03 Technical Skills 3x2 grid">
  <text x="4" y="20" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" letter-spacing="1.6" fill="{t["accent"]}">03  SKILLS</text>
  <text x="4" y="54" font-family="{FONT_SERIF}" font-size="32" font-weight="700" fill="{t["ink"]}">Tools of the <tspan font-style="italic" fill="{t["accent"]}">craft.</tspan></text>
  <line x1="274" y1="45" x2="876" y2="45" stroke="{t["divider"]}" stroke-width="1"/>
  {"".join(cards)}
</svg>
'''


def render_commit_log(data, theme_name):
    """Reel 1 + Reel 2 inspired 04 COMMIT LOG with top-right KPIs & wave heatmap."""
    t = THEMES[theme_name]
    w, h = 880, 354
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

    x0, y0 = 60, 184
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
                delay = round((c * 0.1 + r * 0.06) % 5.5, 2)
                cells.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2.8" fill="{t["levels"][lvl]}">'
                    f'<animate attributeName="fill" values="{t["levels"][lvl]};{t["accent_bright"]};{t["levels"][lvl]}" dur="5.5s" begin="{delay}s" repeatCount="indefinite"/>'
                    f"</rect>"
                )
            else:
                cells.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{sq}" height="{sq}" rx="2.8" fill="{t["levels"][lvl]}"/>')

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

    swatches = []
    sx = 738
    for lvl in range(5):
        swatches.append(f'<rect x="{sx}" y="313" width="11" height="11" rx="2.5" fill="{t["levels"][lvl]}"/>')
        sx += 15

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="04 Commit Log contribution heatmap">
  <defs>
    <clipPath id="cl-clip-{theme_name}">
      <rect x="{x0}" y="{y0}" width="{visible_weeks * pitch:.1f}" height="{7 * pitch:.1f}" rx="4"/>
    </clipPath>
    <linearGradient id="cl-wave-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["accent_glow"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["accent_glow"]}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{t["accent_glow"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <text x="4" y="20" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" letter-spacing="1.6" fill="{t["accent"]}">04  COMMIT LOG</text>
  <text x="4" y="54" font-family="{FONT_SERIF}" font-size="32" font-weight="700" fill="{t["ink"]}">A year of <tspan font-style="italic" fill="{t["accent"]}">building.</tspan></text>
  <line x1="292" y1="45" x2="876" y2="45" stroke="{t["divider"]}" stroke-width="1"/>

  <rect x="0.75" y="72" width="{w - 1.5}" height="278" rx="18" fill="{t["card_tint"]}" stroke="{t["border_accent"]}" stroke-width="1.1"/>

  <!-- Card top row: title + 4 giant serif KPIs (Reel 1 exact layout!) -->
  <text x="34" y="102" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="1.2" fill="{t["ink_muted"]}">COMMIT LOG  .  52-WEEK ACTIVITY</text>
  <text x="34" y="130" font-family="{FONT_SERIF}" font-size="22" font-style="italic" font-weight="700" fill="{t["ink"]}">One square at a time.</text>

  <rect x="34" y="138" width="96" height="18" rx="9" fill="{status_bg}"/>
  <circle cx="46" cy="147" r="2.8" fill="{status_col}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.5s" repeatCount="indefinite"/>
  </circle>
  <text x="55" y="150.3" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" letter-spacing="0.6" fill="{status_col}">{status_lbl}</text>

  <text x="506" y="128" text-anchor="end" font-family="{FONT_SERIF}" font-size="30" font-weight="700" fill="{t["ink"]}">{total_contrib:,}</text>
  <text x="506" y="146" text-anchor="end" font-family="{FONT_MONO}" font-size="9.4" fill="{t["ink_muted"]}">CONTRIBS</text>

  <text x="612" y="128" text-anchor="end" font-family="{FONT_SERIF}" font-size="30" font-weight="700" fill="{t["accent"]}">{cur_streak}</text>
  <text x="612" y="146" text-anchor="end" font-family="{FONT_MONO}" font-size="9.4" fill="{t["ink_muted"]}">STREAK</text>

  <text x="724" y="128" text-anchor="end" font-family="{FONT_SERIF}" font-size="30" font-weight="700" fill="{t["ink"]}">{lng_streak}</text>
  <text x="724" y="146" text-anchor="end" font-family="{FONT_MONO}" font-size="9.4" fill="{t["ink_muted"]}">LONGEST</text>

  <text x="844" y="128" text-anchor="end" font-family="{FONT_SERIF}" font-size="30" font-weight="700" fill="{t["accent"]}">{active_days}</text>
  <text x="844" y="146" text-anchor="end" font-family="{FONT_MONO}" font-size="9.4" fill="{t["ink_muted"]}">ACTIVE {day_noun.upper()}</text>

  <g>{"".join(month_labels)}</g>
  <g>{"".join(day_labels)}</g>
  <g>{"".join(cells)}</g>
  <g clip-path="url(#cl-clip-{theme_name})">
    <rect x="-140" y="{y0}" width="140" height="{7 * pitch:.1f}" fill="url(#cl-wave-{theme_name})">
      <animate attributeName="x" values="-140;880" dur="8s" repeatCount="indefinite"/>
    </rect>
  </g>

  <line x1="34" y1="300" x2="846" y2="300" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="34" y="323" font-family="{FONT_MONO}" font-size="10.4" fill="{t["ink_muted"]}">Peak: {max_count} ({esc(peak_date)})   .   Avg: {avg_active:.1f}/day   .   Best: {esc(best_wd)}   .   Private names hidden</text>
  <text x="728" y="323" text-anchor="end" font-family="{FONT_MONO}" font-size="9.6" fill="{t["ink_muted"]}">Less</text>
  {"".join(swatches)}
  <text x="818" y="323" font-family="{FONT_MONO}" font-size="9.6" fill="{t["ink_muted"]}">More</text>
</svg>
'''


def render_glance_footer(data, theme_name):
    """Reel 1 Recent Activity & Snapshot + Reel 2 animated git push progress bar."""
    t = THEMES[theme_name]
    w, h = 880, 212
    acts = []
    for idx, item in enumerate((data.get("recent_activity") or [])[:3]):
        ay = 64 + idx * 24
        dt_lbl = sanitize_text(item.get("date", ""), 10)
        txt = sanitize_text(item.get("text", ""), 88)
        acts.append(
            f'<circle cx="42" cy="{ay - 4}" r="3" fill="{t["accent"] if idx == 0 else t["ink_muted"]}"/>'
            f'<text x="58" y="{ay}" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="{t["accent"]}">{esc(dt_lbl)}</text>'
            f'<text x="136" y="{ay}" font-family="{FONT_SANS}" font-size="13" fill="{t["ink_secondary"]}">{esc(txt)}</text>'
        )

    total_contrib = int(data["total_contributions"])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Recent activity and git push status footer">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="128" rx="18" fill="{t["card_tint"]}" stroke="{t["border"]}" stroke-width="1.1"/>
  <text x="34" y="32" font-family="{FONT_MONO}" font-size="10.4" font-weight="700" letter-spacing="1.4" fill="{t["accent"]}">RECENT ACTIVITY</text>
  <text x="846" y="32" text-anchor="end" font-family="{FONT_MONO}" font-size="9.8" fill="{t["ink_muted"]}">UPDATED {esc(data.get("updated_label", "").upper())}  .  ANONYMIZED</text>
  {"".join(acts)}

  <!-- Reel 2 inspired CLI git push footer with smooth filling accent bar -->
  <text x="6" y="162" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" fill="{t["accent"]}">$ git push origin main</text>
  <text x="874" y="162" text-anchor="end" font-family="{FONT_MONO}" font-size="10.6" fill="{t["ink_muted"]}">profile: {total_contrib:,} contributions synced, done.</text>

  <rect x="6" y="176" width="868" height="10" rx="5" fill="{t["levels"][0]}"/>
  <rect x="6" y="176" width="868" height="10" rx="5" fill="{t["accent"]}">
    <animate attributeName="width" values="180;868;868;180" keyTimes="0;0.38;0.92;1" dur="7.5s" repeatCount="indefinite"/>
  </rect>
  <text x="6" y="205" font-family="{FONT_SERIF}" font-size="13.5" font-style="italic" font-weight="700" fill="{t["ink"]}">Rahul Kumar Mahato</text>
  <text x="874" y="204" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" fill="{t["live"]}">Everyone, is-live.</text>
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
    parser = argparse.ArgumentParser(description="Generate Reel-inspired editorial GitHub profile SVGs.")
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
