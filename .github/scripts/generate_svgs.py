#!/usr/bin/env python3
"""
Generates custom emerald-obsidian SVG cards for nicaatt's GitHub Profile README:
  - assets/hero.svg      : Bespoke asymmetric developer identity card (PCB trace aesthetic)
  - assets/terminal.svg  : Upgraded interactive SSH terminal overview
  - assets/telemetry.svg : Live GitHub language & 52-week contribution telemetry card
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
            if "data" in raw:
                return raw["data"]
            return raw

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

    # Fallback snapshot if run without token locally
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
                "totalCommitContributions": 4,
                "totalPullRequestContributions": 0,
                "totalRepositoryContributions": 1,
                "restrictedContributionsCount": 0,
                "contributionCalendar": {
                    "totalContributions": 5,
                    "weeks": [{"contributionDays": [{"contributionCount": 0, "date": "2026-01-01"}] * 7} for _ in range(52)],
                },
            },
        }
    }


def build_hero_svg() -> str:
    # Subtle PCB / schematic geometric trace lines in the background (emerald-pine palette)
    return """<svg xmlns="http://www.w3.org/2000/svg" width="900" height="330" viewBox="0 0 900 330" role="img" aria-label="Nicat Valiyev — Developer Profile">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070d0b"/>
      <stop offset="55%" stop-color="#091310"/>
      <stop offset="100%" stop-color="#0b1814"/>
    </linearGradient>
    <linearGradient id="nameAccent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#34d399"/>
      <stop offset="55%" stop-color="#4ade80"/>
      <stop offset="100%" stop-color="#2dd4bf"/>
    </linearGradient>
    <linearGradient id="topEdge" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#10b981" stop-opacity="0"/>
      <stop offset="22%" stop-color="#34d399" stop-opacity="0.9"/>
      <stop offset="50%" stop-color="#2dd4bf" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#10b981" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="glowLeft" cx="18%" cy="22%" r="48%">
      <stop offset="0%" stop-color="#10b981" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#10b981" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowRight" cx="85%" cy="75%" r="45%">
      <stop offset="0%" stop-color="#2dd4bf" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="#2dd4bf" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dotGrid" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.85" fill="#34d399" fill-opacity="0.11"/>
    </pattern>
    <style>
      .mono { font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
      .sans { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif; }
      .serif-it { font-family: Georgia, 'Times New Roman', serif; font-style: italic; }
    </style>
  </defs>

  <!-- Outer Frame -->
  <rect x="0.5" y="0.5" width="899" height="329" rx="14" fill="url(#bgGrad)" stroke="#1b3329" stroke-width="1"/>
  <rect x="1" y="1" width="898" height="328" rx="13.5" fill="url(#dotGrid)"/>
  <rect x="1" y="1" width="898" height="328" rx="13.5" fill="url(#glowLeft)"/>
  <rect x="1" y="1" width="898" height="328" rx="13.5" fill="url(#glowRight)"/>
  <rect x="28" y="0.5" width="520" height="2" rx="1" fill="url(#topEdge)"/>

  <!-- Subtle Circuit Traces (decorative motif) -->
  <g fill="none" stroke="#10b981" stroke-opacity="0.14" stroke-width="1.2">
    <path d="M 36 248 L 120 248 L 142 226 L 245 226"/>
    <circle cx="36" cy="248" r="2.5" fill="#10b981" fill-opacity="0.35"/>
    <circle cx="245" cy="226" r="2.5" fill="#34d399" fill-opacity="0.35"/>
    <path d="M 480 42 L 516 42 L 532 58 L 532 238"/>
    <circle cx="480" cy="42" r="2.5" fill="#2dd4bf" fill-opacity="0.3"/>
  </g>

  <!-- LEFT COLUMN: Identity Deck -->
  <!-- Status Pill -->
  <g transform="translate(34, 28)">
    <rect x="0" y="0" width="276" height="24" rx="12" fill="#0d1d17" stroke="#1e3d31" stroke-width="1"/>
    <circle cx="14" cy="12" r="3.8" fill="#4ade80"/>
    <circle cx="14" cy="12" r="7" fill="#4ade80" fill-opacity="0.18"/>
    <text x="27" y="16" class="mono" font-size="10.5" letter-spacing="1.0" fill="#86efac">BAKU, AZ · KHAZAR UNIV · @NICAATT</text>
  </g>

  <!-- Name Display -->
  <text x="34" y="106" class="sans" font-size="48" font-weight="700" letter-spacing="-1.2" fill="#f0fdf4">Nicat <tspan class="serif-it" font-weight="400" fill="url(#nameAccent)">Valiyev</tspan></text>

  <!-- Headline -->
  <text x="36" y="136" class="mono" font-size="13.5" fill="#a7f3d0">Founder @ whoJudge?  <tspan fill="#3f6255">·</tspan>  IT Lead @ SPE Khazar  <tspan fill="#3f6255">·</tspan>  Robotics</text>

  <!-- Short Bio Statement -->
  <text x="36" y="166" class="sans" font-size="13.5" fill="#94a3b8">Building competitive programming judges, browser-based electronics</text>
  <text x="36" y="186" class="sans" font-size="13.5" fill="#94a3b8">simulators, and autonomous robotics systems from software to hardware.</text>

  <!-- Focus Tags -->
  <g transform="translate(34, 206)">
    <rect x="0" y="0" width="124" height="24" rx="6" fill="#0f231b" stroke="#1f4737"/>
    <text x="62" y="16" text-anchor="middle" class="mono" font-size="10.8" fill="#6ee7b7">Java · Spring Boot</text>

    <rect x="132" y="0" width="118" height="24" rx="6" fill="#0f231b" stroke="#1f4737"/>
    <text x="191" y="16" text-anchor="middle" class="mono" font-size="10.8" fill="#6ee7b7">TS · JS · React</text>

    <rect x="258" y="0" width="96" height="24" rx="6" fill="#0f231b" stroke="#1f4737"/>
    <text x="306" y="16" text-anchor="middle" class="mono" font-size="10.8" fill="#6ee7b7">Python · AI</text>

    <rect x="362" y="0" width="112" height="24" rx="6" fill="#0f231b" stroke="#1f4737"/>
    <text x="418" y="16" text-anchor="middle" class="mono" font-size="10.8" fill="#6ee7b7">Robotics · CAD</text>
  </g>

  <!-- RIGHT COLUMN: Vertical Domain Stack (3 stacked cards with emerald indicator rails) -->
  <g transform="translate(552, 28)">
    <!-- Track 01 -->
    <rect x="0" y="0" width="314" height="62" rx="9" fill="#0d1915" stroke="#1f3b30" stroke-width="1"/>
    <rect x="0" y="10" width="3.5" height="42" rx="1.75" fill="#4ade80"/>
    <text x="16" y="21" class="mono" font-size="9.8" letter-spacing="1.2" fill="#34d399">SYSTEMS &amp; JUDGES</text>
    <text x="298" y="21" text-anchor="end" class="mono" font-size="9.5" fill="#47695c">01</text>
    <text x="16" y="39" class="sans" font-size="13.5" font-weight="600" fill="#ecfdf5">whoJudge? &amp; Backend APIs</text>
    <text x="16" y="54" class="mono" font-size="10.5" fill="#7c9a8e">Java 21 · Spring Boot · Online Judge · REST</text>

    <!-- Track 02 -->
    <rect x="0" y="72" width="314" height="62" rx="9" fill="#0d1915" stroke="#1f3b30" stroke-width="1"/>
    <rect x="0" y="82" width="3.5" height="42" rx="1.75" fill="#2dd4bf"/>
    <text x="16" y="93" class="mono" font-size="9.8" letter-spacing="1.2" fill="#2dd4bf">SIMULATORS &amp; EDTECH</text>
    <text x="298" y="93" text-anchor="end" class="mono" font-size="9.5" fill="#47695c">02</text>
    <text x="16" y="111" class="sans" font-size="13.5" font-weight="600" fill="#ecfdf5">SimuLab (DovreLab)</text>
    <text x="16" y="126" class="mono" font-size="10.5" fill="#7c9a8e">Nodal Solver · Arduino · JS/TS · React</text>

    <!-- Track 03 -->
    <rect x="0" y="144" width="314" height="62" rx="9" fill="#0d1915" stroke="#1f3b30" stroke-width="1"/>
    <rect x="0" y="154" width="3.5" height="42" rx="1.75" fill="#10b981"/>
    <text x="16" y="165" class="mono" font-size="9.8" letter-spacing="1.2" fill="#10b981">ROBOTICS &amp; HARDWARE</text>
    <text x="298" y="165" text-anchor="end" class="mono" font-size="9.5" fill="#47695c">03</text>
    <text x="16" y="183" class="sans" font-size="13.5" font-weight="600" fill="#ecfdf5">Autonomous Robots &amp; 3D Fabrication</text>
    <text x="16" y="198" class="mono" font-size="10.5" fill="#7c9a8e">WRO · FLL · Schematics · 3D Printing</text>
  </g>

  <!-- BOTTOM RECESSED RECOGNITION RIBBON -->
  <g transform="translate(34, 258)">
    <rect x="0" y="0" width="832" height="46" rx="9" fill="#0a1511" stroke="#1b342a" stroke-width="1"/>

    <!-- Stat 1 -->
    <circle cx="20" cy="23" r="4" fill="#fbbf24"/>
    <text x="33" y="20" class="sans" font-size="13" font-weight="700" fill="#f0fdf4">1st Place</text>
    <text x="33" y="36" class="mono" font-size="10" fill="#7c9a8e">FLL Robot Design '23</text>

    <line x1="205" y1="10" x2="205" y2="36" stroke="#1c352b" stroke-width="1"/>

    <!-- Stat 2 -->
    <circle cx="225" cy="23" r="4" fill="#34d399"/>
    <text x="238" y="20" class="sans" font-size="13" font-weight="700" fill="#f0fdf4">3rd Place</text>
    <text x="238" y="36" class="mono" font-size="10" fill="#7c9a8e">WRO Future Engineers '25</text>

    <line x1="428" y1="10" x2="428" y2="36" stroke="#1c352b" stroke-width="1"/>

    <!-- Stat 3 -->
    <circle cx="448" cy="23" r="4" fill="#2dd4bf"/>
    <text x="461" y="20" class="sans" font-size="13" font-weight="700" fill="#f0fdf4">Bronze Medal</text>
    <text x="461" y="36" class="mono" font-size="10" fill="#7c9a8e">Int'l STEAM Festival '22</text>

    <line x1="652" y1="10" x2="652" y2="36" stroke="#1c352b" stroke-width="1"/>

    <!-- Stat 4 -->
    <circle cx="672" cy="23" r="4" fill="#4ade80"/>
    <text x="685" y="20" class="sans" font-size="13" font-weight="700" fill="#f0fdf4">IT Lead &amp; Founder</text>
    <text x="685" y="36" class="mono" font-size="10" fill="#7c9a8e">SPE Khazar · whoJudge?</text>
  </g>
</svg>
"""


def build_terminal_svg(data: dict) -> str:
    user = data["user"]
    cc = user["contributionsCollection"]
    total_contrib = cc["contributionCalendar"]["totalContributions"]
    public_repos = user["repositories"]["totalCount"]
    today = datetime.date.today().isoformat()

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="316" viewBox="0 0 900 316" role="img" aria-label="Terminal Overview">
  <defs>
    <linearGradient id="termBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#08100d"/>
      <stop offset="100%" stop-color="#060b09"/>
    </linearGradient>
    <linearGradient id="termTop" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#10b981"/>
      <stop offset="35%" stop-color="#2dd4bf" stop-opacity="0.4"/>
      <stop offset="100%" stop-color="#10b981" stop-opacity="0"/>
    </linearGradient>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12.6px; }}
      .hdr {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 11.2px; fill: #6b8f80; }}
      .prompt {{ fill: #4ade80; font-weight: 600; }}
      .path {{ fill: #2dd4bf; }}
      .cmd {{ fill: #f0fdf4; font-weight: 500; }}
      .key {{ fill: #34d399; }}
      .val {{ fill: #d1fae5; }}
      .muted {{ fill: #6b8f80; }}
      .badge-live {{ fill: #4ade80; font-weight: 600; }}
      .badge-gold {{ fill: #fbbf24; font-weight: 600; }}
    </style>
  </defs>

  <!-- Window -->
  <rect x="0.5" y="0.5" width="899" height="315" rx="12" fill="url(#termBg)" stroke="#1b3329" stroke-width="1"/>
  <path d="M1,12 Q1,1 12,1 L888,1 Q899,1 899,12 L899,36 L1,36 Z" fill="#0d1915"/>
  <line x1="1" y1="36" x2="899" y2="36" stroke="#1b3329" stroke-width="1"/>
  <rect x="24" y="0.5" width="320" height="2" rx="1" fill="url(#termTop)"/>

  <!-- Window Dots & Title -->
  <circle cx="22" cy="18.5" r="5.5" fill="#1e3a2f" stroke="#2d5747"/>
  <circle cx="41" cy="18.5" r="5.5" fill="#1e3a2f" stroke="#2d5747"/>
  <circle cx="60" cy="18.5" r="5.5" fill="#34d399"/>
  <text x="450" y="22.5" text-anchor="middle" class="hdr">ssh nicaatt@baku.az — zsh — 108×24</text>
  <text x="878" y="22.5" text-anchor="end" class="hdr" fill="#34d399">● UTF-8</text>

  <!-- Command 1 -->
  <text x="24" y="64" class="mono"><tspan class="prompt">nicaatt@baku</tspan><tspan class="muted">:</tspan><tspan class="path">~/profile</tspan><tspan class="muted">$ </tspan><tspan class="cmd">neofetch --compact</tspan></text>

  <!-- Left Geometric Emblem (pixel-accurate across all OSes/fonts) -->
  <g transform="translate(26, 82)">
    <rect x="0" y="0" width="154" height="122" rx="8" fill="#0b1713" stroke="#1e3f32" stroke-width="1.2"/>
    <rect x="0" y="0" width="154" height="32" rx="8" fill="#0f231b"/>
    <line x1="0" y1="32" x2="154" y2="32" stroke="#1e3f32" stroke-width="1"/>
    <!-- Crisp lightning vector icon -->
    <path d="M 38 9 L 31 18 L 36 18 L 34 25 L 43 15 L 38 15 Z" fill="#4ade80"/>
    <text x="52" y="21" class="mono" font-size="12.5" font-weight="700" letter-spacing="1.4" fill="#ecfdf5">NICAATT</text>
    <text x="77" y="54" text-anchor="middle" class="mono" font-size="11" fill="#34d399">[ JAVA · SPRING ]</text>
    <text x="77" y="75" text-anchor="middle" class="mono" font-size="11" fill="#2dd4bf">[ TS · REACT    ]</text>
    <text x="77" y="96" text-anchor="middle" class="mono" font-size="11" fill="#4ade80">[ ROBOTICS · AI ]</text>
    <line x1="16" y1="110" x2="138" y2="110" stroke="#163026" stroke-width="1"/>
  </g>

  <!-- Right Key-Value Readout (explicit column x-coordinates) -->
  <g transform="translate(206, 86)" class="mono">
    <text x="0" y="14" class="key">user</text><text x="76" y="14" class="muted">::</text><text x="98" y="14" class="val">Nicat Valiyev (@nicaatt)</text>
    <text x="0" y="35" class="key">roles</text><text x="76" y="35" class="muted">::</text><text x="98" y="35" class="val">Founder @ whoJudge? · IT Lead @ SPE Khazar</text>
    <text x="0" y="56" class="key">hardware</text><text x="76" y="56" class="muted">::</text><text x="98" y="56" class="val">SteamSpace AZ (3D Printers, Schematics) · Ex-Robotics Instructor</text>
    <text x="0" y="77" class="key">stack</text><text x="76" y="77" class="muted">::</text><text x="98" y="77" class="val">Java 21 · Spring Boot · TypeScript · React · Python · Arduino</text>
    <text x="0" y="98" class="key">awards</text><text x="76" y="98" class="muted">::</text><text x="98" y="98"><tspan class="badge-gold">1st FLL Robot Design</tspan><tspan class="muted"> · </tspan><tspan class="val">3rd WRO Future Engineers</tspan><tspan class="muted"> · </tspan><tspan class="val">Bronze STEAM</tspan></text>
    <text x="0" y="119" class="key">links</text><text x="76" y="119" class="muted">::</text><text x="98" y="119" class="val">linkedin.com/in/nicatvaliyev · dovrelab.vercel.app</text>
  </g>

  <line x1="24" y1="224" x2="876" y2="224" stroke="#142921" stroke-width="1" stroke-dasharray="4 4"/>

  <!-- Command 2: Live Process Status (aligned columns) -->
  <text x="24" y="248" class="mono"><tspan class="prompt">nicaatt@baku</tspan><tspan class="muted">:</tspan><tspan class="path">~/profile</tspan><tspan class="muted">$ </tspan><tspan class="cmd">systemctl status projects --no-pager</tspan></text>
  <g class="mono">
    <text x="24" y="272" class="badge-live">● active</text>
    <text x="108" y="272" class="val" font-weight="600">whoJudge?</text>
    <text x="206" y="272" class="muted">— Competitive programming judge platform</text>
    <text x="580" y="272" class="muted">|</text>
    <text x="598" y="272" class="muted">repos: <tspan class="val">{public_repos}</tspan> public</text>

    <text x="24" y="294" class="badge-live">● live</text>
    <text x="108" y="294" class="val" font-weight="600">SimuLab</text>
    <text x="206" y="294" class="muted">— Browser circuit &amp; Arduino simulator</text>
    <text x="580" y="294" class="muted">|</text>
    <text x="598" y="294" class="muted">synced: <tspan class="key">{today}</tspan> ({total_contrib} contrib)</text>
  </g>
</svg>
"""


def build_telemetry_svg(data: dict) -> str:
    user = data["user"]
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"][-52:]
    total_contrib = cal["totalContributions"]
    commits = cc.get("totalCommitContributions", 0)
    prs = cc.get("totalPullRequestContributions", 0)
    public_repos = user["repositories"]["totalCount"]
    total_stars = sum(n.get("stargazerCount", 0) for n in user["repositories"].get("nodes", []))

    # Aggregate languages across public owned non-fork repos
    lang_bytes: dict[str, int] = {}
    for repo in user["repositories"].get("nodes", []):
        for edge in repo.get("languages", {}).get("edges", []):
            lname = edge["node"]["name"]
            lang_bytes[lname] = lang_bytes.get(lname, 0) + edge["size"]

    if not lang_bytes:
        lang_bytes = {"JavaScript": 126345, "HTML": 29477, "CSS": 22076, "Java": 9526}

    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
    top_langs = sorted_langs[:5]
    if len(sorted_langs) > 5:
        other_size = sum(v for _, v in sorted_langs[5:])
        top_langs.append(("Other", other_size))

    total_bytes = sum(v for _, v in top_langs) or 1

    # Cohesive emerald / teal / mint / jade / cyan palette (NOT generic orange/rainbow)
    palette = ["#34d399", "#2dd4bf", "#4ade80", "#10b981", "#38bdf8", "#64748b"]

    # Build segmented language bar + clean individual progress rows
    seg_x = 28.0
    seg_total_w = 372.0
    seg_rects = []
    lang_rows = []
    for idx, (lname, size) in enumerate(top_langs):
        pct = (size / total_bytes) * 100.0
        col = palette[idx % len(palette)]
        sw = seg_total_w * (size / total_bytes)
        seg_rects.append(f'<rect x="{seg_x:.1f}" y="84" width="{max(sw, 2.0):.1f}" height="9" fill="{col}"/>')
        seg_x += sw

        ry = 122 + idx * 27
        bar_fill_w = max(4.0, 148.0 * (pct / 100.0))
        lang_rows.append(
            f'<circle cx="34" cy="{ry - 4}" r="4" fill="{col}"/>'
            f'<text x="47" y="{ry}" class="sans" font-size="12.5" font-weight="500" fill="#ecfdf5">{lname}</text>'
            f'<rect x="172" y="{ry - 9}" width="148" height="6" rx="3" fill="#10221b"/>'
            f'<rect x="172" y="{ry - 9}" width="{bar_fill_w:.1f}" height="6" rx="3" fill="{col}"/>'
            f'<text x="398" y="{ry}" text-anchor="end" class="mono" font-size="11.5" fill="#86efac">{pct:5.1f}%</text>'
        )

    # Weekly contributions for 52-week emerald pulse chart
    weekly_totals = []
    active_days = 0
    for w in weeks:
        wt = 0
        for d in w.get("contributionDays", []):
            c = d.get("contributionCount", 0)
            wt += c
            if c > 0:
                active_days += 1
        weekly_totals.append(wt)

    while len(weekly_totals) < 52:
        weekly_totals.insert(0, 0)

    max_w = max(weekly_totals) if any(weekly_totals) else 1
    chart_x = 452.0
    chart_y_base = 202.0
    chart_h = 96.0
    chart_w = 416.0
    step = chart_w / 52.0

    # Stepped glowing emerald area + crisp thin signal bars
    area_pts = [f"{chart_x:.1f},{chart_y_base:.1f}"]
    line_pts = []
    pulse_bars = []
    for i, val in enumerate(weekly_totals):
        bx = chart_x + i * step
        bh = 0.0 if val == 0 else max(8.0, (val / max_w) * chart_h)
        by = chart_y_base - bh
        mid_x = bx + step * 0.4
        area_pts.append(f"{mid_x:.1f},{by:.1f}")
        line_pts.append(f"{mid_x:.1f},{by:.1f}")
        if val > 0:
            bar_col = "#4ade80" if val >= max_w * 0.7 else ("#34d399" if val >= max_w * 0.35 else "#10b981")
            pulse_bars.append(
                f'<rect x="{bx + 1.2:.1f}" y="{by:.1f}" width="{step - 2.6:.1f}" height="{bh:.1f}" rx="2" fill="{bar_col}" fill-opacity="0.88"/>'
            )
        else:
            pulse_bars.append(
                f'<rect x="{bx + 1.2:.1f}" y="{chart_y_base - 2.5:.1f}" width="{step - 2.6:.1f}" height="2.5" rx="1" fill="#173026"/>'
            )

    area_pts.append(f"{chart_x + chart_w:.1f},{chart_y_base:.1f}")
    today = datetime.date.today().isoformat()
    primary_lang = top_langs[0][0]
    lang_count = len(sorted_langs)
    commits_lbl = "commit" if commits == 1 else "commits"
    days_lbl = "day" if active_days == 1 else "days"
    repos_lbl = "repo" if public_repos == 1 else "repos"
    stars_lbl = "star" if total_stars == 1 else "stars"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="278" viewBox="0 0 900 278" role="img" aria-label="GitHub Telemetry and Stack">
  <defs>
    <linearGradient id="telBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070d0b"/>
      <stop offset="100%" stop-color="#0a1511"/>
    </linearGradient>
    <linearGradient id="telBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#34d399"/>
      <stop offset="45%" stop-color="#2dd4bf" stop-opacity="0.4"/>
      <stop offset="100%" stop-color="#10b981" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="areaGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#34d399" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#10b981" stop-opacity="0.01"/>
    </linearGradient>
    <clipPath id="segClip">
      <rect x="28" y="84" width="372" height="9" rx="4.5"/>
    </clipPath>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif; }}
    </style>
  </defs>

  <!-- Container -->
  <rect x="0.5" y="0.5" width="899" height="277" rx="13" fill="url(#telBg)" stroke="#1b3329" stroke-width="1"/>
  <rect x="24" y="0.5" width="260" height="2.2" rx="1" fill="url(#telBar)"/>

  <!-- Header Strip -->
  <circle cx="34" cy="28" r="3.5" fill="#4ade80"/>
  <text x="46" y="32" class="mono" font-size="11" font-weight="600" letter-spacing="1.4" fill="#34d399">LIVE GITHUB TELEMETRY</text>
  <text x="872" y="32" text-anchor="end" class="mono" font-size="10.5" letter-spacing="0.8" fill="#5b7d70">AUTO-SYNCED VIA ACTIONS  ·  {today}</text>
  <line x1="28" y1="45" x2="872" y2="45" stroke="#152b22" stroke-width="1"/>

  <!-- Vertical Center Divider -->
  <line x1="426" y1="60" x2="426" y2="254" stroke="#162d24" stroke-width="1"/>

  <!-- LEFT: Language Matrix -->
  <text x="28" y="72" class="sans" font-size="15" font-weight="600" fill="#f0fdf4">Language Distribution</text>
  <text x="400" y="72" text-anchor="end" class="mono" font-size="10" letter-spacing="0.8" fill="#5b7d70">PUBLIC REPOS</text>

  <g clip-path="url(#segClip)">
    {"".join(seg_rects)}
  </g>
  {"".join(lang_rows)}

  <!-- Left Bottom Summary Strip -->
  <line x1="28" y1="224" x2="400" y2="224" stroke="#152b22" stroke-width="1"/>
  <text x="28" y="250" class="mono" font-size="11" fill="#7c9a8e">Primary: <tspan fill="#4ade80" font-weight="600">{primary_lang}</tspan>  ·  <tspan fill="#ecfdf5" font-weight="600">{lang_count}</tspan> languages indexed</text>

  <!-- RIGHT: 52-Week Contribution Pulse -->
  <text x="452" y="72" class="sans" font-size="15" font-weight="600" fill="#f0fdf4">52-Week Contribution Pulse</text>
  <text x="868" y="72" text-anchor="end" class="mono" font-size="11.5" font-weight="600" fill="#4ade80">{total_contrib} TOTAL</text>

  <!-- Subtle Horizontal Guide Lines -->
  <line x1="452" y1="108" x2="868" y2="108" stroke="#142921" stroke-width="1" stroke-dasharray="3 4"/>
  <line x1="452" y1="155" x2="868" y2="155" stroke="#142921" stroke-width="1" stroke-dasharray="3 4"/>
  <line x1="452" y1="202" x2="868" y2="202" stroke="#1b352b" stroke-width="1"/>

  <!-- Area Glow + Signal Bars -->
  <polygon points="{' '.join(area_pts)}" fill="url(#areaGrad)"/>
  <polyline points="{' '.join(line_pts)}" fill="none" stroke="#34d399" stroke-width="1.3" stroke-opacity="0.55"/>
  {"".join(pulse_bars)}

  <text x="452" y="218" class="mono" font-size="9.5" fill="#5b7d70">52W AGO</text>
  <text x="660" y="218" text-anchor="middle" class="mono" font-size="9.5" letter-spacing="0.8" fill="#5b7d70">WEEKLY CADENCE</text>
  <text x="868" y="218" text-anchor="end" class="mono" font-size="9.5" fill="#86efac">NOW</text>

  <!-- Compact Metric Tiles Row (Right Bottom) -->
  <g transform="translate(452, 232)">
    <rect x="0" y="0" width="98" height="28" rx="6" fill="#0d1b16" stroke="#1b342a"/>
    <text x="49" y="18" text-anchor="middle" class="mono" font-size="11" fill="#f0fdf4"><tspan font-weight="700" fill="#4ade80">{commits}</tspan><tspan fill="#7c9a8e"> {commits_lbl}</tspan></text>

    <rect x="106" y="0" width="98" height="28" rx="6" fill="#0d1b16" stroke="#1b342a"/>
    <text x="155" y="18" text-anchor="middle" class="mono" font-size="11" fill="#f0fdf4"><tspan font-weight="700" fill="#34d399">{active_days}</tspan><tspan fill="#7c9a8e"> {days_lbl}</tspan></text>

    <rect x="212" y="0" width="98" height="28" rx="6" fill="#0d1b16" stroke="#1b342a"/>
    <text x="261" y="18" text-anchor="middle" class="mono" font-size="11" fill="#f0fdf4"><tspan font-weight="700" fill="#2dd4bf">{public_repos}</tspan><tspan fill="#7c9a8e"> {repos_lbl}</tspan></text>

    <rect x="318" y="0" width="98" height="28" rx="6" fill="#0d1b16" stroke="#1b342a"/>
    <text x="367" y="18" text-anchor="middle" class="mono" font-size="11" fill="#f0fdf4"><tspan font-weight="700" fill="#fbbf24">{total_stars}</tspan><tspan fill="#7c9a8e"> {stars_lbl}</tspan></text>
  </g>
</svg>
"""


def main() -> None:
    data = fetch_github_data()
    (ASSETS / "hero.svg").write_text(build_hero_svg(), encoding="utf-8")
    (ASSETS / "terminal.svg").write_text(build_terminal_svg(data), encoding="utf-8")
    (ASSETS / "telemetry.svg").write_text(build_telemetry_svg(data), encoding="utf-8")
    print("Generated hero.svg, terminal.svg, and telemetry.svg in", ASSETS)


if __name__ == "__main__":
    main()
