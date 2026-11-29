#!/usr/bin/env python3
"""Check the static presentation using only the Python standard library."""

import html
import re
import struct
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


ALLOWED = {
    '.gitignore', '.nojekyll', 'AGENTS.md', 'CLAUDE.md', 'GEMINI.md',
    'LICENSE', 'README.md', 'index.html',
    'assets/favicon.svg',
    'assets/fonts/GoogleSans-Bold.ttf',
    'assets/fonts/GoogleSans-Medium.ttf',
    'assets/fonts/GoogleSans-Regular.ttf',
    'assets/fonts/IBMPlexSansThai-Bold.ttf',
    'assets/fonts/IBMPlexSansThai-Medium.ttf',
    'assets/fonts/IBMPlexSansThai-Regular.ttf',
    'assets/fonts/IBMPlexSansThai-SemiBold.ttf',
    'assets/fonts/OFL-GoogleSans.txt',
    'assets/fonts/OFL-IBMPlexSansThai.txt',
    'assets/images/01-cover.jpg',
    'assets/images/02-dev-to-pm.jpg',
    'assets/images/03-wms-warehouse.jpg',
    'assets/images/04-before-after-check.jpg',
    'assets/images/05-ai-4roles.jpg',
    'assets/images/06-orca-decisions.jpg',
    'assets/images/07-orca-bot-team.jpg',
    'assets/images/08-fde-onsite.jpg',
    'assets/images/09-my-goals.jpg',
    'assets/tayakorn-srisoem-pm-khaojai-it-resume.pdf',
    'scripts/check_site.py',
}
KNOWN_EXTERNAL_RELATIVE = ['../landing/site/index.html']
MACHINE_PATH = re.compile(r'/(?:Users|home)/|[A-Za-z]:\\|file:' + '/' * 2)


def jpeg_segments(data):
    """Yield marker and payload before compressed image data."""
    if data[:2] != b'\xff\xd8':
        raise ValueError('invalid JPEG signature')
    pos = 2
    while pos < len(data):
        if data[pos] != 0xff:
            raise ValueError('invalid JPEG marker')
        while pos < len(data) and data[pos] == 0xff:
            pos += 1
        if pos >= len(data):
            raise ValueError('truncated JPEG marker')
        marker = data[pos]
        pos += 1
        if marker in (0xda, 0xd9):
            return
        if marker == 0x01 or 0xd0 <= marker <= 0xd7:
            continue
        if pos + 2 > len(data):
            raise ValueError('truncated JPEG segment length')
        size = int.from_bytes(data[pos:pos + 2], 'big')
        if size < 2 or pos + size > len(data):
            raise ValueError('invalid JPEG segment length')
        yield marker, data[pos + 2:pos + size]
        pos += size
    raise ValueError('missing JPEG image data')


def exif_has_gps(payload):
    if not payload.startswith(b'Exif\x00\x00'):
        return False
    data = payload[6:]
    if data[:2] not in (b'II', b'MM'):
        raise ValueError('invalid EXIF byte order')
    endian = '<' if data[:2] == b'II' else '>'

    def number(offset, kind):
        size = struct.calcsize(kind)
        if offset < 0 or offset + size > len(data):
            raise ValueError('EXIF offset outside segment')
        return struct.unpack_from(endian + kind, data, offset)[0]

    if number(2, 'H') != 42:
        raise ValueError('invalid EXIF TIFF signature')
    pending = [number(4, 'I')]
    seen = set()
    while pending:
        offset = pending.pop()
        if not offset or offset in seen:
            continue
        seen.add(offset)
        count = number(offset, 'H')
        for i in range(count):
            entry = offset + 2 + 12 * i
            tag = number(entry, 'H')
            if tag == 0x8825:
                return True
            if tag in (0x8769, 0xa005):
                pending.append(number(entry + 8, 'I'))
        pending.append(number(offset + 2 + 12 * count, 'I'))
    return False


def repo_files(root):
    try:
        raw = subprocess.check_output(
            ['git', '-C', str(root), 'ls-files', '--cached', '--others',
             '--exclude-standard', '-z'], stderr=subprocess.DEVNULL,
        )
        files = {p.decode() for p in raw.split(b'\x00') if p}
        ignored = subprocess.check_output(
            ['git', '-C', str(root), 'ls-files', '--others', '--ignored',
             '--exclude-standard', '-z'], stderr=subprocess.DEVNULL,
        )
        # Only untracked, ignored system files and caches may stay local.
        local_only = re.compile(
            r'(?:^|/)(?:\.DS_Store|\._[^/]*|\.AppleDouble|__pycache__|\.pytest_cache)(?:/|$)'
            r'|\.py[cod]$'
        )
        ignored_names = {item.decode() for item in ignored.split(b'\x00') if item}
        files.update(name for name in ignored_names if not local_only.search(name))
        return files
    except subprocess.CalledProcessError:
        return {p.relative_to(root).as_posix() for p in root.rglob('*')
                if p.is_file() and '.git' not in p.relative_to(root).parts}


def check(root):
    errors = []
    warnings = []
    files = repo_files(root)
    errors.extend('missing file: ' + p for p in sorted(ALLOWED - files))
    errors.extend('extra file: ' + p for p in sorted(files - ALLOWED))
    index = root / 'index.html'
    text = index.read_text(encoding='utf-8') if index.is_file() else ''
    if '<meta name="robots" content="noindex">' not in text:
        errors.append('missing robots noindex meta')
    if '<link rel="icon" type="image/svg+xml" href="assets/favicon.svg">' not in text:
        errors.append('missing SVG favicon link')
    if not (root / 'assets/favicon.svg').is_file():
        errors.append('missing SVG favicon file')
    if (root / 'robots.txt').exists():
        errors.append('robots.txt must be absent')
    refs = re.findall(
        r'''\b(?:src|href)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))|url\(\s*(?:"([^"]*)"|'([^']*)'|([^)]*))\s*\)''',
        text, re.I,
    )
    for reference in sorted({html.unescape(next((v for v in row if v), '')).strip()
                             for row in refs}):
        if not reference or reference.startswith('#'):
            continue
        parsed = urlsplit(reference)
        if parsed.scheme.lower() in ('data', 'http', 'https', 'mailto', 'tel'):
            continue
        path = unquote(parsed.path)
        if path in KNOWN_EXTERNAL_RELATIVE:
            warnings.append('known external relative link: ' + path)
            continue
        target = (root / path).resolve()
        if not target.is_relative_to(root.resolve()) or not target.is_file():
            errors.append('missing or outside relative target: ' + reference)
    for name in sorted(files):
        path = root / name
        if not path.is_file():
            errors.append('file unavailable: ' + name)
            continue
        if path.stat().st_size > 50 * 1024 * 1024:
            errors.append('file exceeds 50 MiB: ' + name)
        data = path.read_bytes()
        if path.suffix.lower() not in ('.ttf', '.jpg', '.jpeg', '.pdf'):
            try:
                decoded = data.decode('utf-8')
            except UnicodeDecodeError:
                continue
            if MACHINE_PATH.search(decoded):
                errors.append('machine path in text: ' + name)
    for path in sorted((root / 'assets/images').glob('*.jpg')):
        try:
            if any(marker == 0xe1 and exif_has_gps(payload)
                   for marker, payload in jpeg_segments(path.read_bytes())):
                errors.append('EXIF GPS present: ' + path.name)
        except (ValueError, struct.error) as exc:
            errors.append('JPEG metadata unreadable: ' + path.name + ': ' + str(exc))
    if not (root / 'LICENSE').is_file():
        errors.append('LICENSE missing')
    if len(list((root / 'assets/fonts').glob('OFL-*.txt'))) != 2:
        errors.append('expected two font license files')
    for warning in warnings:
        print('WARN:', warning)
    for error in errors:
        print('FAIL:', error)
    print(f'Checked {len(files)} files; {len(errors)} errors; {len(warnings)} warnings')
    return 1 if errors else 0


if __name__ == '__main__':
    try:
        sys.exit(check(Path(__file__).resolve().parents[1]))
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print('FAIL:', exc)
        sys.exit(1)
