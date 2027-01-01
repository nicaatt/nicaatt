#!/usr/bin/env python3
"""
Generates custom SVGs for nicaatt's GitHub Profile README:
  - assets/hero.svg     : Minimal editorial hero with emerald oscilloscope signal motif
  - assets/terminal.svg : Classic macOS-style SSH terminal overview (expanded profile)
  - assets/activity.svg : 3-column bento (languages, 26-week emerald dot heatmap, live stats)
"""

from __future__ import annotations
import datetime
import json
import math
import os
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "nicaatt")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("METRICS_TOKEN") or ""
ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)


def gh_graphql(query: str, variables: dict) -> dict | None:
    if not GITHUB_TOKEN:
        return None
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "nicaatt-profile-telemetry",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            if "errors" in payload:
                print("GraphQL errors:", payload["errors"])
                return None
            return payload.get("data")
    except Exception as exc:
        print("GraphQL fetch failed:", exc)
        return None


def fetch_github_data() -> dict:
    fallback_file = os.environ.get("LOCAL_FALLBACK_JSON")
    if fallback_file and Path(fallback_file).exists():
        with open(fallback_file, "r", encoding="utf-8-sig") as f:
            raw = json.load(f)
            return raw.get("data", raw)

    query = """
    query($login: String!) {
      user(login: $login) {
        name
        login
        createdAt
        followers { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
          totalCount
          nodes {
            name
            stargazerCount
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name color }
              }
            }
          }
        }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalRepositoryContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionCount
                date
              }
            }
          }
        }
      }
    }
    """
    data = gh_graphql(query, {"login": USERNAME})
    if data and data.get("user"):
        return data

    return {
        "user": {
            "name": "Nicat Valiyev",
            "login": USERNAME,
            "createdAt": "2024-05-11T07:15:33Z",
            "followers": {"totalCount": 0},
            "repositories": {
                "totalCount": 2,
                "nodes": [
                    {
                        "name": "DovreLab",
                        "stargazerCount": 1,
                        "languages": {
                            "edges": [
                                {"size": 126345, "node": {"name": "JavaScript", "color": "#f1e05a"}},
                                {"size": 29477, "node": {"name": "HTML", "color": "#e34c26"}},
                                {"size": 22076, "node": {"name": "CSS", "color": "#563d7c"}},
                                {"size": 9526, "node": {"name": "Java", "color": "#b07219"}},
                            ]
                        },
                    }
                ],
            },
            "contributionsCollection": {
                "totalCommitContributions": 12,
                "totalPullRequestContributions": 0,
                "totalRepositoryContributions": 2,
                "restrictedContributionsCount": 0,
                "contributionCalendar": {
                    "totalContributions": 14,
                    "weeks": [{"contributionDays": [{"contributionCount": 0, "date": "2026-01-01"}] * 7} for _ in range(52)],
                },
            },
        }
    }


def build_hero_svg() -> str:
    # Generate a clean, smooth emerald oscilloscope / modulated sine wave on the right side
    wave1 = []
    wave2 = []
    for i in range(65):
        t = i / 64.0
        x = 610.0 + t * 265.0
        env = math.sin(t * math.pi)  # fade smoothly at edges
        y1 = 86.0 + math.sin(t * math.pi * 4.5) * 34.0 * env
        y2 = 86.0 + math.cos(t * math.pi * 3.0 + 0.8) * 20.0 * env
        wave1.append(f"{x:.1f},{y1:.1f}")
        wave2.append(f"{x:.1f},{y2:.1f}")

    # Sample glowing nodes along wave1
    node_pts = []
    for idx in (14, 28, 42, 52):
        px, py = wave1[idx].split(",")
        node_pts.append(
            f'<circle cx="{px}" cy="{py}" r="6.5" fill="#4ade80" fill-opacity="0.16"/>'
            f'<circle cx="{px}" cy="{py}" r="2.8" fill="#4ade80"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="216" viewBox="0 0 900 216" role="img" aria-label="Nicat Valiyev — Software &amp; Robotics">
  <defs>
    <linearGradient id="hBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0d1117"/>
      <stop offset="100%" stop-color="#111920"/>
    </linearGradient>
    <linearGradient id="hWave" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#22c55e" stop-opacity="0.15"/>
      <stop offset="50%" stop-color="#4ade80" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.25"/>
    </linearGradient>
    <linearGradient id="hWave2" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.05"/>
      <stop offset="50%" stop-color="#38bdf8" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#4ade80" stop-opacity="0.05"/>
    </linearGradient>
    <linearGradient id="logoGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#4ade80"/>
      <stop offset="100%" stop-color="#10b981"/>
    </linearGradient>
    <radialGradient id="hGlow" cx="82%" cy="42%" r="36%">
      <stop offset="0%" stop-color="#22c55e" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#22c55e" stop-opacity="0"/>
    </radialGradient>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="899" height="215" rx="12" fill="url(#hBg)" stroke="#30363d" stroke-width="1"/>
  <rect x="1" y="1" width="898" height="214" rx="11.5" fill="url(#hGlow)"/>

  <!-- Right-side subtle oscilloscope signal artwork -->
  <g>
    <line x1="610" y1="86" x2="875" y2="86" stroke="#21262d" stroke-width="1" stroke-dasharray="3 4"/>
    <line x1="610" y1="48" x2="875" y2="48" stroke="#1b222a" stroke-width="1"/>
    <line x1="610" y1="124" x2="875" y2="124" stroke="#1b222a" stroke-width="1"/>
    <polyline points="{' '.join(wave2)}" fill="none" stroke="url(#hWave2)" stroke-width="1.6" stroke-linecap="round"/>
    <polyline points="{' '.join(wave1)}" fill="none" stroke="url(#hWave)" stroke-width="2.2" stroke-linecap="round"/>
    {''.join(node_pts)}
    <text x="874" y="38" text-anchor="end" class="mono" font-size="9.5" fill="#485665">SIG // 60Hz</text>
  </g>

  <!-- Brand Emblem + Name -->
  <g transform="translate(34, 32)">
    <rect x="0" y="0" width="46" height="46" rx="11" fill="url(#logoGrad)"/>
    <path d="M 26 9 L 14 25 L 22.5 25 L 20 37 L 32 21 L 23.5 21 Z" fill="#07130c"/>
    <text x="62" y="29" class="sans" font-size="32" font-weight="700" letter-spacing="-0.8" fill="#f0f6fc">Nicat Valiyev</text>
    <text x="274" y="27" class="mono" font-size="13.5" font-weight="500" fill="#4ade80">@nicaatt</text>
    <text x="62" y="50" class="mono" font-size="12.5" fill="#8b949e">Founder @ <tspan fill="#e6edf3">whoJudge?</tspan>  ·  IT Lead @ <tspan fill="#e6edf3">SPE Khazar</tspan>  ·  Robotics &amp; Software</text>
  </g>

  <!-- Crisp summary -->
  <text x="34" y="122" class="sans" font-size="14" fill="#c9d1d9">Building competitive programming judges, browser-based electronic circuit simulators,</text>
  <text x="34" y="143" class="sans" font-size="14" fill="#8b949e">and autonomous robotics systems — bridging backend software with real hardware in Baku.</text>

  <!-- Clean footer bar inside hero (no heavy boxes) -->
  <line x1="34" y1="168" x2="866" y2="168" stroke="#21262d" stroke-width="1"/>
  <g transform="translate(34, 193)" class="mono" font-size="11.5">
    <circle cx="5" cy="-4" r="3.5" fill="#fbbf24"/>
    <text x="16" y="0" fill="#c9d1d9">1st FLL Robot Design</text>

    <circle cx="192" cy="-4" r="3.5" fill="#4ade80"/>
    <text x="203" y="0" fill="#c9d1d9">3rd WRO Future Engineers</text>

    <circle cx="408" cy="-4" r="3.5" fill="#38bdf8"/>
    <text x="419" y="0" fill="#c9d1d9">Bronze Int'l STEAM Festival</text>

    <text x="832" y="0" text-anchor="end" fill="#4ade80">Baku, Azerbaijan</text>
  </g>
</svg>
"""


def build_terminal_svg(data: dict) -> str:
    """Classic macOS terminal overview (original design kept, enriched with full profile)."""
    user = data["user"]
    cc = user["contributionsCollection"]
    total_contrib = cc["contributionCalendar"]["totalContributions"]
    public_repos = user["repositories"]["totalCount"]
    today = datetime.date.today().isoformat()

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="358" viewBox="0 0 900 358" role="img" aria-label="Terminal Overview">
  <defs>
    <style>
      .bg {{ fill: #0d1117; stroke: #30363d; stroke-width: 1; }}
      .bar {{ fill: #161b22; }}
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 13px; }}
      .title {{ fill: #8b949e; font-size: 12px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
      .prompt {{ fill: #4ade80; font-weight: 600; }}
      .cmd {{ fill: #e6edf3; }}
      .key {{ fill: #38bdf8; }}
      .val {{ fill: #c9d1d9; }}
      .accent {{ fill: #4ade80; }}
      .gold {{ fill: #fbbf24; }}
      .dim {{ fill: #8b949e; }}
    </style>
  </defs>

  <rect class="bg" x="0.5" y="0.5" width="899" height="357" rx="10"/>
  <path class="bar" d="M1,10 Q1,1 10,1 L890,1 Q899,1 899,10 L899,34 L1,34 Z"/>
  <line x1="1" y1="34" x2="899" y2="34" stroke="#21262d" stroke-width="1"/>
  <circle cx="20" cy="17.5" r="6" fill="#ff5f56"/>
  <circle cx="40" cy="17.5" r="6" fill="#ffbd2e"/>
  <circle cx="60" cy="17.5" r="6" fill="#27c93f"/>
  <text x="450" y="21.5" text-anchor="middle" class="title">nicaatt@github — ssh profile.sh</text>

  <!-- Command 1: whoami -->
  <text x="24" y="62" class="mono"><tspan class="prompt">nicaatt@github</tspan><tspan class="dim">:</tspan><tspan class="key">~</tspan><tspan class="dim">$ </tspan><tspan class="cmd">whoami --verbose</tspan></text>

  <g class="mono">
    <text x="24" y="89" class="key">Name</text><text x="122" y="89" class="dim">:</text><text x="138" y="89" class="val">Nicat Valiyev (@nicaatt)  ·  Baku, Azerbaijan</text>
    <text x="24" y="112" class="key">Current</text><text x="122" y="112" class="dim">:</text><text x="138" y="112" class="val"><tspan class="accent">Founder</tspan> @ whoJudge?  ·  <tspan class="accent">IT Lead</tspan> @ SPE Khazar  ·  SteamSpace AZ</text>
    <text x="24" y="135" class="key">Previous</text><text x="122" y="135" class="dim">:</text><text x="138" y="135" class="val">Robotics Instructor @ Simurq Liseyi  ·  R&amp;D Intern @ Enverson  ·  AIESEC</text>
    <text x="24" y="158" class="key">Core Stack</text><text x="122" y="158" class="dim">:</text><text x="138" y="158" class="val">Java 21 · Spring Boot · JavaScript · TypeScript · React · Python · Arduino</text>
    <text x="24" y="181" class="key">Featured</text><text x="122" y="181" class="dim">:</text><text x="138" y="181" class="val"><tspan class="accent">SimuLab (DovreLab)</tspan> — Browser Circuit Simulator  ·  <tspan class="accent">whoJudge?</tspan> — Online Judge</text>
    <text x="24" y="204" class="key">Awards</text><text x="122" y="204" class="dim">:</text><text x="138" y="204" class="val"><tspan class="gold">1st FLL Robot Design</tspan> · 3rd WRO Future Engineers · Bronze Int'l STEAM</text>
    <text x="24" y="227" class="key">Certs</text><text x="122" y="227" class="dim">:</text><text x="138" y="227" class="val">Google Data Analytics &amp; Cybersecurity · Cisco/IBM AI · DeepLearning.AI</text>
    <text x="24" y="250" class="key">Links</text><text x="122" y="250" class="dim">:</text><text x="138" y="250" class="val">linkedin.com/in/nicatvaliyev  ·  dovrelab.vercel.app</text>
  </g>

  <!-- Command 2: live status -->
  <line x1="24" y1="270" x2="876" y2="270" stroke="#21262d" stroke-width="1"/>
  <text x="24" y="294" class="mono"><tspan class="prompt">nicaatt@github</tspan><tspan class="dim">:</tspan><tspan class="key">~</tspan><tspan class="dim">$ </tspan><tspan class="cmd">gh status --live</tspan></text>
  <text x="24" y="317" class="mono"><tspan class="accent">✓ </tspan><tspan class="val">Public repos: </tspan><tspan class="accent">{public_repos}</tspan><tspan class="dim">  |  </tspan><tspan class="val">Contributions (1y): </tspan><tspan class="accent">{total_contrib}</tspan><tspan class="dim">  |  </tspan><tspan class="val">Synced: </tspan><tspan class="key">{today}</tspan></text>
  <text x="24" y="341" class="mono"><tspan class="prompt">nicaatt@github</tspan><tspan class="dim">:</tspan><tspan class="key">~</tspan><tspan class="dim">$ </tspan><tspan class="accent">█</tspan></text>
</svg>
"""


def build_activity_svg(data: dict) -> str:
    """Original 3-column bento: language breakdown + 26-week emerald dot matrix + live KPIs."""
    user = data["user"]
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    all_weeks = cal["weeks"]
    weeks_26 = all_weeks[-26:]
    total_contrib = cal["totalContributions"]
    commits = cc.get("totalCommitContributions", 0)
    public_repos = user["repositories"]["totalCount"]
    total_stars = sum(n.get("stargazerCount", 0) for n in user["repositories"].get("nodes", []))
    today = datetime.date.today().isoformat()

    active_days = sum(
        1 for w in all_weeks for d in w.get("contributionDays", []) if d.get("contributionCount", 0) > 0
    )

    # Languages from owned public repos
    lang_bytes: dict[str, int] = {}
    for repo in user["repositories"].get("nodes", []):
        for edge in repo.get("languages", {}).get("edges", []):
            lname = edge["node"]["name"]
            lang_bytes[lname] = lang_bytes.get(lname, 0) + edge["size"]
    if not lang_bytes:
        lang_bytes = {"JavaScript": 126345, "HTML": 29477, "CSS": 22076, "Java": 9526}

    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:4]
    tot_b = sum(v for _, v in sorted_langs) or 1
    lang_colors = {
        "JavaScript": "#4ade80",
        "TypeScript": "#38bdf8",
        "Java": "#22c55e",
        "Python": "#2dd4bf",
        "HTML": "#10b981",
        "CSS": "#60a5fa",
    }
    fallback_cols = ["#4ade80", "#38bdf8", "#2dd4bf", "#22c55e"]

    # Stacked segmented bar + 4 crisp rows in Left Bento Card (x=18..312)
    seg_x = 36.0
    seg_w = 258.0
    segs = []
    lrows = []
    for idx, (lname, size) in enumerate(sorted_langs):
        pct = size / tot_b * 100.0
        col = lang_colors.get(lname, fallback_cols[idx % len(fallback_cols)])
        w = max(3.0, seg_w * (size / tot_b))
        segs.append(f'<rect x="{seg_x:.1f}" y="68" width="{w:.1f}" height="8" fill="{col}"/>')
        seg_x += w
        ry = 104 + idx * 24
        lrows.append(
            f'<circle cx="42" cy="{ry - 4}" r="4" fill="{col}"/>'
            f'<text x="54" y="{ry}" class="sans" font-size="12.5" fill="#e6edf3">{lname}</text>'
            f'<text x="294" y="{ry}" text-anchor="end" class="mono" font-size="11.5" fill="#8b949e">{pct:4.1f}%</text>'
        )

    # Center Bento Card (x=326..692): 26-week tactile emerald rounded-dot matrix
    dots = []
    gx0, gy0 = 344, 72
    step_x, step_y = 13.2, 14.5
    while len(weeks_26) < 26:
        weeks_26.insert(0, {"contributionDays": [{"contributionCount": 0}] * 7})

    for wi, w in enumerate(weeks_26):
        days = w.get("contributionDays", [])
        for di in range(7):
            c = days[di].get("contributionCount", 0) if di < len(days) else 0
            if c == 0:
                fill = "#1c232d"
            elif c <= 2:
                fill = "#166534"
            elif c <= 5:
                fill = "#22c55e"
            else:
                fill = "#4ade80"
            cx = gx0 + wi * step_x
            cy = gy0 + di * step_y
            dots.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="9.5" height="9.5" rx="2.5" fill="{fill}"/>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="210" viewBox="0 0 900 210" role="img" aria-label="GitHub Activity &amp; Stack">
  <defs>
    <clipPath id="lClip"><rect x="36" y="68" width="258" height="8" rx="4"/></clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    </style>
  </defs>

  <!-- Outer Frame -->
  <rect x="0.5" y="0.5" width="899" height="209" rx="12" fill="#0d1117" stroke="#30363d" stroke-width="1"/>

  <!-- Card 1: Languages -->
  <rect x="18" y="18" width="294" height="174" rx="9" fill="#161b22" stroke="#262c36" stroke-width="1"/>
  <text x="36" y="44" class="sans" font-size="13.5" font-weight="600" fill="#f0f6fc">Languages</text>
  <text x="294" y="44" text-anchor="end" class="mono" font-size="10" fill="#8b949e">PUBLIC CODE</text>
  <g clip-path="url(#lClip)">{''.join(segs)}</g>
  {''.join(lrows)}

  <!-- Card 2: 26-Week Emerald Matrix -->
  <rect x="326" y="18" width="374" height="174" rx="9" fill="#161b22" stroke="#262c36" stroke-width="1"/>
  <text x="344" y="44" class="sans" font-size="13.5" font-weight="600" fill="#f0f6fc">Activity Matrix</text>
  <text x="682" y="44" text-anchor="end" class="mono" font-size="10" fill="#4ade80">LAST 26 WEEKS</text>
  {''.join(dots)}
  <text x="344" y="182" class="mono" font-size="9.5" fill="#8b949e">6M AGO</text>
  <text x="682" y="182" text-anchor="end" class="mono" font-size="9.5" fill="#8b949e">SYNCED {today}</text>

  <!-- Card 3: Live KPIs -->
  <rect x="714" y="18" width="168" height="174" rx="9" fill="#161b22" stroke="#262c36" stroke-width="1"/>
  <text x="730" y="44" class="sans" font-size="13.5" font-weight="600" fill="#f0f6fc">Snapshot</text>

  <text x="730" y="79" class="mono" font-size="20" font-weight="700" fill="#4ade80">{total_contrib}</text>
  <text x="730" y="94" class="mono" font-size="10" fill="#8b949e">CONTRIBUTIONS (1Y)</text>

  <line x1="730" y1="106" x2="866" y2="106" stroke="#262c36" stroke-width="1"/>

  <text x="730" y="131" class="mono" font-size="16" font-weight="700" fill="#f0f6fc">{commits}</text>
  <text x="798" y="131" class="mono" font-size="16" font-weight="700" fill="#38bdf8">{active_days}</text>
  <text x="730" y="145" class="mono" font-size="9.5" fill="#8b949e">COMMITS</text>
  <text x="798" y="145" class="mono" font-size="9.5" fill="#8b949e">ACTIVE DAYS</text>

  <line x1="730" y1="156" x2="866" y2="156" stroke="#262c36" stroke-width="1"/>
  <text x="730" y="177" class="mono" font-size="11" fill="#c9d1d9"><tspan fill="#4ade80" font-weight="700">{public_repos}</tspan> repos  ·  <tspan fill="#fbbf24" font-weight="700">{total_stars}</tspan> ★</text>
</svg>
"""


def main() -> None:
    data = fetch_github_data()
    (ASSETS / "hero.svg").write_text(build_hero_svg(), encoding="utf-8")
    (ASSETS / "terminal.svg").write_text(build_terminal_svg(data), encoding="utf-8")
    (ASSETS / "activity.svg").write_text(build_activity_svg(data), encoding="utf-8")
    print("Generated hero.svg, terminal.svg, and activity.svg in", ASSETS)


if __name__ == "__main__":
    main()
