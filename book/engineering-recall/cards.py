#!/usr/bin/env python3
"""Index Engineering Recall reference images and track discovery separately from assessment."""
import argparse
import csv
from datetime import date
from pathlib import Path, PurePosixPath
import re
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
ER = Path('book/engineering-recall')
ASSETS = Path('study pics')
FIELDS = ['path', 'kind', 'topic_id', 'domain', 'part', 'parts', 'legacy_name', 'note']
DISCOVERY_FIELDS = ['at', 'topic_id']
KINDS = {'card', 'overview', 'draft', 'superseded'}


def read_csv(path, fields=None):
    with path.open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        if fields is not None and reader.fieldnames != fields:
            raise ValueError(f'Unexpected CSV header: {path}')
        rows = list(reader)
    if any(None in r or any(v is None for v in r.values()) for r in rows):
        raise ValueError(f'Malformed CSV row: {path}')
    return rows


def load(root=ROOT, student='dskul'):
    if not re.fullmatch(r'[A-Za-z0-9_-]+', student):
        raise ValueError('Invalid student identifier')
    topics = {r['id']: r for r in read_csv(root / ER / 'topics.csv')}
    domains = {r['domain']: r['title'] for r in read_csv(root / ER / 'domains.csv')}
    assets = read_csv(root / ER / 'cards.csv', FIELDS)
    events = read_csv(root / 'book/students' / student / 'discovery.csv', DISCOVERY_FIELDS)
    validate(root, topics, domains, assets, events)
    return topics, domains, assets, events


def validate(root, topics, domains, assets, events):
    paths, groups = set(), {}
    for r in assets:
        path = PurePosixPath(r['path'])
        kind, topic, domain = r['kind'], r['topic_id'], r['domain']
        if (path.is_absolute() or '..' in path.parts or path.as_posix() != r['path']
                or path.parent != PurePosixPath(ASSETS.as_posix()) or path.suffix.lower() != '.png'):
            raise ValueError(f'Invalid image path: {path}')
        if r['path'] in paths or not (root / path).is_file() or (root / path).is_symlink():
            raise ValueError(f'Duplicate, missing or symlinked image: {path}')
        paths.add(r['path'])
        if kind not in KINDS or domain not in domains:
            raise ValueError(f'Invalid kind/domain: {path}')
        if kind == 'overview':
            if topic or r['part'] or r['parts']:
                raise ValueError(f'Overview is not a competency or numbered part: {path}')
        else:
            if topic not in topics or topics[topic]['domain'] != domain:
                raise ValueError(f'Unknown or mismatched topic: {path}')
        if r['legacy_name'] not in ('yes', 'no'):
            raise ValueError(f'Invalid legacy_name: {path}')
        if (r['legacy_name'] == 'yes' or kind != 'card') and not r['note'].strip():
            raise ValueError(f'Exception requires explanation: {path}')
        if kind == 'card':
            try:
                part, total = int(r['part']), int(r['parts'])
            except ValueError as exc:
                raise ValueError(f'Invalid part numbers: {path}') from exc
            if not 1 <= part <= total:
                raise ValueError(f'Invalid part numbers: {path}')
            expected = f'{topic}.png' if total == 1 else f'{topic}-p{part:02d}.png'
            if path.name != expected and r['legacy_name'] != 'yes':
                raise ValueError(f'Expected {expected}: {path}')
            groups.setdefault(topic, []).append((part, total))
        elif r['part'] or r['parts']:
            raise ValueError(f'Only current competency cards have part numbers: {path}')
        if kind == 'overview' and path.name != f'{domain}-OVERVIEW.png' and r['legacy_name'] != 'yes':
            raise ValueError(f'Unexpected overview filename: {path}')
    for topic, parts in groups.items():
        totals = {total for _, total in parts}
        if len(totals) != 1 or sorted(part for part, _ in parts) != list(range(1, next(iter(totals)) + 1)):
            raise ValueError(f'Missing, duplicate or inconsistent parts: {topic}')
    actual = {p.relative_to(root).as_posix() for p in (root / ASSETS).rglob('*')
              if p.is_file() and p.suffix.lower() == '.png'}
    if actual != paths:
        raise ValueError(f'Unindexed PNGs: {sorted(actual - paths)}; missing: {sorted(paths - actual)}')
    seen, previous = set(), None
    for e in events:
        day = date.fromisoformat(e['at'])
        topic = e['topic_id']
        if topic not in topics or topic in seen or day > date.today() or (previous and day < previous):
            raise ValueError(f'Invalid discovery event: {e}')
        seen.add(topic)
        previous = day


def link(row, prefix):
    label = ('Part ' + row['part'] + '/' + row['parts']) if row['kind'] == 'card' and row['parts'] != '1' else 'Image'
    return f'[{label}]({prefix}{quote(row["path"], safe="/")})'


def cell(value):
    return value.replace('|', r'\|').replace('\n', ' ')


def render_index(topics, domains, assets):
    lines = ['# Engineering Recall | Visual reference index', '',
             '> Generated by `cards.py render`. Edit `cards.csv`, not this index.', '',
             'Canonical IDs and depth come from [topics.csv](topics.csv). These are reference materials, not assessment results.', '',
             'Legacy filenames are mapped explicitly; draft, superseded and overview images do not count as current competency cards.', '',
             '## Coverage by depth', '', '| Depth | Topics with current cards | Catalogue topics |', '| --- | ---: | ---: |']
    current = {}
    for r in assets:
        if r['kind'] == 'card':
            current.setdefault(r['topic_id'], []).append(r)
    for depth in range(1, 5):
        rows = [r for r in topics.values() if int(r['depth']) == depth]
        lines.append(f'| L{depth} | {sum(r["id"] in current for r in rows)} | {len(rows)} |')
    for depth in range(1, 5):
        lines += ['', f'## L{depth}', '', '| Topic | Competency | Priority | Reference cards |', '| --- | --- | --- | --- |']
        for r in topics.values():
            if int(r['depth']) != depth:
                continue
            refs = current.get(r['id'], [])
            links = ' · '.join(link(a, '../../') for a in sorted(refs, key=lambda a: int(a['part']))) or 'Not yet indexed'
            lines.append(f'| {r["id"]} | {cell(r["topic"])} | {r["priority"]} | {links} |')
    lines += ['', '## Supplemental and historical images', '', '| Image | Kind | Related topic/domain | Note |', '| --- | --- | --- | --- |']
    for r in assets:
        if r['kind'] != 'card':
            lines.append(f'| [{cell(Path(r["path"]).name)}](../../{quote(r["path"], safe="/")}) | {r["kind"]} | {r["topic_id"] or r["domain"]} | {cell(r["note"])} |')
    lines += ['', '## Legacy filename and content notes', '', '| Image | Canonical topic | Note |', '| --- | --- | --- |']
    for r in assets:
        if r['kind'] == 'card' and r['note']:
            lines.append(f'| [{cell(Path(r["path"]).name)}](../../{quote(r["path"], safe="/")}) | {r["topic_id"]} | {cell(r["note"])} |')
    return '\n'.join(lines) + '\n'


def render_discovery(topics, domains, assets, events):
    seen = {e['topic_id'] for e in events}
    cards = {r['topic_id'] for r in assets if r['kind'] == 'card'}
    lines = ['# Engineering Recall | Discovery progress', '',
             '> Generated by `cards.py render`. Source: `discovery.csv`. No cold scores, mastery claims or recall unlocks.', '',
             'Reference materials: [visual index](../../engineering-recall/CARDS.md). Next session: [discovery plan](discovery-plan.md).', '',
             '| Depth | Explored | Current reference available (explored) | Total |', '| --- | ---: | ---: | ---: |']
    for depth in range(1, 5):
        ids = {k for k, r in topics.items() if int(r['depth']) == depth}
        lines.append(f'| L{depth} | {len(ids & seen)} | {len(ids & seen & cards)} | {len(ids)} |')
    lines += ['', f'Domains explored: {len({topics[k]["domain"] for k in seen})}/{len(domains)}.', '',
              '## First-pass discovery history', '', '| # | Date | Topic | Competency |', '| ---: | --- | --- | --- |']
    for i, e in enumerate(events, 1):
        k = e['topic_id']
        lines.append(f'| {i} | {e["at"]} | {k} | {cell(topics[k]["topic"])} |')
    lines += ['', '## Remaining L1 competencies', '']
    for d, name in domains.items():
        ids = [k for k, r in topics.items() if r['domain'] == d and int(r['depth']) == 1]
        remaining = [k for k in ids if k not in seen]
        lines += [f'### {d} · {name} ({len(ids)-len(remaining)}/{len(ids)} explored)', '']
        lines += [f'- `{k}` — {topics[k]["topic"]}' for k in remaining] or ['All L1 topics explored.']
        lines.append('')
    return '\n'.join(lines).rstrip() + '\n'


def outputs(root, student, data):
    topics, domains, assets, events = data
    return {root / ER / 'CARDS.md': render_index(topics, domains, assets),
            root / 'book/students' / student / 'discovery.md': render_discovery(topics, domains, assets, events)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--student', default='dskul')
    parser.add_argument('command', choices=['validate', 'render', 'status'])
    args = parser.parse_args()
    try:
        data = load(ROOT, args.student)
        topics, domains, assets, events = data
        if args.command == 'render':
            for path, content in outputs(ROOT, args.student, data).items():
                path.write_text(content, encoding='utf-8')
        elif args.command == 'validate':
            for path, content in outputs(ROOT, args.student, data).items():
                if not path.is_file() or path.read_text(encoding='utf-8') != content:
                    raise ValueError(f'Stale generated index: {path}; run cards.py render')
        else:
            for depth in range(1, 5):
                ids = {k for k, r in topics.items() if int(r['depth']) == depth}
                seen = {e['topic_id'] for e in events}
                print(f'L{depth}: {len(ids & seen)}/{len(ids)} explored; {len(ids - seen)} remaining')
        print(f'{len(assets)} images indexed; {len(events)} distinct topics explored; no recall scores changed')
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
