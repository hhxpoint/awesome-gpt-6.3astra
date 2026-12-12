#!/usr/bin/env python3
"""Render assets/stats.svg — an animated dashboard of the collection.

Deterministic: the same data/history produces byte-identical output.
"""
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data' / 'works.json'
HIST = ROOT / 'data' / 'history.json'
OUT = ROOT / 'assets' / 'stats.svg'

CATS = [
    ('worlds', 'Worlds &amp; scenes', '#8b5cf6'),
    ('modeling', '3D &amp; modeling', '#22d3ee'),
    ('games', 'Games', '#f472b6'),
    ('films', 'Films', '#fbbf24'),
    ('graphics', 'Graphics', '#34d399'),
]


def fmt(n):
    if n >= 1_000_000:
        return f'{n / 1_000_000:.1f}M'.replace('.0M', 'M')
    if n >= 1_000:
        return f'{n / 1_000:.1f}K'.replace('.0K', 'K')
    return str(n)


def spark(points, x, y, w, h):
    if len(points) < 2:
        points = points * 2
    lo, hi = min(points), max(points)
    span = max(hi - lo, 1)
    step = w / (len(points) - 1)
    pts = [(x + i * step, y + h - (v - lo) / span * h * 0.82 - h * 0.09)
           for i, v in enumerate(points)]
    line = ' '.join(f'{px:.1f},{py:.1f}' for px, py in pts)
    area = f'{x},{y + h} ' + line + f' {x + w},{y + h}'
    return line, area


def build():
    data = json.loads(DATA.read_text(encoding='utf-8'))
    works = data['works']
    meta = data['meta']
    hist = json.loads(HIST.read_text(encoding='utf-8')) if HIST.exists() else []
    today = date.today().isoformat()

    n = len(works)
    gifs = sum(1 for w in works if w['preview_kind'] == 'gif')
    stills = n - gifs
    gh = sum(1 for w in works if w.get('source'))
    likes = sum((w.get('stats') or {}).get('likes', 0) for w in works)
    views = sum((w.get('stats') or {}).get('views', 0) for w in works)
    counts = {cid: sum(1 for w in works if w['category'] == cid) for cid, _, _ in CATS}

    tags = {}
    for w in works:
        for t in w.get('tags', []):
            tags[t] = tags.get(t, 0) + 1
    top_tags = [t for t, _ in sorted(tags.items(), key=lambda kv: (-kv[1], kv[0]))[:5]]

    series = [h['works'] for h in hist][-30:]
    if not series:
        series = [n]
    line, area = spark(series, 60, 300, 300, 78)

    width, height = 1200, 460
    maxc = max(counts.values()) or 1
    bar_x, bar_w = 452, 300
    bars = []
    for i, (cid, label, color) in enumerate(CATS):
        y = 176 + i * 44
        val = counts[cid]
        w = max(6, round(val / maxc * bar_w))
        bars.append(
            f'<text x="{bar_x - 14}" y="{y + 13}" text-anchor="end" font-size="15" fill="#94a3b8">{label}</text>'
            f'<rect x="{bar_x}" y="{y}" width="{bar_w}" height="18" rx="9" fill="#1e293b"/>'
            f'<rect x="{bar_x}" y="{y}" width="0" height="18" rx="9" fill="{color}" opacity=".9">'
            f'<animate attributeName="width" from="0" to="{w}" dur="1.4s" begin="{0.15 * i:.2f}s" fill="freeze"/></rect>'
            f'<text x="{bar_x + bar_w + 14}" y="{y + 14}" font-size="16" font-weight="700" fill="#e2e8f0">{val}</text>')

    circ = 2 * 3.14159 * 74
    frac_gh = gh / n if n else 0
    dash_gh = circ * frac_gh

    pct = round(gifs / n * 100) if n else 0
    date_lbl = meta.get('updated', today)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Collection statistics">
<defs>
 <radialGradient id="g1" cx="18%" cy="10%" r="60%"><stop offset="0%" stop-color="#312e81" stop-opacity=".55"/><stop offset="100%" stop-color="#312e81" stop-opacity="0"/></radialGradient>
 <radialGradient id="g2" cx="86%" cy="88%" r="55%"><stop offset="0%" stop-color="#0e7490" stop-opacity=".35"/><stop offset="100%" stop-color="#0e7490" stop-opacity="0"/></radialGradient>
 <linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#22d3ee" stop-opacity=".35"/><stop offset="100%" stop-color="#22d3ee" stop-opacity="0"/></linearGradient>
 <linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#8b5cf6"/><stop offset="100%" stop-color="#22d3ee"/></linearGradient>
</defs>
<rect width="{width}" height="{height}" rx="18" fill="#08080f"/>
<rect width="{width}" height="{height}" rx="18" fill="url(#g1)"/>
<rect width="{width}" height="{height}" rx="18" fill="url(#g2)"/>
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="17" fill="none" stroke="#27272a"/>

<g font-family="'Segoe UI',system-ui,Helvetica,Arial,sans-serif">
 <text x="60" y="58" font-size="13" letter-spacing="6" fill="#818cf8">GALLERY PULSE</text>
 <text x="{width - 60}" y="58" font-size="13" letter-spacing="2" fill="#64748b" text-anchor="end">{date_lbl} · nightly 22:30 UTC+8</text>
 <line x1="60" y1="78" x2="{width - 60}" y2="78" stroke="#27272a"/>

 <text x="60" y="182" font-size="92" font-weight="800" fill="#f8fafc">{n}</text>
 <text x="60" y="216" font-size="14" letter-spacing="4" fill="#a5b4fc">CURATED WORKS</text>
 <text x="60" y="258" font-size="14" fill="#94a3b8"><tspan fill="#22d3ee" font-weight="700">{gifs}</tspan> animated · <tspan fill="#e2e8f0" font-weight="700">{stills}</tspan> stills · <tspan fill="#e2e8f0" font-weight="700">{gh}</tspan> open source</text>

 <text x="60" y="298" font-size="11" letter-spacing="3" fill="#64748b">WORKS OVER TIME</text>
 <path d="M {area}" fill="url(#area)"/>
 <polyline points="{line}" fill="none" stroke="#22d3ee" stroke-width="2.4" stroke-linejoin="round"/>
 <circle cx="{60 + 300}" cy="{300 + 78 - ((series[-1] - min(series)) / max(max(series) - min(series), 1) * 78 * 0.82 + 78 * 0.09):.0f}" r="4" fill="#22d3ee">
   <animate attributeName="opacity" values="1;.25;1" dur="2.6s" repeatCount="indefinite"/></circle>

 <text x="{bar_x - 14}" y="128" font-size="11" letter-spacing="3" fill="#64748b" text-anchor="end">BY CATEGORY</text>
 {''.join(bars)}

 <text x="880" y="128" font-size="11" letter-spacing="3" fill="#64748b">PREVIEW FORMAT</text>
 <g transform="translate(1044 218)">
  <circle r="74" fill="none" stroke="#1e293b" stroke-width="16"/>
  <circle r="74" fill="none" stroke="url(#ring)" stroke-width="16" stroke-linecap="round" stroke-dasharray="{dash_gh:.1f} {circ - dash_gh:.1f}" transform="rotate(-90)" stroke-dashoffset="{dash_gh:.1f}">
   <animate attributeName="stroke-dashoffset" from="{dash_gh:.1f}" to="0" dur="1.4s" fill="freeze"/>
  </circle>
  <text y="-6" text-anchor="middle" font-size="30" font-weight="800" fill="#f8fafc">{pct}%</text>
  <text y="18" text-anchor="middle" font-size="11" letter-spacing="2" fill="#94a3b8">ANIMATED</text>
 </g>
 <text x="880" y="336" font-size="13" fill="#64748b">X posts <tspan fill="#e2e8f0" font-weight="700">{n - gh}</tspan> · GitHub <tspan fill="#e2e8f0" font-weight="700">{gh}</tspan></text>
 <text x="880" y="360" font-size="13" fill="#64748b">{fmt(likes)} likes · {fmt(views)} views</text>
 <text x="880" y="384" font-size="12" fill="#475569">{' · '.join(top_tags)}</text>

 <line x1="60" y1="410" x2="{width - 60}" y2="410" stroke="#27272a"/>
 <text x="60" y="438" font-size="12" fill="#64748b">data/works.json · rebuilt nightly by .github/workflows/nightly.yml</text>
 <text x="{width - 60}" y="438" text-anchor="end" font-size="12" fill="#818cf8">hhxpoint.github.io/awesome-gpt-6.3astra</text>
</g>
</svg>
'''
    OUT.write_text(svg, encoding='utf-8', newline='\n')
    print(f'wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)')


if __name__ == '__main__':
    build()
