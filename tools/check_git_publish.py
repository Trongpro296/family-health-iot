"""Read-only check of publishable working-tree or staged files; never print secrets."""
import argparse
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, check=True).stdout


def contents(paths, staged):
    if not staged:
        for name in paths:
            path = ROOT / name
            if path.is_file():
                yield name, path.read_bytes()
        return
    # Read the index once, then reuse one Git process for all staged blobs.
    objects = {}
    for entry in git('ls-files', '--stage', '-z').split(b'\0'):
        if entry:
            metadata, name = entry.split(b'\t', 1)
            _, oid, stage = metadata.split()
            if stage == b'0':
                objects[name.decode('utf-8')] = oid
    process = subprocess.Popen(['git', 'cat-file', '--batch'], cwd=ROOT,
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL)
    try:
        for name in paths:
            process.stdin.write(objects[name] + b'\n')
            process.stdin.flush()
            header = process.stdout.readline().split()
            if len(header) != 3 or header[1] != b'blob':
                raise RuntimeError('Cannot read staged file: ' + name)
            size = int(header[2])
            data = process.stdout.read(size)
            if len(data) != size or process.stdout.read(1) != b'\n':
                raise RuntimeError('Incomplete staged file: ' + name)
            yield name, data
    finally:
        process.stdin.close()
        process.stdout.close()
        if process.poll() is None:
            process.terminate()
        process.wait()


def check(staged=False):
    print('Reading Git file list...', flush=True)
    names = git('diff', '--cached', '--name-only', '--diff-filter=ACMR', '-z') if staged else git(
        'ls-files', '--cached', '--others', '--exclude-standard', '-z')
    paths = sorted(set(p.decode('utf-8') for p in names.split(b'\0') if p))
    print(f'Checking {len(paths)} files ({"staged" if staged else "working tree"})...', flush=True)
    secrets = set()
    for env in (ROOT / 'health_portal/.env', ROOT / 'iot_lab/.env'):
        if not env.exists():
            continue
        for line in env.read_text(encoding='utf-8-sig').splitlines():
            key, sep, value = line.partition('=')
            value = value.strip().strip('\"\x27')
            if sep and re.search(r'TOKEN|PASSWORD|SECRET|URI', key, re.I) and len(value) >= 8:
                secrets.add(value.encode())
    problems = []
    checked = 0
    for number, (name, data) in enumerate(contents(paths, staged), 1):
        if number % 100 == 0:
            print(f'Progress: {number}/{len(paths)}', flush=True)
        path = ROOT / name
        if (path.name.startswith('.env') and path.name != '.env.example') or name in (
            'firmware/HealthRawDirect/MqttCloud.h', 'firmware/HealthRawDirect/WiFiConfig.h'
        ) or re.search(r'\.(?:sqlite3?|db)(?:-|$)', name) or name.startswith('iot_lab/data/'):
            problems.append(('private file', name))
            continue
        checked += 1
        if len(data) >= 100 * 1024 * 1024:
            problems.append(('GitHub file size limit', name))
        if any(secret in data for secret in secrets):
            problems.append(('local credential value', name))
        if re.search(rb'\b[0-9]{8,12}:[A-Za-z0-9_-]{30,}\b', data):
            problems.append(('possible Telegram token', name))
        if re.search(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----', data):
            problems.append(('private key', name))
    for reason, name in problems:
        print(f'BLOCKED: {reason}: {name}')
    print(f'{"FAIL" if problems else "PASS"}: {checked} files checked ({"staged" if staged else "working tree"})')
    return bool(problems)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--staged', action='store_true')
    sys.exit(check(parser.parse_args().staged))
