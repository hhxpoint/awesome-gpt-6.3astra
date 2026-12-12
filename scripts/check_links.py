#!/usr/bin/env python3
"""Check every outbound link in data/works.json.

Exit 1 only for links that are confidently dead (404/410 or repeated network
errors). Bot-blocked hosts (X, some CDNs) are reported as unverified instead,
because a 403 there says nothing about the work.
"""
import json
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = 'Mozilla/5.0 (compatible; awesome-gpt-6.3astra link check)'
BLOCKED = ('x.com', 'twitter.com', 't.co')
SOFT = {401, 403, 405, 406, 429, 999}


def probe(url):
    last = None
    for attempt in range(3):
        for method in ('HEAD', 'GET'):
            req = urllib.request.Request(url, method=method,
                                         headers={'User-Agent': UA, 'Accept': '*/*'})
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    return r.status, None
            except urllib.error.HTTPError as e:
                last = e.code
                if e.code in SOFT:
                    return e.code, None
                if e.code in (404, 410):
                    break
            except (urllib.error.URLError, ssl.SSLError, TimeoutError, OSError) as e:
                last = str(e)
            if method == 'HEAD' and last in (405, 501):
                continue
        time.sleep(1.5 * (attempt + 1))
    return last, None


def main():
    data = json.loads((ROOT / 'data' / 'works.json').read_text(encoding='utf-8'))
    urls = set()
    for w in data['works']:
        for key in ('url', 'live', 'source', 'post'):
            u = w.get(key)
            if u and str(u).startswith('https://'):
                urls.add(u)
    print(f'checking {len(urls)} unique links')

    def run(u):
        status, _ = probe(u)
        host = urllib.parse.urlparse(u).hostname or ''
        if isinstance(status, int) and status < 400:
            return u, status, 'ok'
        if any(h in host for h in BLOCKED):
            return u, status, 'unverified (bot host)'
        if status in SOFT:
            return u, status, 'unverified (protected)'
        return u, status, 'dead'

    dead = []
    unverified = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        for u, status, verdict in ex.map(run, sorted(urls)):
            if verdict == 'dead':
                dead.append(u)
                print(f'DEAD {status} {u}')
            elif verdict != 'ok':
                unverified += 1
                print(f'{status} {verdict}: {u}')

    print(f'\n{len(urls) - len(dead) - unverified} ok, {unverified} unverified, {len(dead)} dead')
    if dead:
        sys.exit(1)


if __name__ == '__main__':
    main()
