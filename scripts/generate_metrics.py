#!/usr/bin/env python3
"""Generate Oxide Burgundy (#54252F) & Porcelain Sand (#E5D8C5) GitHub telemetry SVGs."""

import json
import os
import subprocess
import urllib.request
from datetime import datetime, timezone

BG = "#54252F"
FG = "#E5D8C5"
USERNAME = os.environ.get("GITHUB_USERNAME", "Jxvz01")


def get_token() -> str:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        return token.strip()
    return subprocess.check_output(["gh", "auth", "token"], text=True).strip()


def graphql_query(query: str, variables: dict, token: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "Jxvz01-Profile-Generator",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data["data"]


def compute_streaks(days: list[dict]) -> tuple[int, int]:
    """Return (current_streak, longest_streak) from sorted contribution days."""
    longest = 0
    run = 0
    for d in days:
        if d["contributionCount"] > 0:
            run += 1
            if run > longest:
                longest = run
        else:
            run = 0

    # Current streak: allow today to be 0 if yesterday was > 0
    current = 0
    rev = list(reversed(days))
    start_idx = 1 if rev and rev[0]["contributionCount"] == 0 else 0
    for d in rev[start_idx:]:
        if d["contributionCount"] > 0:
            current += 1
        else:
            break
    return current, longest


def render_stats_overview(stats: dict, langs: list[tuple[str, float]]) -> str:
    opacities = [1.0, 0.72, 0.48, 0.30, 0.18]
    bar_x = 40
    bar_w = 1120
    bar_y = 148
    bar_h = 14

    segments = []
    cx = bar_x
    for i, (name, pct) in enumerate(langs[:5]):
        w = max(4.0, (pct / 100.0) * bar_w)
        op = opacities[i % len(opacities)]
        segments.append(
            f'<rect x="{cx:.1f}" y="{bar_y}" width="{w:.1f}" height="{bar_h}" fill="{FG}" fill-opacity="{op}"/>'
        )
        cx += w

    legend_items = []
    lx = 40
    for i, (name, pct) in enumerate(langs[:5]):
        op = opacities[i % len(opacities)]
        legend_items.append(
            f'<rect x="{lx}" y="182" width="10" height="10" rx="2" fill="{FG}" fill-opacity="{op}"/>'
            f'<text x="{lx + 18}" y="191" fill="{FG}" font-family="ui-monospace, monospace" font-size="11" letter-spacing="1">{name.upper()} {pct:.1f}%</text>'
        )
        lx += 220

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 225" width="100%" height="100%" role="img" aria-label="GitHub Statistics and Most-Used Languages">
  <rect width="1200" height="225" rx="6" fill="{BG}"/>
  <rect x="1" y="1" width="1198" height="223" rx="5" fill="none" stroke="{FG}" stroke-width="1" stroke-opacity="0.32"/>

  <!-- Top Metrics Row -->
  <g transform="translate(40, 42)">
    <text x="0" y="0" fill="{FG}" fill-opacity="0.6" font-family="ui-monospace, monospace" font-size="10" letter-spacing="2">YEAR CONTRIBUTIONS</text>
    <text x="0" y="34" fill="{FG}" font-family="Georgia, serif" font-size="30" font-weight="700">{stats["year_contribs"]:,}</text>

    <line x1="210" y1="-12" x2="210" y2="44" stroke="{FG}" stroke-width="0.8" stroke-opacity="0.22"/>
    <text x="235" y="0" fill="{FG}" fill-opacity="0.6" font-family="ui-monospace, monospace" font-size="10" letter-spacing="2">PUBLIC REPOS</text>
    <text x="235" y="34" fill="{FG}" font-family="Georgia, serif" font-size="30" font-weight="700">{stats["repos"]}</text>

    <line x1="420" y1="-12" x2="420" y2="44" stroke="{FG}" stroke-width="0.8" stroke-opacity="0.22"/>
    <text x="445" y="0" fill="{FG}" fill-opacity="0.6" font-family="ui-monospace, monospace" font-size="10" letter-spacing="2">TOTAL STARS</text>
    <text x="445" y="34" fill="{FG}" font-family="Georgia, serif" font-size="30" font-weight="700">{stats["stars"]}</text>

    <line x1="620" y1="-12" x2="620" y2="44" stroke="{FG}" stroke-width="0.8" stroke-opacity="0.22"/>
    <text x="645" y="0" fill="{FG}" fill-opacity="0.6" font-family="ui-monospace, monospace" font-size="10" letter-spacing="2">FOLLOWERS</text>
    <text x="645" y="34" fill="{FG}" font-family="Georgia, serif" font-size="30" font-weight="700">{stats["followers"]}</text>

    <line x1="815" y1="-12" x2="815" y2="44" stroke="{FG}" stroke-width="0.8" stroke-opacity="0.22"/>
    <text x="840" y="0" fill="{FG}" fill-opacity="0.6" font-family="ui-monospace, monospace" font-size="10" letter-spacing="2">LONGEST / CURRENT STREAK</text>
    <text x="840" y="34" fill="{FG}" font-family="Georgia, serif" font-size="30" font-weight="700">{stats["longest_streak"]}d / {stats["current_streak"]}d</text>
  </g>

  <line x1="40" y1="108" x2="1160" y2="108" stroke="{FG}" stroke-width="0.8" stroke-opacity="0.22"/>
  <text x="40" y="134" fill="{FG}" fill-opacity="0.65" font-family="ui-monospace, monospace" font-size="10" letter-spacing="2.5">MOST-USED LANGUAGES // BY BYTE VOLUME</text>

  <!-- Language Bar -->
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="3" fill="{FG}" fill-opacity="0.08"/>
  {"".join(segments)}
  {"".join(legend_items)}
</svg>
"""


def render_activity_graph(weeks: list[dict]) -> str:
    weekly_totals = [
        sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks[-52:]
    ]
    max_val = max(weekly_totals) if weekly_totals else 1
    max_val = max(max_val, 1)

    chart_x = 56
    chart_y = 66
    chart_w = 1104
    chart_h = 140
    n = len(weekly_totals)
    step_x = chart_w / max(n - 1, 1)

    points = []
    for i, val in enumerate(weekly_totals):
        px = chart_x + i * step_x
        py = chart_y + chart_h - (val / max_val) * chart_h
        points.append((px, py, val))

    line_d = " ".join(
        f"{'M' if i == 0 else 'L'} {px:.1f} {py:.1f}" for i, (px, py, _) in enumerate(points)
    )
    area_d = (
        line_d
        + f" L {points[-1][0]:.1f} {chart_y + chart_h:.1f} L {points[0][0]:.1f} {chart_y + chart_h:.1f} Z"
        if points
        else ""
    )

    dots = "".join(
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.6" fill="{FG}"/>'
        for px, py, val in points
        if val > 0
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 245" width="100%" height="100%" role="img" aria-label="52-Week GitHub Contribution Curve">
  <rect width="1200" height="245" rx="6" fill="{BG}"/>
  <rect x="1" y="1" width="1198" height="243" rx="5" fill="none" stroke="{FG}" stroke-width="1" stroke-opacity="0.32"/>

  <text x="40" y="38" fill="{FG}" fill-opacity="0.65" font-family="ui-monospace, monospace" font-size="10" letter-spacing="2.5">CONTRIBUTION CADENCE // LAST 52 WEEKS</text>
  <text x="1160" y="38" fill="{FG}" fill-opacity="0.65" font-family="ui-monospace, monospace" font-size="10" letter-spacing="2" text-anchor="end">PEAK WEEK: {max_val} CONTRIBS</text>

  <!-- Gridlines -->
  <line x1="{chart_x}" y1="{chart_y}" x2="{chart_x + chart_w}" y2="{chart_y}" stroke="{FG}" stroke-width="0.6" stroke-opacity="0.18" stroke-dasharray="3 5"/>
  <line x1="{chart_x}" y1="{chart_y + chart_h / 2:.1f}" x2="{chart_x + chart_w}" y2="{chart_y + chart_h / 2:.1f}" stroke="{FG}" stroke-width="0.6" stroke-opacity="0.18" stroke-dasharray="3 5"/>
  <line x1="{chart_x}" y1="{chart_y + chart_h}" x2="{chart_x + chart_w}" y2="{chart_y + chart_h}" stroke="{FG}" stroke-width="0.8" stroke-opacity="0.35"/>

  <path d="{area_d}" fill="{FG}" fill-opacity="0.14"/>
  <path d="{line_d}" fill="none" stroke="{FG}" stroke-width="2" stroke-linejoin="round"/>
  {dots}

  <text x="{chart_x}" y="226" fill="{FG}" fill-opacity="0.55" font-family="ui-monospace, monospace" font-size="10" letter-spacing="1.5">52 WEEKS AGO</text>
  <text x="{chart_x + chart_w}" y="226" fill="{FG}" fill-opacity="0.55" font-family="ui-monospace, monospace" font-size="10" letter-spacing="1.5" text-anchor="end">THIS WEEK</text>
</svg>
"""


def render_3d_skyline(weeks: list[dict]) -> str:
    """Render an isometric 3D contribution skyline strictly in #54252F & #E5D8C5."""
    recent_weeks = weeks[-36:]
    max_day = max(
        (d["contributionCount"] for w in recent_weeks for d in w["contributionDays"]),
        default=1,
    )
    max_day = max(max_day, 1)

    ox, oy = 180, 185
    dx_w, dy_w = 22.0, -8.5
    dx_d, dy_d = 12.0, 9.5
    bw = 11.0

    bars = []
    for wi, w in enumerate(recent_weeks):
        for di, day in enumerate(w["contributionDays"]):
            cnt = day["contributionCount"]
            h = 4.0 + (cnt / max_day) * 78.0 if cnt > 0 else 2.0
            bx = ox + wi * dx_w + di * dx_d
            by = oy + wi * dy_w + di * dy_d

            top_op = 0.22 if cnt == 0 else min(1.0, 0.45 + 0.55 * (cnt / max_day))
            left_op = top_op * 0.72
            right_op = top_op * 0.48

            # Top diamond
            p_top = f"{bx:.1f},{by - h:.1f} {bx + bw:.1f},{by - h - 4:.1f} {bx + bw + 8:.1f},{by - h + 2:.1f} {bx + 8:.1f},{by - h + 6:.1f}"
            # Left face
            p_left = f"{bx:.1f},{by - h:.1f} {bx + 8:.1f},{by - h + 6:.1f} {bx + 8:.1f},{by + 6:.1f} {bx:.1f},{by:.1f}"
            # Right face
            p_right = f"{bx + 8:.1f},{by - h + 6:.1f} {bx + bw + 8:.1f},{by - h + 2:.1f} {bx + bw + 8:.1f},{by + 2:.1f} {bx + 8:.1f},{by + 6:.1f}"

            bars.append(
                f'<polygon points="{p_left}" fill="{FG}" fill-opacity="{left_op:.2f}"/>'
                f'<polygon points="{p_right}" fill="{FG}" fill-opacity="{right_op:.2f}"/>'
                f'<polygon points="{p_top}" fill="{FG}" fill-opacity="{top_op:.2f}"/>'
            )

    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 290" width="100%" height="100%" role="img" aria-label="3D Isometric Contribution Skyline">
  <rect width="1200" height="290" rx="6" fill="{BG}"/>
  <rect x="1" y="1" width="1198" height="288" rx="5" fill="none" stroke="{FG}" stroke-width="1" stroke-opacity="0.32"/>

  <text x="40" y="38" fill="{FG}" fill-opacity="0.65" font-family="ui-monospace, monospace" font-size="10" letter-spacing="2.5">3D CONTRIBUTION SKYLINE // LAST 36 WEEKS</text>
  <text x="1160" y="38" fill="{FG}" fill-opacity="0.6" font-family="ui-monospace, monospace" font-size="10" letter-spacing="2" text-anchor="end">SYNCED {updated}</text>

  {"".join(bars)}
</svg>
"""


def main() -> None:
    token = get_token()
    query = """
    query($login: String!) {
      user(login: $login) {
        followers { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
          totalCount
          nodes {
            stargazerCount
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name }
              }
            }
          }
        }
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    data = graphql_query(query, {"login": USERNAME}, token)
    user = data["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    all_days = [d for w in weeks for d in w["contributionDays"]]
    cur_streak, longest_streak = compute_streaks(all_days)

    lang_totals: dict[str, int] = {}
    total_stars = 0
    for repo in user["repositories"]["nodes"]:
        total_stars += repo["stargazerCount"]
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_totals[name] = lang_totals.get(name, 0) + edge["size"]

    total_bytes = sum(lang_totals.values()) or 1
    sorted_langs = sorted(
        ((k, (v / total_bytes) * 100.0) for k, v in lang_totals.items()),
        key=lambda x: x[1],
        reverse=True,
    )

    stats = {
        "year_contribs": cal["totalContributions"],
        "repos": user["repositories"]["totalCount"],
        "stars": total_stars,
        "followers": user["followers"]["totalCount"],
        "current_streak": cur_streak,
        "longest_streak": longest_streak,
    }

    os.makedirs("assets", exist_ok=True)
    with open("assets/stats-overview.svg", "w", encoding="utf-8") as f:
        f.write(render_stats_overview(stats, sorted_langs))
    with open("assets/activity-graph.svg", "w", encoding="utf-8") as f:
        f.write(render_activity_graph(weeks))
    with open("assets/contrib-3d.svg", "w", encoding="utf-8") as f:
        f.write(render_3d_skyline(weeks))

    print("Generated telemetry SVGs:", stats)


if __name__ == "__main__":
    main()
