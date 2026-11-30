#!/usr/bin/env python3
"""Select and record engineering recall topics; Python standard library only."""
import argparse
import csv
import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
RELEVANCE = {'high': 0, 'medium': 1, 'low': 2}
DEPTHS = (1, 2, 3, 4)


def catalogue(root=ROOT):
    with (root / 'topics.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    with (root / 'domains.csv').open(encoding='utf-8', newline='') as f:
        domains = {r['domain']: r for r in csv.DictReader(f)}
    topics = {r['id']: r for r in rows}
    if len(topics) != len(rows) or not topics:
        raise ValueError('Duplicate or empty topic catalogue')
    for key, row in topics.items():
        try:
            row['depth'] = int(row['depth'])
            row['prerequisites'] = row['prerequisites'].split(';') if row['prerequisites'] else []
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f'Invalid depth/prerequisites: {key}') from exc
        if (row['domain'] not in domains or row['priority'] not in ('core', 'extension')
                or not re.fullmatch(re.escape(row['domain']) + r'-\d{2,}', key)
                or not row['topic'].strip() or not row['cold_question'].strip()
                or row['depth'] not in DEPTHS or row.get('interview_relevance') not in RELEVANCE
                or (row['depth'] == 4 and row['priority'] != 'extension')
                or (row['depth'] == 1 and row['priority'] != 'core')
                or bool(row['prerequisites']) != (row['depth'] > 1)
                or len(set(row['prerequisites'])) != len(row['prerequisites'])):
            raise ValueError(f'Invalid topic: {key}')
    for key, row in topics.items():
        for dep in row['prerequisites']:
            if (dep not in topics or topics[dep]['depth'] >= row['depth']
                    or (row['priority'] == 'core' and topics[dep]['priority'] != 'core')):
                raise ValueError(f'Invalid prerequisite: {key} -> {dep}')
    for domain in domains:
        if not any(r['domain'] == domain and r['depth'] == 1 and r['priority'] == 'core' for r in rows):
            raise ValueError(f'Domain without core foundation: {domain}')
    return topics, domains


def read_events(path, topics, today):
    result = []
    if not path.exists():
        return result
    for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        try:
            event = json.loads(line)
            if event['topic'] not in topics or type(event['score']) is not int or not 0 <= event['score'] <= 3:
                raise ValueError('unknown topic or score')
            confidence = event.get('confidence')
            if confidence is not None and (type(confidence) is not int or not 1 <= confidence <= 5):
                raise ValueError('invalid confidence')
            day = date.fromisoformat(event['at'])
            if day > today or (result and day < date.fromisoformat(result[-1]['at'])):
                raise ValueError('future or out-of-order date')
            result.append(event)
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f'{path}:{number}: {exc}') from exc
    return result


def fold(events):
    """One latest assessment per topic, derived from append-only cold attempts."""
    state = {}
    for event in events:
        topic, score, at = event['topic'], event['score'], date.fromisoformat(event['at'])
        old = state.get(topic)
        # Same-day repetitions never grow the successful recall streak.
        streak = (old['streak'] if old else 0)
        if score == 3:
            if not old or at > old['at']:
                streak += 1
            interval = (21, 45, 90)[min(max(streak - 1, 0), 2)]
        else:
            streak = 0
            interval = (1, 3, 7)[score]
        if event.get('confidence') is not None and event['confidence'] <= 2:
            interval = min(interval, 7)
        state[topic] = {'at': at, 'score': score, 'streak': streak,
                        'due': at + timedelta(days=interval), 'confidence': event.get('confidence')}
    return state


def strong(assessment):
    """Independent competence with no explicit low confidence; absent confidence is neutral."""
    return bool(assessment and assessment['score'] == 3
                and (assessment.get('confidence') is None or assessment['confidence'] >= 3))


def layer_ready(rows, state):
    """Every lower core topic assessed, none below 2, at least 80% strong.

    Use integer arithmetic for the threshold; empty groups impose no gate.
    """
    return (all(r['id'] in state and state[r['id']]['score'] >= 2 for r in rows)
            and 5 * sum(strong(state.get(r['id'])) for r in rows) >= 4 * len(rows))


def unlocked(row, topics, state):
    """Global breadth + local depth + direct prerequisite gates. No speculative unlocks."""
    if row['depth'] == 1:
        return True
    for depth in range(1, row['depth']):
        lower = [r for r in topics.values() if r['depth'] == depth and r['priority'] == 'core']
        if not layer_ready(lower, state):
            return False
        if not layer_ready([r for r in lower if r['domain'] == row['domain']], state):
            return False
    # Follow the full prerequisite chain, including earlier manually studied topics.
    def prerequisite_ready(key):
        return strong(state.get(key)) and all(prerequisite_ready(dep) for dep in topics[key]['prerequisites'])
    return all(prerequisite_ready(dep) for dep in row['prerequisites'])


def choose(topics, state, today, count=3, include_extension=False, domain=None):
    eligible = [r for r in topics.values() if (include_extension or r['priority'] == 'core')
                and (domain is None or r['domain'] == domain)]
    # Due reviews and unseen topics are separate candidates; both must respect
    # mastery gates. Manual study remains possible through explicit topic choice.
    due = [r for r in eligible if r['id'] in state and state[r['id']]['due'] <= today]
    fresh = [r for r in eligible if r['id'] not in state and unlocked(r, topics, state)]
    # Do not let a due deeper review bypass a closed lower mastery gate, even if
    # the topic was manually studied. A due prerequisite remains a review candidate.
    due = [r for r in due if unlocked(r, topics, state)]
    if not due and not fresh:
        return []
    depth = min(r['depth'] for r in due + fresh)
    due = sorted((r for r in due if r['depth'] == depth), key=lambda r: (
        not (r['priority'] == 'core'), state[r['id']]['score'],
        not strong(state[r['id']]), state[r['id']]['due'],
        RELEVANCE[r['interview_relevance']], r['id']))
    fresh = [r for r in fresh if r['depth'] == depth]
    # Rotate within the selected depth only. Deeper/manual attempts do not distort
    # foundation breadth. Planned selections affect rotation, never mastery.
    seen_per_domain = Counter(topics[k]['domain'] for k in state if topics[k]['depth'] == depth)
    domain_order = {d: i for i, d in enumerate(('TXN', 'RES', 'MSG', 'DAT', 'SEC', 'FE', 'API', 'RUN', 'WF', 'INF', 'OBS', 'CACHE', 'ARC', 'DEL', 'APP', 'AI', 'PRO'))}
    result = []
    for i in range(count):
        if fresh and (not due or i % 3 == 2):
            row = min(fresh, key=lambda r: (r['priority'] != 'core', seen_per_domain[r['domain']],
                      RELEVANCE[r['interview_relevance']], domain_order.get(r['domain'], 99), r['id']))
            fresh.remove(row)
            seen_per_domain[row['domain']] += 1
        elif due:
            row = due.pop(0)
        else:
            break
        result.append(row)
    return result


def packet(row, domains, state):
    s = state.get(row['id'])
    return {**row, 'previous_score': s['score'] if s else None,
            'previous_confidence': s.get('confidence') if s else None,
            'due': s['due'].isoformat() if s else None,
            'offscreen_routes': domains[row['domain']]['offscreen_routes'].split(';')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--student', default='dskul')
    parser.add_argument('--ledger', type=Path, help='Explicit alternative local/private ledger path')
    sub = parser.add_subparsers(dest='command', required=True)
    nxt = sub.add_parser('next'); nxt.add_argument('--count', type=int, default=3)
    nxt.add_argument('--extension', action='store_true'); nxt.add_argument('--domain')
    rec = sub.add_parser('record'); rec.add_argument('topic'); rec.add_argument('score', type=int, choices=range(4))
    rec.add_argument('--confidence', type=int, choices=range(1, 6))
    rec.add_argument('--at', type=date.fromisoformat)
    sub.add_parser('status'); sub.add_parser('validate')
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_-]+', args.student):
        parser.error('Invalid student identifier')
    path = args.ledger or ROOT.parent / 'students' / args.student / 'recall.local.jsonl'
    today = date.today()
    try:
        topics, domains = catalogue()
        if args.command == 'validate':
            print(f'{len(topics)} topics, {len(domains)} domains; catalogue valid')
            return
        events = read_events(path, topics, today)
        state = fold(events)
        if args.command == 'next':
            if not 1 <= args.count <= 20 or (args.domain and args.domain not in domains):
                raise ValueError('count must be 1–20 and domain must exist')
            selected = choose(topics, state, today, args.count, args.extension, args.domain)
            print(json.dumps([packet(row, domains, state) for row in selected], indent=2, ensure_ascii=False))
            if not selected:
                print('No eligible topics in scope today; lower layers/prerequisites may still be locked or all eligible topics are cooling down. Use status or an explicit manual session.', file=sys.stderr)
        elif args.command == 'record':
            if args.topic not in topics:
                raise ValueError('Unknown topic')
            at = args.at or today
            if at > today or (events and at < date.fromisoformat(events[-1]['at'])):
                raise ValueError('Date must be today or an ordered past day')
            event = {'at': at.isoformat(), 'topic': args.topic, 'score': args.score}
            if args.confidence is not None:
                event['confidence'] = args.confidence
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('a', encoding='utf-8') as f:
                f.write(json.dumps(event, separators=(',', ':')) + '\n')
            updated = fold(events + [event])[args.topic]
            print(f"Recorded {args.topic}; next recall {updated['due'].isoformat()}")
        else:
            print('Core layers: assessed / total | strong / total | global gate for next layer')
            for depth in DEPTHS:
                rows = [r for r in topics.values() if r['depth'] == depth and r['priority'] == 'core']
                if rows:
                    unseen = sum(r['id'] not in state for r in rows)
                    weak = sum(r['id'] in state and state[r['id']]['score'] < 2 for r in rows)
                    due = sum(r['id'] in state and state[r['id']]['due'] <= today for r in rows)
                    print(f"L{depth}: {len(rows)-unseen}/{len(rows)} assessed | {sum(strong(state.get(r['id'])) for r in rows)}/{len(rows)} strong | {weak} weak | {due} due | {'ready' if layer_ready(rows, state) else 'not ready'}")
            print('Domain depth profile (core strong/total; extension strong/total in parentheses)')
            for d, meta in domains.items():
                cells = []
                for depth in DEPTHS:
                    groups = [[r for r in topics.values() if r['domain'] == d and r['depth'] == depth and r['priority'] == priority] for priority in ('core', 'extension')]
                    cells.append('L' + str(depth) + ': ' + ' '.join((f'{sum(strong(state.get(r["id"])) for r in rows)}/{len(rows)}' if i == 0 else f'({sum(strong(state.get(r["id"])) for r in rows)}/{len(rows)})') for i, rows in enumerate(groups)))
                print(f"{d:5} {' | '.join(cells)} | {meta['title']}")
            print(f'Ledger: {path} (local by default)')
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
