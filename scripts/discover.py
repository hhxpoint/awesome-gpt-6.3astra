#!/usr/bin/env python3
"""Find newly published GPT-6.3 Astra projects on GitHub.

Candidates land in data/inbox.json for review; nothing is published
automatically, so the quality bar stays with a human. Uses GH_TOKEN when set.
"""
import json
import os
import ssl
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data' / 'works.json'
INBOX = ROOT / 'data' / 'inbox.json'
CST = timezone(timedelta(hours=8))

QUERIES = [
    '"gpt-6.3 astra" in:description',
    '"gpt-6.3astra" in:name,description',
    '"gpt 6.3 astra" in:name,description',
    'topic:gpt-6-astra',
    'topic:gpt-6-3-astra',
]

VISUAL = ('3d', 'blender', 'three', 'webgl', 'webgpu', 'game', 'render', 'graphic',
          'animation', 'film', 'scene', 'art', 'interactive', 'visual', 'shader',
          'gif', 'voxel', 'video', 'design', 'world', 'dragon', 'flight', 'ocean',
          'city', 'simulation', 'creative', 'procedural', 'motion', 'model')
NOISE = ('rss', 'feeds', 'router', 'leaderboard', 'benchmark', 'agents.md',
         'claude.md', 'prompt library', 'api wrapper', 'awesome', 'trading',
         'prompts', 'skills', 'tutorial', 'guide', 'resources', 'comparison',
         'versus', ' vs ', 'use cases', 'configures', 'free download',
         'crack', 'keygen', 'vpn', 'desktop workflows')
SKIP = {'hhxpoint/awesome-gpt-6.3astra'}

CTX = ssl._create_unverified_context()


def search(q, token, recent):
    params = urllib.parse.urlencode({
        'q': f'{q} pushed:>{recent}', 'sort': 'updated', 'order': 'desc', 'per_page': 20})
    req = urllib.request.Request(
        f'https://api.github.com/search/repositories?{params}',
        headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'awesome-astra-bot',
                 **({'Authorization': f'token {token}'} if token else {})})
    with urllib.request.urlopen(req, timeout=45, context=CTX) as r:
        return json.loads(r.read().decode()).get('items', [])


def norm(url):
    return (url or '').rstrip('/').lower()


def main():
    token = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN') or ''
    data = json.loads(DATA.read_text(encoding='utf-8'))
    known = {norm(w.get('source')) for w in data['works'] if w.get('source')}
    known |= {norm(w.get('url')) for w in data['works'] if w.get('url')}

    inbox = json.loads(INBOX.read_text(encoding='utf-8')) if INBOX.exists() else {
        'updated': '', 'candidates': []}
    seen = {norm(c['url']) for c in inbox['candidates']}
    recent = (datetime.now(timezone.utc) - timedelta(days=14)).date().isoformat()

    found = []
    for q in QUERIES:
        try:
            items = search(q, token, recent)
        except Exception as e:
            print(f'  query failed ({q}): {type(e).__name__}')
            continue
        for it in items:
            url = norm(it['html_url'])
            if it['full_name'] in SKIP or it['full_name'].lower().endswith('/awesome-gpt-6.3astra'):
                continue
            if url in known or url in seen or url in {norm(f['url']) for f in found}:
                continue
            desc = (it.get('description') or '').strip()
            if not desc and not it.get('homepage'):
                continue
            text = ' '.join([it['full_name'], desc, ' '.join(it.get('topics', []))]).lower()
            if not any(k in text for k in VISUAL) or any(k in text for k in NOISE):
                continue
            found.append({
                'repo': it['full_name'],
                'url': it['html_url'],
                'homepage': it.get('homepage') or '',
                'description': desc[:240],
                'stars': it.get('stargazers_count', 0),
                'pushed_at': it.get('pushed_at', ''),
                'topics': it.get('topics', [])[:8],
                'status': 'new',
                'found': datetime.now(CST).date().isoformat(),
            })

    if found:
        inbox['candidates'] = (inbox['candidates'] + found)[-200:]
        inbox['updated'] = datetime.now(CST).date().isoformat()
        INBOX.write_text(json.dumps(inbox, ensure_ascii=False, indent=1) + '\n',
                         encoding='utf-8', newline='\n')
    print(f'new candidates: {len(found)} (inbox {len(inbox["candidates"])})')


if __name__ == '__main__':
    main()
