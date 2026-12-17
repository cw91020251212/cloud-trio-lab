#!/usr/bin/env python3
"""Build an isolated Wrangler directory from the site's runtime files only."""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DESTINATION = ROOT.parent / 'cloud-trio-preview'
ROOT_FILES = (
    'index.html', 'resources.html', 'share.html', 'manifest.webmanifest',
    'icon.png', 'icon-192.png', 'share-card.jpg',
)
SITE_DIRECTORIES = ('assets', 'classic', 'course', 'downloads', 'lessons', 'media', 'practice', 'resources')
REMOTE_LARGE_FILES = {
    'media/03.mp4', 'media/05.mp4', 'media/07.mp4', 'media/08.mp4', 'media/09.mp4', 'media/10.mp4',
    'downloads/cloud-trio-course.zip',
}
MAX_STATIC_FILE_BYTES = 5 * 1024 * 1024
MAX_STATIC_FILE_COUNT = 1000


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', nargs='?', type=Path, default=DEFAULT_DESTINATION)
    destination = parser.parse_args().destination.expanduser().resolve()
    if destination.exists() and any(destination.iterdir()):
        raise SystemExit(f'Refusing to overwrite a non-empty directory: {destination}')
    destination.mkdir(parents=True, exist_ok=True)
    public = destination / 'public'
    public.mkdir(exist_ok=True)

    files: list[Path] = []
    for relative in ROOT_FILES:
        path = ROOT / relative
        if path.is_file():
            files.append(path)
    for directory in SITE_DIRECTORIES:
        source = ROOT / directory
        if source.exists():
            files.extend(path for path in source.rglob('*') if path.is_file())

    copied = 0
    total = 0
    for source in sorted(files):
        if source.is_symlink() or not source.resolve().is_relative_to(ROOT):
            raise SystemExit(f'Refusing unexpected source path: {source}')
        relative = source.relative_to(ROOT).as_posix()
        if relative in REMOTE_LARGE_FILES:
            continue
        size = source.stat().st_size
        if size > MAX_STATIC_FILE_BYTES:
            raise SystemExit(f'Unlisted file exceeds Cloudflare temporary asset limit: {relative} ({size} bytes)')
        target = public / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        copied += 1
        total += size

    if copied > MAX_STATIC_FILE_COUNT:
        raise SystemExit(f'Too many static files for temporary deployment: {copied}')
    for filename in ('worker.mjs', 'wrangler.jsonc'):
        shutil.copy2(Path(__file__).with_name(filename), destination / filename)
    print(f'Built {copied} static files ({total:,} bytes) in {public}')
    print(f'Large paths served through the fixed-origin Worker allowlist: {len(REMOTE_LARGE_FILES)}')


if __name__ == '__main__':
    main()
