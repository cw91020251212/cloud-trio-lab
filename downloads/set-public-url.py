#!/usr/bin/env python3
# UTF-8 / LF. Python 3.9 or newer; no packages or internet connection needed.
"""Change this course's canonical and social-sharing URLs before publishing.

Windows: py set-public-url.py https://example.com/course/ --dry-run
macOS/Linux: python3 set-public-url.py https://example.com/course/ --dry-run
Remove --dry-run to save. The default course folder is the parent of downloads/.
Only *.html is edited; ZIP files are never opened. Keep a copy before saving.
"""
from __future__ import annotations
import argparse
import html
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import quote, urlsplit, urlunsplit


class Tag(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.name = ''
        self.attrs = {}
        self.feed(source)

    def handle_starttag(self, name, attrs):
        self.name = name
        self.attrs = dict(attrs)

    handle_startendtag = handle_starttag


def replace_attribute(tag, name, value):
    escaped = html.escape(value, quote=True)
    pattern = re.compile(r'(\s' + re.escape(name) + r'\s*=\s*)(?:"[^"]*"|\'[^\']*\'|[^\s>]+)', re.I)
    if pattern.search(tag):
        return pattern.sub(lambda m: m.group(1) + '"' + escaped + '"', tag, count=1)
    return re.sub(r'\s*/?>$', lambda m: f' {name}="{escaped}"' + m.group(0), tag, count=1)


def update_html(source, page_url, image_url):
    found = set()

    def update(match):
        tag = match.group(0)
        parsed = Tag(tag)
        attrs = parsed.attrs
        if parsed.name == 'link' and 'canonical' in (attrs.get('rel') or '').lower().split():
            found.add('canonical')
            return replace_attribute(tag, 'href', page_url)
        prop = (attrs.get('property') or attrs.get('name') or '').lower()
        if parsed.name == 'meta' and prop in {'og:url', 'og:image'}:
            found.add(prop)
            return replace_attribute(tag, 'content', page_url if prop == 'og:url' else image_url)
        if parsed.name == 'meta' and prop == 'og:image:secure_url':
            return replace_attribute(tag, 'content', image_url)
        if parsed.name == 'meta' and prop in {'twitter:image', 'twitter:image:src'}:
            return replace_attribute(tag, 'content', image_url)
        if parsed.name == 'meta' and prop == 'twitter:url':
            return replace_attribute(tag, 'content', page_url)
        return tag

    # Never mistake example tags inside scripts, styles or comments for metadata.
    blocks = re.compile(r'<!--[\s\S]*?-->|<(script|style)\b[^>]*>[\s\S]*?</\1\s*>', re.I)
    chunks = []
    previous = 0
    tags = re.compile(r'<(?:link|meta)\b(?:[^>"\']|"[^"]*"|\'[^\']*\')*>', re.I)
    for block in blocks.finditer(source):
        chunks.append(tags.sub(update, source[previous:block.start()]))
        chunks.append(block.group(0))
        previous = block.end()
    chunks.append(tags.sub(update, source[previous:]))
    result = ''.join(chunks)
    additions = []
    if 'canonical' not in found:
        additions.append(f'<link rel="canonical" href="{html.escape(page_url, quote=True)}">')
    for prop, value in [('og:url', page_url), ('og:image', image_url)]:
        if prop not in found:
            additions.append(f'<meta property="{prop}" content="{html.escape(value, quote=True)}">')
    if additions:
        insert = '\n' + '\n'.join(additions) + '\n'
        head = re.search(r'<head\b[^>]*>', result, re.I)
        if head:
            result = result[:head.end()] + insert + result[head.end():]
        else:
            # The publishing pages should have an explicit head. Refuse to
            # invent document structure in a teaching example or malformed file.
            raise ValueError('缺少 <head>，請先補好 HTML 文件結構，再執行工具')
    return result


def main():
    parser = argparse.ArgumentParser(description='統一修改 HTML 公開網址及分享圖片；唔會讀取或改動 ZIP。')
    parser.add_argument('base', nargs='?', help='網站 course/ 完整 HTTPS 網址，例如 https://example.com/course/')
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent.parent,
                        help='course 資料夾（預設係 downloads 上一層）')
    parser.add_argument('--image', default='assets/whatsapp-course.jpg',
                        help='分享圖片，相對 course/ 嘅路徑（預設 assets/whatsapp-course.jpg）')
    parser.add_argument('--dry-run', action='store_true', help='只預覽，唔儲存')
    args = parser.parse_args()
    if not args.base:
        parser.print_help()
        print('\n請複製上面嘅指令，換成自己公開網址。先加 --dry-run 預覽。')
        return 0
    parts = urlsplit(args.base)
    if parts.scheme != 'https' or not parts.netloc or parts.username or parts.password or parts.query or parts.fragment:
        parser.error('請輸入完整 HTTPS 網址，唔好加登入資料、? 查詢或 # 段落')
    base = urlunsplit((parts.scheme, parts.netloc, parts.path.rstrip('/') + '/', '', ''))
    image = Path(args.image)
    if image.is_absolute() or '..' in image.parts or ':' in args.image or '\\' in args.image:
        parser.error('--image 要係 course/ 內嘅相對路徑，唔可以指向外面')
    root = args.root.resolve()
    if not root.is_dir():
        parser.error(f'搵唔到 course 資料夾：{root}')
    if not (root / image).is_file():
        parser.error(f'搵唔到分享圖片：{root / image}；請用 --image 指定正確檔案')
    image_url = base + quote(image.as_posix(), safe='/')
    changes = []
    try:
        for path in sorted(root.rglob('*.html')):
            relative = path.relative_to(root)
            if path.is_symlink() or any(p.startswith('.') or p in {'node_modules', '__pycache__'} for p in relative.parts):
                continue
            page_path = relative.as_posix()
            if relative.name == 'index.html':
                page_path = page_path[:-len('index.html')]
            page_url = base + quote(page_path, safe='/')
            source = path.read_text(encoding='utf-8-sig')
            try:
                revised = update_html(source, page_url, image_url)
            except ValueError as exc:
                raise ValueError(f'{relative}: {exc}') from exc
            if source != revised:
                changes.append((path, revised))
        if not any(root.rglob('*.html')):
            raise ValueError('資料夾內冇 HTML；請將工具放返 course/downloads，或用 --root 指定 course')
        for path, revised in changes:
            print(('預覽：' if args.dry_run else '修改：') + str(path.relative_to(root)))
            if not args.dry_run:
                with path.open('w', encoding='utf-8', newline='\n') as handle:
                    handle.write(revised)
        print(f'公開根網址：{base}\n分享圖片：{image_url}\n' +
              (f'會改 {len(changes)} 個 HTML；未儲存。移除 --dry-run 再執行。' if args.dry_run
               else f'已改 {len(changes)} 個 HTML。請重新部署，再測公開頁面同分享圖片。'))
    except (OSError, UnicodeError, ValueError) as exc:
        print(f'未完成：{exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
