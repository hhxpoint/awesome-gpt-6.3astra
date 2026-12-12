#!/usr/bin/env python3
"""Encode a preview GIF in the format this list uses.

  python scripts/encode_preview.py input.mp4 slug [--ss 0.5] [--t 3.2]
  python scripts/encode_preview.py input.png slug --still

Requires ffmpeg on PATH. Output goes to assets/previews/<slug>.gif|.webp.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'previews'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('input')
    ap.add_argument('slug')
    ap.add_argument('--ss', default='0.5', help='seek before encoding (seconds)')
    ap.add_argument('--t', default='3.2', help='clip length (seconds)')
    ap.add_argument('--still', action='store_true', help='write a WebP still instead of a GIF')
    ap.add_argument('--width', type=int, default=480)
    args = ap.parse_args()

    ff = shutil.which('ffmpeg')
    if not ff:
        sys.exit('ffmpeg not found on PATH; install it or encode with your own tool and drop the file in assets/previews/')

    OUT.mkdir(parents=True, exist_ok=True)
    if args.still:
        dst = OUT / f'{args.slug}.webp'
        subprocess.run([ff, '-y', '-loglevel', 'error', '-i', args.input,
                        '-frames:v', '1', '-vf', f'scale={min(args.width * 2, 900)}:-2',
                        '-quality', '82', str(dst)], check=True)
    else:
        dst = OUT / f'{args.slug}.gif'
        vf = (f'fps=10,scale={args.width}:-2:flags=lanczos,split[a][b];'
              f'[a]palettegen=max_colors=128:stats_mode=diff[p];'
              f'[b][p]paletteuse=dither=bayer:bayer_scale=3')
        subprocess.run([ff, '-y', '-loglevel', 'error', '-ss', args.ss, '-t', args.t,
                        '-i', args.input, '-filter_complex', vf, '-loop', '0', str(dst)],
                       check=True)
    size = dst.stat().st_size
    print(f'wrote {dst.relative_to(ROOT)} ({size // 1024} KB)')
    if size > 1_000_000:
        print('warning: over 1 MB — try --width 360 or --t 2.8')


if __name__ == '__main__':
    main()
