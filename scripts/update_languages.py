#!/usr/bin/env python3
"""Auto-generates dark & light language telemetry SVGs from GitHub REST API."""

import json
import os
import urllib.request
from pathlib import Path

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "Ajimukti-Laksono")
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def gh_get(url: str):
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "profile-telemetry-updater")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    repos = gh_get(f"https://api.github.com/users/{OWNER}/repos?per_page=100&type=owner")
    public_repos = [r for r in repos if not r.get("fork") and not r.get("private")]

    buckets = {
        "JavaScript (ES6+)": 0,
        "PHP &amp; Laravel Blade": 0,
        "TypeScript": 0,
        "Python (FastAPI)": 0,
        "CSS / HTML / Docker": 0,
    }

    for r in public_repos:
        if r["name"].lower() == OWNER.lower():
            continue
        langs = gh_get(r["languages_url"])
        for lang, size in langs.items():
            if lang == "JavaScript":
                buckets["JavaScript (ES6+)"] += size
            elif lang in ("PHP", "Blade"):
                buckets["PHP &amp; Laravel Blade"] += size
            elif lang == "TypeScript":
                buckets["TypeScript"] += size
            elif lang == "Python":
                buckets["Python (FastAPI)"] += size
            else:
                buckets["CSS / HTML / Docker"] += size

    total = sum(buckets.values()) or 1
    pcts = {k: round(v * 100.0 / total, 1) for k, v in buckets.items()}

    render_svg(Path("assets/languages-dark.svg"), len(public_repos), pcts, dark=True)
    render_svg(Path("assets/languages-light.svg"), len(public_repos), pcts, dark=False)


def render_svg(out_path: Path, repo_count: int, pcts: dict, dark: bool):
    bg1, bg2 = ("#0D1117", "#111827") if dark else ("#FFFFFF", "#F8FAFC")
    stroke = "#1E293B" if dark else "#CBD5E1"
    title_col = "#F8FAFC" if dark else "#0F172A"
    accent = "#38BDF8" if dark else "#0284C7"
    text_col = "#E2E8F0" if dark else "#1E293B"
    muted = "#94A3B8" if dark else "#475569"
    pill_bg = "#1E293B" if dark else "#F1F5F9"
    line_col = "#1E293B" if dark else "#E2E8F0"
    colors = (
        ["#FACC15", "#818CF8", "#38BDF8", "#34D399", "#C084FC"]
        if dark
        else ["#EAB308", "#6366F1", "#0284C7", "#059669", "#9333EA"]
    )

    items = list(pcts.items())
    bar_x = 26.0
    bar_total = 488.0
    rects = []
    for idx, (_, pct) in enumerate(items):
        w = round(bar_total * (pct / 100.0), 1)
        rects.append(f'    <rect x="{bar_x:.1f}" y="54" width="{max(w, 2.0):.1f}" height="12" fill="{colors[idx]}" />')
        bar_x += w

    coords = [(6, 20, 220, 0), (262, 276, 488, 0), (6, 20, 220, 34), (262, 276, 488, 34), (6, 20, 220, 68)]
    legends = []
    for idx, (label, pct) in enumerate(items):
        cx, tx, px, y = coords[idx]
        legends.append(
            f'    <circle cx="{cx}" cy="{y}" r="5" fill="{colors[idx]}" />\n'
            f'    <text x="{tx}" y="{y + 4}" font-weight="600" fill="{text_col}">{label}</text>\n'
            f'    <text x="{px}" y="{y + 4}" text-anchor="end" class="mono" font-size="12" fill="{muted}">{pct:.1f}%</text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 215" width="100%" height="100%" role="img" aria-label="Top Languages Across Public Repositories">
  <defs>
    <linearGradient id="cardBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{bg1}" />
      <stop offset="100%" stop-color="{bg2}" />
    </linearGradient>
    <linearGradient id="shimmerGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0" />
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.45" />
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0" />
    </linearGradient>
  </defs>
  <style>
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace; }}
    @keyframes barShimmer {{ 0% {{ transform: translateX(-140px); }} 100% {{ transform: translateX(560px); }} }}
    @keyframes syncPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    .shimmer {{ animation: barShimmer 3.8s ease-in-out infinite; }}
    .sync-dot {{ animation: syncPulse 2s ease-in-out infinite; }}
  </style>
  <rect x="1" y="1" width="538" height="213" rx="14" fill="url(#cardBg)" stroke="{stroke}" stroke-width="1.5" />
  <text x="26" y="36" class="sans" font-size="16" font-weight="700" fill="{title_col}">Language Telemetry &amp; Stack Footprint</text>
  <circle class="sync-dot" cx="404" cy="31" r="4" fill="#10B981" />
  <text x="514" y="36" text-anchor="end" class="mono" font-size="11.5" font-weight="600" fill="{accent}">{repo_count} PUBLIC REPOS</text>
  <clipPath id="barClip"><rect x="26" y="54" width="488" height="12" rx="6" /></clipPath>
  <g clip-path="url(#barClip)">
{chr(10).join(rects)}
    <g class="shimmer"><rect x="0" y="54" width="120" height="12" fill="url(#shimmerGrad)" /></g>
  </g>
  <g transform="translate(26, 94)" class="sans" font-size="13">
{chr(10).join(legends)}
    <rect x="256" y="56" width="232" height="24" rx="6" fill="{pill_bg}" />
    <text x="372" y="72" text-anchor="middle" class="mono" font-size="11" font-weight="600" fill="{accent}">Full-Stack  •  REST  •  SSE</text>
  </g>
  <line x1="26" y1="184" x2="514" y2="184" stroke="{line_col}" stroke-width="1" />
  <text x="26" y="201" class="mono" font-size="10.5" fill="#64748B">Auto-synced via GitHub REST API</text>
  <text x="514" y="201" text-anchor="end" class="mono" font-size="10.5" fill="#64748B">@{OWNER}</text>
</svg>
"""
    out_path.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
