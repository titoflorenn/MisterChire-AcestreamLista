#!/usr/bin/env python3
"""Generate an AceStream M3U from Misterchire's own public JSON catalogue."""
import hashlib
import json
import os
import re
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = 'https://www.misterchire.com/catalogo.json'
OUTPUT = ROOT / 'canales.m3u'
REPOSITORY = 'titoflorenn/MisterChire-AcestreamLista'
MAX_BYTES = 5 * 1024 * 1024
MIN_CHANNELS = 12
HASH = re.compile(r'^acestream://([0-9a-f]{40})$', re.I)
QUALITY = re.compile(r'\b(4320|2880|2160|1440|1080|720|576|480)\s*p?\b|\b(4k|2k|uhd|fhd|hd|sd)\b', re.I)


def text(value):
    return re.sub(r'\s+', ' ', value).strip() if isinstance(value, str) and len(value) <= 2048 else ''


def key(value):
    return text(QUALITY.sub(' ', value).strip(' *')).casefold()


def review():
    return {key(label): item for label, item in json.loads((ROOT / 'channel-names.json').read_text()).items()}


def collect():
    request = urllib.request.Request(SOURCE, headers={'User-Agent': 'TitoFlorenn-Misterchire-M3U/1', 'Accept': 'application/json'})
    with urllib.request.urlopen(request, timeout=30) as response:
        body = response.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError('Catalogue exceeds the size limit')
    return json.loads(body.decode('utf-8-sig'))


def normalize(data):
    if not isinstance(data, dict) or not isinstance(data.get('groups'), list):
        raise ValueError('Invalid catalogue structure')
    names = review()
    unique = {}
    for group in data['groups']:
        if not isinstance(group, dict) or not isinstance(group.get('stations'), list):
            raise ValueError('Invalid group structure')
        for station in group['stations']:
            if not isinstance(station, dict):
                raise ValueError('Invalid station structure')
            name, url = text(station.get('name')), text(station.get('url'))
            match = HASH.fullmatch(url)
            if not name or not match:
                continue
            item = names.get(key(name))
            official = item['Name'] if item else name
            if item:
                quality = QUALITY.search(name)
                suffix = ''
                if quality:
                    suffix = quality[1] + 'p' if quality[1] else {'4k': '2160p', 'uhd': '2160p', '2k': '2K', 'fhd': '1080p', 'hd': 'HD', 'sd': 'SD'}[quality[2].lower()]
                title = official + (' ' + suffix if suffix else '')
            else:
                title = name  # No guessed identity, country or logo for a new unreviewed label.
            unique.setdefault(match[1].lower(), {'name': title, 'official': official, 'group': text(group.get('name')), 'logo': item['Logo'] if item else None})
    return sorted(unique.items(), key=lambda row: (row[1]['official'].casefold(), row[1]['name'].casefold(), row[0]))


def render(items):
    def attribute(value):
        return text(value).replace('"', "'")
    lines = ['#EXTM3U']
    for source_id, item in items:
        attributes = f'tvg-name="{attribute(item["official"])}" group-title="{attribute(item["group"])}"'
        if item['logo']:
            attributes += f' tvg-logo="https://raw.githubusercontent.com/{REPOSITORY}/main/logos/{item["logo"]}"'
        lines.extend([f'#EXTINF:-1 {attributes},{item["name"]}', 'acestream://' + source_id])
    return '\n'.join(lines) + '\n'


def previous_count(content):
    return len(set(re.findall(r'(?im)^acestream://([0-9a-f]{40})\s*$', content)))


def update(output=OUTPUT, loader=collect):
    old = output.read_text(encoding='utf-8-sig') if output.exists() else ''
    previous = previous_count(old)
    try:
        items = normalize(loader())
        if len(items) < MIN_CHANNELS:
            raise ValueError('Incomplete catalogue')
        if previous and len(items) < previous * 0.30:
            raise ValueError('Catalogue lost more than 70 percent of sources')
    except (ValueError, OSError, urllib.error.URLError, TimeoutError):
        if old.lstrip().startswith('#EXTM3U') and previous >= MIN_CHANNELS:
            print('::warning::Catalogue unavailable or incomplete; retained the previous valid list.')
            return {'status': 'retained', 'sources': previous}
        raise
    updated = render(items)
    result = {'status': 'unchanged' if updated == old else 'updated', 'sources': len(items)}
    if updated != old:
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=output.parent, delete=False) as handle:
                temporary = Path(handle.name)
                handle.write(updated)
            temporary.replace(output)
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink()
    return result


if __name__ == '__main__':
    try:
        print(json.dumps(update()))
    except Exception:
        print('ERROR: No valid public catalogue; no playlist was replaced.', file=sys.stderr)
        sys.exit(1)
