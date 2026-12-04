"""Allowlisted legacy/React static serving, independent of API/auth and database."""
import hashlib
import json
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
MIME = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
        '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml', '.ttf': 'font/ttf',
        '.woff': 'font/woff', '.woff2': 'font/woff2', '.png': 'image/png',
        '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.ico': 'image/x-icon'}
HASHED = re.compile(r'assets/[A-Za-z0-9_.-]+-[A-Za-z0-9_-]{8,}\.(?:js|css|svg|ttf|woff2?|png|jpe?g|webp|ico)')
PAT = r'pat_[0-9a-f]{32}'
ASM = r'asm_[0-9a-f]{32}'
RES = r'res_[0-9a-f]{64}'
UI = re.compile(r'(?:/|/index\.html|/(?:login|overview|members|tracking|history|devices|reminders|help|privacy|components)/?'
                r'|/members/' + PAT + r'/(?:tracking(?:/' + ASM + r')?|history(?:/' + RES + r')?|reminders)/?)')


class BuildError(ValueError):
    pass


class IndexCheck(HTMLParser):
    def __init__(self, assets):
        super().__init__()
        self.assets = assets
        self.modules = 0

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if any(key.lower().startswith('on') or key.lower() == 'style' for key in attrs):
            raise BuildError('inline_html_not_allowed')
        if tag == 'style' or (tag == 'script' and not attrs.get('src')):
            raise BuildError('inline_html_not_allowed')
        for attr in ('src', 'href'):
            if attr not in attrs:
                continue
            ref = attrs[attr]
            if not isinstance(ref, str) or not ref.startswith('/') or ref[1:] not in self.assets:
                raise BuildError('index_asset_not_in_manifest')
        if tag == 'script':
            self.modules += 1


@dataclass(frozen=True)
class StaticResponse:
    body: bytes
    content_type: str
    cache_control: str
    etag: str


def safe_path(raw_path):
    try:
        path = unquote(raw_path, errors='strict')
    except (UnicodeError, ValueError):
        return None
    if not path.startswith('/') or any(ch in path for ch in ('\\', '\x00', '%', ':')):
        return None
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in path) or any(part in ('.', '..') for part in path.split('/')):
        return None
    return path


class StaticFrontend:
    def __init__(self, mode='legacy', dist_dir=None):
        if mode not in ('legacy', 'react'):
            raise BuildError('invalid_frontend')
        self.mode = mode
        self.root = (Path(dist_dir) if mode == 'react' and dist_dir else ROOT / ('frontend/dist' if mode == 'react' else 'public')).resolve()
        self.files = {'index.html', 'app.js', 'style.css', 'mark.svg'} if mode == 'legacy' else {'index.html', 'mark.svg'}
        self.hashes = {}
        if mode == 'react':
            try:
                manifest_path = self.root / '.vite/manifest.json'
                if not manifest_path.resolve().is_relative_to(self.root):
                    raise BuildError('manifest_outside_dist')
                self.manifest_bytes = manifest_path.read_bytes()
                manifest = json.loads(self.manifest_bytes)
                if not isinstance(manifest, dict) or not manifest.get('index.html', {}).get('isEntry'):
                    raise BuildError('missing_entry_manifest')
                for row in manifest.values():
                    if not isinstance(row, dict):
                        raise BuildError('invalid_manifest')
                    paths = [row['file']] + row.get('css', []) + row.get('assets', [])
                    for relative in paths:
                        if not isinstance(relative, str) or not HASHED.fullmatch(relative):
                            raise BuildError('unsafe_manifest_asset')
                        self.files.add(relative)
                for relative in sorted(self.files):
                    file = self._file(relative)
                    if not file:
                        raise BuildError('missing_build_asset')
                    self.hashes[relative] = hashlib.sha256(file.read_bytes()).hexdigest()
                index = (self.root / 'index.html').read_text(encoding='utf-8')
                check = IndexCheck(self.files)
                check.feed(index)
                if not check.modules:
                    raise BuildError('missing_module_script')
            except (OSError, UnicodeError, KeyError, TypeError, ValueError) as exc:
                raise BuildError(str(exc) if isinstance(exc, BuildError) else 'invalid_react_build') from None
        fingerprint = json.dumps(self.hashes, sort_keys=True).encode()
        self.build_id = hashlib.sha256(fingerprint).hexdigest()[:16] if mode == 'react' else 'legacy-family'

    def _file(self, relative):
        try:
            file = (self.root / relative).resolve()
            return file if file.is_relative_to(self.root) and file.is_file() else None
        except (OSError, ValueError):
            return None

    def get(self, raw_path):
        path = safe_path(raw_path)
        if path is None:
            return None
        if self.mode == 'react' and UI.fullmatch(path):
            relative = 'index.html'
        elif path == '/' and self.mode == 'legacy':
            relative = 'index.html'
        else:
            relative = path[1:]
        if relative not in self.files:
            return None
        file = self._file(relative)
        if not file:
            return None
        try:
            body = file.read_bytes()
        except OSError:
            return None
        digest = hashlib.sha256(body).hexdigest()
        if self.mode == 'react' and digest != self.hashes[relative]:
            return None  # Refuse mixed/replaced build files; restart on a complete release.
        return StaticResponse(body, MIME[file.suffix.lower()],
            'public, max-age=31536000, immutable' if HASHED.fullmatch(relative) else 'no-store', '"' + digest + '"')


def freeze_release(dist_dir=None, releases_dir=None):
    build = StaticFrontend('react', dist_dir)
    parent = Path(releases_dir or ROOT / 'frontend/releases').resolve()
    if releases_dir is None and not parent.is_relative_to(ROOT):
        raise BuildError('release_directory_outside_portal')
    parent.mkdir(parents=True, exist_ok=True)
    target = parent / build.build_id
    if not target.resolve().is_relative_to(parent):
        raise BuildError('unsafe_release_path')
    if (target / '.vite/manifest.json').exists():
        if StaticFrontend('react', target).build_id != build.build_id:
            raise BuildError('release_existing_mismatch')
        return target
    target.mkdir(exist_ok=True)
    # Publish the manifest last. A partial copy cannot pass StaticFrontend startup.
    # Avoid renaming watched directories, which Windows may keep locked.
    for relative in [*sorted(build.files), '.vite/manifest.json']:
        destination = target / relative
        if not destination.resolve().is_relative_to(target):
            raise BuildError('release_asset_outside_target')
        payload = build.manifest_bytes if relative == '.vite/manifest.json' else (build.root / relative).read_bytes()
        if relative in build.hashes and hashlib.sha256(payload).hexdigest() != build.hashes[relative]:
            raise BuildError('source_changed_during_copy')
        destination.parent.mkdir(parents=True, exist_ok=True)
        try:
            with destination.open('xb') as stream:
                stream.write(payload)
        except FileExistsError:
            if destination.read_bytes() != payload:
                raise BuildError('release_partial_mismatch') from None
    if StaticFrontend('react', target).build_id != build.build_id:
        raise BuildError('release_existing_mismatch')
    return target
