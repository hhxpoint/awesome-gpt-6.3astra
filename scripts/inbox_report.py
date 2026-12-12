#!/usr/bin/env python3
"""Print today's fresh candidates as an issue body (empty output = no issue)."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INBOX = ROOT / 'data' / 'inbox.json'
CST = timezone(timedelta(hours=8))


def main():
    if not INBOX.exists():
        return
    inbox = json.loads(INBOX.read_text(encoding='utf-8'))
    today = datetime.now(CST).date().isoformat()
    fresh = [c for c in inbox.get('candidates', [])
             if c.get('status') == 'new' and c.get('found') == today]
    if not fresh:
        return
    print(f'{len(fresh)} new repositories matched the Astra queries in the last 24 hours.')
    print('Review each one before adding: a real build, a preview, and a clear link back.\n')
    for c in fresh:
        print(f"- [ ] **[{c['repo']}]({c['url']})** — ★ {c['stars']} · {c['description'] or 'no description'}")
        if c.get('homepage'):
            print(f"  - live: {c['homepage']}")
        if c.get('topics'):
            print(f"  - topics: `{'` `'.join(c['topics'])}`")
    print('\nAccepted works: add the entry to `data/works.json`, encode a preview and run '
          '`python scripts/build.py`.')


if __name__ == '__main__':
    main()
