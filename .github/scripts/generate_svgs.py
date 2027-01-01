#!/usr/bin/env python3
"""
Generates custom GitHub dark-theme SVGs for nicaatt's Profile README:
  - assets/terminal-overview.svg : Classic macOS SSH terminal (original v1 design, enriched content, blinking cursor)
  - assets/activity-card.svg     : 3-column bento with animated real language logos, 26-week matrix & live snapshot
"""

from __future__ import annotations
import datetime
import json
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
                "totalCommitContributions": 31,
                "totalPullRequestContributions": 0,
                "totalRepositoryContributions": 2,
                "restrictedContributionsCount": 0,
                "contributionCalendar": {
                    "totalContributions": 33,
                    "weeks": [{"contributionDays": [{"contributionCount": 0, "date": "2026-01-01"}] * 7} for _ in range(52)],
                },
            },
        }
    }


def build_terminal_svg(data: dict) -> str:
    """Original v1 classic macOS terminal design — cleanly extended text inside + subtle blinking cursor."""
    user = data["user"]
    total_contrib = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    public_repos = user["repositories"]["totalCount"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="316" viewBox="0 0 900 316" role="img" aria-label="Terminal Overview">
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
      .dim {{ fill: #8b949e; }}
      @keyframes blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      .cursor {{ animation: blink 1.1s infinite; }}
    </style>
  </defs>

  <rect class="bg" x="0.5" y="0.5" width="899" height="315" rx="10"/>
  <path class="bar" d="M1,10 Q1,1 10,1 L890,1 Q899,1 899,10 L899,34 L1,34 Z"/>
  <line x1="1" y1="34" x2="899" y2="34" stroke="#21262d" stroke-width="1"/>
  <circle cx="20" cy="17.5" r="6" fill="#ff5f56"/>
  <circle cx="40" cy="17.5" r="6" fill="#ffbd2e"/>
  <circle cx="60" cy="17.5" r="6" fill="#27c93f"/>
  <text x="450" y="21.5" text-anchor="middle" class="title">nicaatt@github — ssh profile.sh</text>

  <text x="24" y="62" class="mono"><tspan class="prompt">nicaatt@github</tspan><tspan class="dim">:</tspan><tspan class="key">~</tspan><tspan class="dim">$ </tspan><tspan class="cmd">whoami --verbose</tspan></text>

  <g class="mono">
    <text x="24" y="88" class="key">Name</text><text x="122" y="88" class="dim">:</text><text x="138" y="88" class="val">Nicat Valiyev (@nicaatt) · Baku, Azerbaijan</text>
    <text x="24" y="110" class="key">Role</text><text x="122" y="110" class="dim">:</text><text x="138" y="110" class="val">Founder @ whoJudge? · IT Lead @ SPE Khazar · SteamSpace Azerbaijan</text>
    <text x="24" y="132" class="key">Previous</text><text x="122" y="132" class="dim">:</text><text x="138" y="132" class="val">Robotics Instructor @ Simurq Liseyi · R&amp;D Intern @ Enverson · AIESEC</text>
    <text x="24" y="154" class="key">Core Stack</text><text x="122" y="154" class="dim">:</text><text x="138" y="154" class="val">Java 21 · Spring Boot · JavaScript · TypeScript · React · Python · Arduino</text>
    <text x="24" y="176" class="key">Featured</text><text x="122" y="176" class="dim">:</text><text x="138" y="176" class="val"><tspan class="accent">SimuLab (DovreLab)</tspan><tspan class="dim"> — Circuit Simulator · </tspan><tspan class="accent">whoJudge?</tspan><tspan class="dim"> — Online Judge</tspan></text>
    <text x="24" y="198" class="key">Awards</text><text x="122" y="198" class="dim">:</text><text x="138" y="198" class="val">1st FLL Robot Design · 3rd WRO Future Engineers · Bronze Int'l STEAM</text>
    <text x="24" y="220" class="key">Interests</text><text x="122" y="220" class="dim">:</text><text x="138" y="220" class="val">Algorithms · Competitive Programming · Robotics · AI Agents · EdTech</text>
    <text x="24" y="242" class="key">LinkedIn</text><text x="122" y="242" class="dim">:</text><text x="138" y="242" class="val">linkedin.com/in/nicatvaliyev  ·  dovrelab.vercel.app</text>
    <text x="24" y="264" class="key">Joined</text><text x="122" y="264" class="dim">:</text><text x="138" y="264" class="val">May 2024  <tspan class="dim">|</tspan>  <tspan class="key">Repos:</tspan> <tspan class="accent">{public_repos}</tspan>  <tspan class="dim">|</tspan>  <tspan class="key">Contributions (1y):</tspan> <tspan class="accent">{total_contrib}</tspan></text>
  </g>

  <text x="24" y="294" class="mono"><tspan class="prompt">nicaatt@github</tspan><tspan class="dim">:</tspan><tspan class="key">~</tspan><tspan class="dim">$ </tspan><tspan class="accent cursor">_</tspan></text>
</svg>
"""


def language_icon_svg(lang: str, x: float, y: float, delay: float) -> str:
    """Crisp 18x18 vector brand logo for each language with smooth floating animation."""
    key = lang.lower()
    if key == "javascript":
        inner = (
            '<rect x="0" y="0" width="18" height="18" rx="3.5" fill="#f7df1e"/>'
            '<text x="14.5" y="14.5" text-anchor="end" font-family="Inter,Segoe UI,Arial,sans-serif" '
            'font-size="10.2" font-weight="800" fill="#111827">JS</text>'
        )
    elif key == "typescript":
        inner = (
            '<rect x="0" y="0" width="18" height="18" rx="3.5" fill="#3178c6"/>'
            '<text x="14.8" y="14.5" text-anchor="end" font-family="Inter,Segoe UI,Arial,sans-serif" '
            'font-size="10" font-weight="800" fill="#ffffff">TS</text>'
        )
    elif key == "html":
        inner = (
            '<path d="M2 1.5 L16 1.5 L14.7 15 L9 16.8 L3.3 15 Z" fill="#e34f26"/>'
            '<path d="M9 2.7 L14.7 2.7 L13.7 14 L9 15.4 Z" fill="#ef652a"/>'
            '<path d="M5.2 5.4 H12.8 L12.5 7.2 H7.1 L7.3 9 H12.3 L11.8 13.1 L9 13.9 L6.2 13.1 L6 10.9 H7.7 L7.8 11.9 L9 12.2 L10.2 11.9 L10.4 10.5 H5.7 Z" fill="#ffffff"/>'
        )
    elif key == "css":
        inner = (
            '<path d="M2 1.5 L16 1.5 L14.7 15 L9 16.8 L3.3 15 Z" fill="#1572b6"/>'
            '<path d="M9 2.7 L14.7 2.7 L13.7 14 L9 15.4 Z" fill="#33a9dc"/>'
            '<path d="M5.2 5.4 H12.8 L12.5 7.2 H7.6 L7.8 8.8 H12.4 L11.9 13.1 L9 13.9 L6.1 13.1 L5.9 11 H7.6 L7.7 11.9 L9 12.2 L10.3 11.9 L10.5 10.3 H6.1 L5.8 8.6 L10.6 7.1 H5.4 Z" fill="#ffffff"/>'
        )
    elif key == "java":
        inner = (
            '<rect x="0" y="0" width="18" height="18" rx="3.5" fill="#1e242c" stroke="#30363d" stroke-width="0.8"/>'
            # Steam curves
            '<path d="M7.2 7.2 C6.4 5.8 8.4 4.8 7.6 3.2" fill="none" stroke="#f89820" stroke-width="1.2" stroke-linecap="round"/>'
            '<path d="M10.4 7.0 C9.6 5.6 11.4 4.8 10.6 3.5" fill="none" stroke="#f89820" stroke-width="1.2" stroke-linecap="round"/>'
            # Cup body & handle
            '<path d="M4.8 8.4 H12.2 V11.4 C12.2 13.1 10.7 14.3 8.5 14.3 C6.3 14.3 4.8 13.1 4.8 11.4 Z" fill="#5382a1"/>'
            '<path d="M12.2 9.1 H13.4 C14.3 9.1 14.8 9.7 14.8 10.5 C14.8 11.3 14.3 11.9 13.4 11.9 H12.2" fill="none" stroke="#5382a1" stroke-width="1.3"/>'
            '<line x1="4.4" y1="15.3" x2="13.2" y2="15.3" stroke="#f89820" stroke-width="1.3" stroke-linecap="round"/>'
        )
    elif key == "python":
        inner = (
            '<rect x="0" y="0" width="18" height="18" rx="3.5" fill="#1e242c" stroke="#30363d" stroke-width="0.8"/>'
            '<path d="M9 3 C6.5 3 6.7 4.2 6.7 4.2 V5.6 H9.1 V6.1 H5.4 C5.4 6.1 3.6 5.9 3.6 8.5 C3.6 11.1 5.1 11 5.1 11 H6.2 V9.7 C6.2 9.7 6.1 8.2 7.7 8.2 H10.2 C10.2 8.2 11.6 8.2 11.6 6.8 V4.5 C11.6 4.5 11.8 3 9 3 Z" fill="#3776ab"/>'
            '<path d="M9 15 C11.5 15 11.3 13.8 11.3 13.8 V12.4 H8.9 V11.9 H12.6 C12.6 11.9 14.4 12.1 14.4 9.5 C14.4 6.9 12.9 7 12.9 7 H11.8 V8.3 C11.8 8.3 11.9 9.8 10.3 9.8 H7.8 C7.8 9.8 6.4 9.8 6.4 11.2 V13.5 C6.4 13.5 6.2 15 9 15 Z" fill="#ffd43b"/>'
            '<circle cx="7.8" cy="4.4" r="0.7" fill="#ffffff"/>'
            '<circle cx="10.2" cy="13.6" r="0.7" fill="#111827"/>'
        )
    else:
        inner = (
            '<rect x="0" y="0" width="18" height="18" rx="3.5" fill="#21262d" stroke="#38bdf8" stroke-width="1"/>'
            '<text x="9" y="12.5" text-anchor="middle" font-family="monospace" font-size="9" font-weight="700" fill="#38bdf8">&lt;/&gt;</text>'
        )

    return (
        f'<g transform="translate({x:.1f}, {y:.1f})">'
        f'<g class="lang-icon" style="animation-delay:{delay:.2f}s">{inner}</g>'
        f'</g>'
    )


def build_activity_svg(data: dict) -> str:
    """Clean neutral GitHub-dark 3-column bento with animated real language logos + 26-week matrix + KPIs."""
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

    lang_bytes: dict[str, int] = {}
    for repo in user["repositories"].get("nodes", []):
        for edge in repo.get("languages", {}).get("edges", []):
            lname = edge["node"]["name"]
            lang_bytes[lname] = lang_bytes.get(lname, 0) + edge["size"]
    if not lang_bytes:
        lang_bytes = {"JavaScript": 126345, "HTML": 29477, "CSS": 22076, "Java": 9526}

    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:4]
    tot_b = sum(v for _, v in sorted_langs) or 1

    # Authentic brand colors (balanced — not overly green!)
    lang_colors = {
        "JavaScript": "#f7df1e",
        "TypeScript": "#3178c6",
        "HTML": "#e34f26",
        "CSS": "#33a9dc",
        "Java": "#f89820",
        "Python": "#3776ab",
    }
    fallback_cols = ["#f7df1e", "#e34f26", "#33a9dc", "#f89820"]

    seg_x = 36.0
    seg_w = 258.0
    segs = []
    lrows = []
    for idx, (lname, size) in enumerate(sorted_langs):
        pct = size / tot_b * 100.0
        col = lang_colors.get(lname, fallback_cols[idx % len(fallback_cols)])
        w = max(3.0, seg_w * (size / tot_b))
        segs.append(f'<rect x="{seg_x:.1f}" y="66" width="{w:.1f}" height="8" fill="{col}"/>')
        seg_x += w

        ry = 104 + idx * 26
        icon = language_icon_svg(lname, 36.0, ry - 13.5, idx * 0.45)
        lrows.append(
            f'{icon}'
            f'<text x="62" y="{ry}" class="sans" font-size="12.5" font-weight="500" fill="#e6edf3">{lname}</text>'
            f'<rect x="150" y="{ry - 8}" width="92" height="5" rx="2.5" fill="#21262d"/>'
            f'<rect class="bar-grow" style="animation-delay:{idx * 0.15:.2f}s" x="150" y="{ry - 8}" width="{max(4.0, 92.0 * (pct / 100.0)):.1f}" height="5" rx="2.5" fill="{col}"/>'
            f'<text x="294" y="{ry}" text-anchor="end" class="mono" font-size="11.2" fill="#8b949e">{pct:4.1f}%</text>'
        )

    # 26-week matrix
    dots = []
    gx0, gy0 = 344, 72
    step_x, step_y = 13.2, 14.5
    while len(weeks_26) < 26:
        weeks_26.insert(0, {"contributionDays": [{"contributionCount": 0}] * 7})

    active_idx = 0
    for wi, w in enumerate(weeks_26):
        days = w.get("contributionDays", [])
        for di in range(7):
            c = days[di].get("contributionCount", 0) if di < len(days) else 0
            cx = gx0 + wi * step_x
            cy = gy0 + di * step_y
            if c == 0:
                dots.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="9.5" height="9.5" rx="2.5" fill="#1c232d"/>')
            else:
                fill = "#166534" if c <= 2 else ("#22c55e" if c <= 5 else "#4ade80")
                delay = (active_idx % 6) * 0.35
                active_idx += 1
                dots.append(
                    f'<rect class="cell-pulse" style="animation-delay:{delay:.2f}s" '
                    f'x="{cx:.1f}" y="{cy:.1f}" width="9.5" height="9.5" rx="2.5" fill="{fill}"/>'
                )

    stars_lbl = "★"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="222" viewBox="0 0 900 222" role="img" aria-label="GitHub Activity &amp; Stack">
  <defs>
    <clipPath id="lClip"><rect x="36" y="66" width="258" height="8" rx="4"/></clipPath>
    <linearGradient id="shimmerGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      @keyframes floatIcon {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-2.4px); }}
      }}
      @keyframes pulseCell {{
        0%, 100% {{ opacity: 0.72; }}
        50% {{ opacity: 1; }}
      }}
      @keyframes shimmerSweep {{
        0% {{ transform: translateX(-120px); }}
        100% {{ transform: translateX(340px); }}
      }}
      @keyframes liveDot {{
        0%, 100% {{ opacity: 0.4; }}
        50% {{ opacity: 1; }}
      }}
      .lang-icon {{ animation: floatIcon 2.6s ease-in-out infinite; }}
      .cell-pulse {{ animation: pulseCell 2.8s ease-in-out infinite; }}
      .shimmer {{ animation: shimmerSweep 3.4s linear infinite; }}
      .live-dot {{ animation: liveDot 1.8s ease-in-out infinite; }}
    </style>
  </defs>

  <!-- Outer Frame -->
  <rect x="0.5" y="0.5" width="899" height="221" rx="12" fill="#0d1117" stroke="#30363d" stroke-width="1"/>

  <!-- Card 1: Languages with Animated Brand Logos -->
  <rect x="18" y="18" width="294" height="186" rx="9" fill="#161b22" stroke="#262c36" stroke-width="1"/>
  <text x="36" y="44" class="sans" font-size="13.5" font-weight="600" fill="#f0f6fc">Languages</text>
  <text x="294" y="44" text-anchor="end" class="mono" font-size="10" fill="#8b949e">PUBLIC CODE</text>
  <g clip-path="url(#lClip)">
    {''.join(segs)}
    <rect class="shimmer" x="36" y="66" width="80" height="8" fill="url(#shimmerGrad)"/>
  </g>
  {''.join(lrows)}

  <!-- Card 2: 26-Week Activity Matrix -->
  <rect x="326" y="18" width="374" height="186" rx="9" fill="#161b22" stroke="#262c36" stroke-width="1"/>
  <text x="344" y="44" class="sans" font-size="13.5" font-weight="600" fill="#f0f6fc">Activity Matrix</text>
  <circle class="live-dot" cx="595" cy="40.5" r="3" fill="#4ade80"/>
  <text x="682" y="44" text-anchor="end" class="mono" font-size="10" fill="#8b949e">LAST 26 WEEKS</text>
  {''.join(dots)}
  <text x="344" y="191" class="mono" font-size="9.5" fill="#8b949e">6M AGO</text>
  <text x="682" y="191" text-anchor="end" class="mono" font-size="9.5" fill="#8b949e">SYNCED {today}</text>

  <!-- Card 3: Snapshot -->
  <rect x="714" y="18" width="168" height="186" rx="9" fill="#161b22" stroke="#262c36" stroke-width="1"/>
  <text x="730" y="44" class="sans" font-size="13.5" font-weight="600" fill="#f0f6fc">Snapshot</text>

  <text x="730" y="82" class="mono" font-size="22" font-weight="700" fill="#4ade80">{total_contrib}</text>
  <text x="730" y="98" class="mono" font-size="10" fill="#8b949e">CONTRIBUTIONS (1Y)</text>

  <line x1="730" y1="112" x2="866" y2="112" stroke="#262c36" stroke-width="1"/>

  <text x="730" y="138" class="mono" font-size="16" font-weight="700" fill="#f0f6fc">{commits}</text>
  <text x="798" y="138" class="mono" font-size="16" font-weight="700" fill="#38bdf8">{active_days}</text>
  <text x="730" y="153" class="mono" font-size="9.5" fill="#8b949e">COMMITS</text>
  <text x="798" y="153" class="mono" font-size="9.5" fill="#8b949e">ACTIVE DAYS</text>

  <line x1="730" y1="166" x2="866" y2="166" stroke="#262c36" stroke-width="1"/>
  <text x="730" y="189" class="mono" font-size="11.5" fill="#c9d1d9"><tspan fill="#f0f6fc" font-weight="700">{public_repos}</tspan> repos  ·  <tspan fill="#fbbf24" font-weight="700">{total_stars}</tspan> {stars_lbl}</text>
</svg>
"""


def main() -> None:
    data = fetch_github_data()
    (ASSETS / "terminal-overview.svg").write_text(build_terminal_svg(data), encoding="utf-8")
    (ASSETS / "activity-card.svg").write_text(build_activity_svg(data), encoding="utf-8")
    print("Generated terminal-overview.svg and activity-card.svg in", ASSETS)


if __name__ == "__main__":
    main()
