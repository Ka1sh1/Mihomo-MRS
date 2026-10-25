#!/usr/bin/env python3
"""Validate classical payloads with Mihomo before publishing exact source bytes."""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--core', default='mihomo')
    parser.add_argument('--publish', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    sources = sorted((root / 'rules').glob('*.yaml'))
    assert sources, 'No rule sources'
    with tempfile.TemporaryDirectory(prefix='mihomo-classical-') as directory:
        for source in sources:
            data = yaml.safe_load(source.read_text())
            assert isinstance(data, dict) and set(data) == {'payload'}, source.name
            payload = data['payload']
            assert isinstance(payload, list) and payload, source.name
            assert all(isinstance(rule, str) and rule.strip() for rule in payload), source.name
            config = Path(directory) / 'config.yaml'
            config.write_text(yaml.safe_dump({
                'mixed-port': 0, 'allow-lan': False, 'dns': {'enable': False},
                'rules': [attach_policy(rule) for rule in payload] + ['MATCH,DIRECT'],
            }))
            result = subprocess.run(
                [args.core, '-t', '-d', directory, '-f', str(config)],
                capture_output=True, text=True, timeout=30,
            )
            assert result.returncode == 0, source.name + '\n' + result.stdout + result.stderr
            print(f'PASS {source.name}: {len(payload)} classical rules')
    if args.publish:
        (root / 'publish').mkdir(exist_ok=True)
        for source in sources:
            shutil.copyfile(source, root / 'publish' / source.name)


def attach_policy(rule):
    parts = rule.split(',')
    flags = []
    while parts[-1] in {'no-resolve', 'no-track'}:
        flags.insert(0, parts.pop())
    return ','.join(parts + ['DIRECT'] + flags)


if __name__ == '__main__':
    main()
