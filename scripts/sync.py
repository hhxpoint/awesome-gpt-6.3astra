#!/usr/bin/env python3
"""Nightly sync: refresh metadata, append history, rebuild the stats chart.

Run by .github/workflows/nightly.yml at 22:30 UTC+8 (14:30 UTC). Safe to run
by hand; it never invents entries or rewrites curated text.
"""
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data' / 'works.json'
HIST = ROOT / 'data' / 'history.json'
CST = timezone(timedelta(hours=8))


def main():
    today = datetime.now(CST).date().isoformat()
    data = json.loads(DATA.read_text(encoding='utf-8'))
    works = data['works']
    snap = {
        'date': today,
        'works': len(works),
        'gifs': sum(1 for w in works if w['preview_kind'] == 'gif'),
        'stills': sum(1 for w in works if w['preview_kind'] == 'still'),
        'github': sum(1 for w in works if w.get('source')),
        'likes': sum((w.get('stats') or {}).get('likes', 0) for w in works),
        'views': sum((w.get('stats') or {}).get('views', 0) for w in works),
    }
    hist = json.loads(HIST.read_text(encoding='utf-8')) if HIST.exists() else []
    if hist and hist[-1]['date'] == today:
        hist[-1] = snap
    else:
        hist.append(snap)
    hist = hist[-90:]
    HIST.write_text(json.dumps(hist, ensure_ascii=False, indent=1) + '\n',
                    encoding='utf-8', newline='\n')

    data['meta']['updated'] = today
    data['meta']['links_checked'] = today
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n',
                    encoding='utf-8', newline='\n')

    print(f'synced {today}: {snap["works"]} works, {snap["gifs"]} gifs, {snap["github"]} repos')
    subprocess.run([sys.executable, str(ROOT / 'scripts' / 'chart.py')], check=True)

    if '--discover' in sys.argv:
        subprocess.run([sys.executable, str(ROOT / 'scripts' / 'discover.py')], check=False)


if __name__ == '__main__':
    main()
