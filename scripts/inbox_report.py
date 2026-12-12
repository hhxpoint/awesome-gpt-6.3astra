#!/usr/bin/env python3
"""Print today's fresh candidates as an issue body (empty output = no issue).

--mark-only flips reported candidates to "reported" after the issue is
created, so a same-day rerun does not open a duplicate issue.
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INBOX = ROOT / 'data' / 'inbox.json'
CST = timezone(timedelta(hours=8))


def fresh(inbox):
    today = datetime.now(CST).date().isoformat()
    return [c for c in inbox.get('candidates', [])
            if c.get('status') == 'new' and c.get('found') == today]


def write(inbox):
    INBOX.write_text(json.dumps(inbox, ensure_ascii=False, indent=1) + '\n',
                     encoding='utf-8', newline='\n')


def main():
    if not INBOX.exists():
        return
    inbox = json.loads(INBOX.read_text(encoding='utf-8'))
    todo = fresh(inbox)
    if '--mark-only' in sys.argv:
        if todo:
            for c in todo:
                c['status'] = 'reported'
            write(inbox)
        return
    if not todo:
        return
    print(f'{len(todo)} new repositories matched the Astra queries in the last 24 hours.')
    print('Review each one before adding: a real build, a preview, and a clear link back.\n')
    for c in todo:
        print(f"- [ ] **[{c['repo']}]({c['url']})** — ★ {c['stars']} · {c['description'] or 'no description'}")
        if c.get('homepage'):
            print(f"  - live: {c['homepage']}")
        if c.get('topics'):
            print(f"  - topics: `{'` `'.join(c['topics'])}`")
    print('\nAccepted works: add the entry to `data/works.json`, encode a preview and run '
          '`python scripts/build.py`.')


if __name__ == '__main__':
    main()
