#!/usr/bin/env python3
"""Generate a reviewable Desktop dependency notice from an installed npm tree.

This is a candidate notice, not license-compliance approval: verify bundled
assets, native libraries, license obligations and every target platform separately.
"""
import argparse
import hashlib
import json
import os
import posixpath
import re
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile

PROMPT_LICENSE_PATH = Path('assets/splash/fonts/OFL.txt')
ELECTRON_NOTICE_FILES = {
    'LICENSE.electron.txt': 'Electron',
    'LICENSES.chromium.html': 'Chromium and bundled components',
}
FONT_SUFFIXES = {'.ttf', '.ttc', '.otf', '.otc', '.woff', '.woff2', '.eot'}
COPYLEFT = re.compile(r'\b(?:A?GPL|LGPL|GFDL|MPL|EPL|EUPL|CDDL|CPL|OSL|RPL)-')
SHA256 = re.compile(r'[a-f0-9]{64}')
EMOJIBASE_PATH = Path('dist/emojibase')
EMOJIBASE_FILES = {Path(name) for name in (
    'en/data.json', 'en/messages.json', 'en/shortcodes/emojibase.json',
)}
RENDERER_MANIFEST_PATH = Path('dist/renderer-manifest.json')
RENDERER_NPM_INVENTORY_PATH = Path('dist/renderer-npm-inventory.json')
RENDERER_ASSETS_PATH = Path('dist/assets')
PUBLIC_ASSETS_PATH = Path('public')
RENDERER_ENTRY_PAGES = ('index.html', 'mermaid-render.html')
RENDERER_SCRIPT_SUFFIXES = {'.js', '.mjs', '.cjs'}
RENDERER_ASSET_TYPES = {
    'stylesheets': ('.css', 'stylesheet'),
    'entry_pages': ('.html', 'entry-page'),
    'assets': (None, 'asset'),
}
RENDERER_SEPARATE_SUFFIXES = RENDERER_SCRIPT_SUFFIXES | {'.css', '.html'}
ELECTRON_NPM_INVENTORY_PATH = Path('dist/electron-npm-inventory.json')
ELECTRON_BUNDLES = ('electron-main.mjs', 'electron-preload.js', 'preview-guest-preload.js')
STAGED_NPM_PATH = Path('dist/node_modules')
STAGED_NATIVE_PATH = Path('dist/native')
UNPACKED_NATIVE_PATH = Path('resources/app.asar.unpacked') / STAGED_NATIVE_PATH
STAGED_TREES = {
    STAGED_NPM_PATH: ('staged-npm', STAGED_NPM_PATH),
    STAGED_NATIVE_PATH: ('staged-native', STAGED_NATIVE_PATH),
    UNPACKED_NATIVE_PATH: ('unpacked-native', STAGED_NATIVE_PATH),
}
PACKAGER_METADATA_FIELDS = {
    'ava', 'bugs', 'build', 'bundleDependencies', 'contributors', 'dist', 'eslintConfig',
    'gitHead', 'jspm', 'keywords', 'nyc', 'scripts', 'tags', 'xo',
}
# Reviewed overrides may only name these permissive SPDX ids.
DECLARED_LICENSE_OVERRIDES = {'MIT', 'ISC', 'BSD-2-Clause', 'BSD-3-Clause', 'Apache-2.0', '0BSD'}


def workspace_digest(package):
    """Fingerprint a bounded, self-contained workspace tree for explicit review."""
    digest = hashlib.sha256(b'commroom-workspace-v1\0')
    total = 0
    entries = sorted(package.rglob('*'), key=lambda item: item.relative_to(package).as_posix())
    if len(entries) > 10000:
        raise ValueError('Workspace has too many entries')
    for path in entries:
        if path.is_symlink():
            raise ValueError('Workspace symlink is not allowed')
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError('Workspace must contain regular files')
        size = path.stat().st_size
        total += size
        if size > 8 * 1024 * 1024 or total > 64 * 1024 * 1024:
            raise ValueError('Workspace is too large')
        name = path.relative_to(package).as_posix().encode('utf-8')
        content = path.read_bytes()
        if len(content) != size:
            raise ValueError('Workspace file changed during fingerprinting')
        digest.update(len(name).to_bytes(8, 'big'))
        digest.update(name)
        digest.update(size.to_bytes(8, 'big'))
        digest.update(content)
    return digest.hexdigest()


def load_supplements(manifest):
    """Load reviewed texts bound to registry integrity or a workspace fingerprint."""
    base = manifest.resolve(strict=True).parent
    rows = json.loads(manifest.read_text(encoding='utf-8'))
    if not isinstance(rows, list):
        raise ValueError('supplement manifest must be a list')
    result = {}
    for row in rows:
        name, version = (row[key] for key in ('name', 'version'))
        integrity = row.get('integrity')
        workspace_path = row.get('workspace_path')
        workspace_sha = row.get('workspace_sha256')
        digest, filename = row['sha256'], row['file']
        declared = row.get('declared_license')
        if declared is not None and (declared not in DECLARED_LICENSE_OVERRIDES or integrity is None):
            raise ValueError('invalid supplement declared_license')
        if not all(isinstance(value, str) and value for value in (name, version, filename)):
            raise ValueError('invalid supplement identity')
        if not isinstance(digest, str) or not re.fullmatch(r'[0-9a-f]{64}', digest):
            raise ValueError('invalid supplement digest')
        if integrity is not None:
            if not isinstance(integrity, str) or not integrity.startswith('sha512-') or workspace_path is not None or workspace_sha is not None:
                raise ValueError('invalid supplement integrity')
            binding = integrity
        else:
            if not isinstance(workspace_path, str) or not workspace_path or not isinstance(workspace_sha, str) or not re.fullmatch(r'[0-9a-f]{64}', workspace_sha):
                raise ValueError('invalid workspace supplement')
            parts = Path(workspace_path)
            if not parts.parts or parts.is_absolute() or any(part in ('.', '..', 'node_modules') for part in parts.parts) or parts.as_posix() != workspace_path:
                raise ValueError('invalid workspace path')
            binding = f'workspace:{workspace_path}:{workspace_sha}'
        candidate = Path(filename)
        if candidate.is_absolute() or '..' in candidate.parts:
            raise ValueError('supplement file must be inside manifest directory')
        path = (base / candidate).resolve(strict=True)
        if not path.is_relative_to(base) or not path.is_file():
            raise ValueError('supplement file must be inside manifest directory')
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError('supplement digest differs')
        key = (name, version, binding)
        if key in result:
            raise ValueError('duplicate supplement identity')
        result[key] = (candidate.name, content.decode('utf-8'), declared)
    return result


def declared_override(package, metadata, source, lock, supplements):
    """Reviewed SPDX id for a registry package that declares no license at all."""
    if 'license' in metadata or 'licenses' in metadata or source is None or not lock or not supplements:
        return None
    relative = package.relative_to(source).as_posix()
    locked = lock.get(relative, {})
    name, version = metadata.get('name'), metadata.get('version')
    if (locked.get('name', relative.rsplit('node_modules/', 1)[-1]) != name
            or locked.get('version') != version or not locked.get('integrity')):
        return None
    extra = supplements.get((name, version, locked['integrity']))
    return extra[2] if extra else None


def package_metadata(package):
    path = package / 'package.json'
    if path.is_symlink():
        raise ValueError('Package metadata symlink is not allowed')
    return json.loads(path.read_text(encoding='utf-8'))


def license_texts(package, metadata, source, lock, supplements):
    candidates = sorted(p for p in package.iterdir() if
                        re.match(r'^(license|licence|copying|notice)(?:$|[._-])', p.name, re.IGNORECASE))
    if any(p.is_symlink() for p in candidates):
        raise ValueError('Package license or notice symlink is not allowed')
    content = [(p.name, p.read_text(encoding='utf-8')) for p in candidates if p.is_file()]
    if any(re.match(r'^(license|licence|copying)(?:$|[._-])', name, re.IGNORECASE) and text.strip()
           for name, text in content):
        return content, True
    if source is not None and lock is not None and supplements:
        name, version = metadata['name'], metadata['version']
        relative = package.relative_to(source).as_posix()
        locked = lock.get(relative, {})
        if locked.get('version') == version:
            extra = supplements.get((name, version, locked.get('integrity')))
            if extra is None and not locked.get('integrity') and locked.get('name') == name:
                prefix = f'workspace:{relative}:'
                candidates = [key for key in supplements if key[:2] == (name, version) and key[2].startswith(prefix)]
                if candidates:
                    fingerprint = workspace_digest(package)
                    extra = supplements.get((name, version, prefix + fingerprint))
            if extra and extra[1].strip():
                return [*content, extra[:2]], True
    return content, False


def read_electron_notices(distribution, issues):
    texts = {}
    receipts = []
    for filename in ELECTRON_NOTICE_FILES:
        path = distribution / filename
        try:
            if path.is_symlink() or not path.is_file():
                raise ValueError('Runtime notice must be a regular file')
            data = path.read_bytes()
            text = data.decode('utf-8').rstrip()
            if not text:
                raise ValueError('Empty runtime notice')
        except (OSError, ValueError):
            issues.append({'kind': 'invalid-runtime-notice', 'path': filename})
            continue
        texts[filename] = text.replace('\r\n', '\n').replace('\r', '\n')
        receipts.append({'path': filename, 'sha256': hashlib.sha256(data).hexdigest()})
    return texts, receipts


def render_notices(packages, font, runtime_notices, source=None, lock=None, supplements=None,
                   asset_notices=(), font_notices=()):
    entries = []
    seen = set()
    missing = []
    for package in packages:
        metadata = package_metadata(package)
        name, version = metadata['name'], metadata['version']
        identity = f'{name}@{version}'
        declared_license = metadata.get('license')
        override = declared_override(package, metadata, source, lock, supplements)
        if override:
            declared_license = f'{override} (reviewed supplement override; package declares none)'
        if (not isinstance(declared_license, str) or not declared_license.strip()
                or declared_license.strip().upper() in {'UNKNOWN', 'UNLICENSED'}):
            raise ValueError(f'Unknown or unlicensed declaration: {identity}')
        content, has_license = license_texts(package, metadata, source, lock, supplements)
        if not has_license:
            missing.append(identity)
            continue
        signature = (identity, json.dumps(content, ensure_ascii=False))
        if signature in seen:
            continue
        seen.add(signature)
        sections = [f'## {identity}\n\nDeclared license: {declared_license}\n']
        for filename, text in content:
            sections.append(f'\n### {filename}\n\n{text.rstrip()}\n')
        entries.append((identity, ''.join(sections)))
    if missing:
        raise ValueError('Missing license or notice file: ' + ', '.join(sorted(set(missing))))
    parts = ['# Desktop third-party notices (candidate)\n\n'
             'Generated from the audited npm dependency tree. '
             'Additional bundled assets and platform-specific dependencies require review.\n']
    parts.extend(section for _, section in sorted(entries))
    parts.append(f'\n## Prompt font OFL\n\n{font.read_text(encoding="utf-8").rstrip()}\n')
    for filename, title in ELECTRON_NOTICE_FILES.items():
        parts.append(f'\n## {title}\n\n{runtime_notices[filename]}\n')
    for index, path in enumerate(asset_notices, start=1):
        text = path.read_text(encoding='utf-8').strip()
        if not text:
            raise ValueError('Empty additional asset notice')
        parts.append(f'\n## Additional bundled asset {index}\n\n{text}\n')
    for row, _, text in font_notices:
        parts.append(f'\n## {row["name"]} font\n\nDeclared license: {row["license"]}\n\n{text}\n')
    return '\n'.join(parts)


def packaged_npm_roots(app):
    def unreadable(error):
        raise error

    for directory, subdirectories, files in os.walk(app, onerror=unreadable):
        if 'node_modules' in subdirectories or 'node_modules' in files:
            yield Path(directory) / 'node_modules'


def packaged_npm_packages(directory):
    if directory.is_symlink():
        raise ValueError('Packaged npm directory symlink is not allowed')
    for entry in sorted(directory.iterdir()):
        if entry.name.startswith('.'):
            continue
        if entry.is_symlink() or not entry.is_dir():
            raise ValueError('Packaged npm entries must be package directories')
        if entry.name.startswith('@'):
            yield from packaged_npm_packages(entry)
            continue
        yield entry


def audit_emojibase(source, packaged_app, rows, issues):
    """Check files emitted directly by the Desktop Vite emojibase plugin."""
    directory = packaged_app / EMOJIBASE_PATH
    if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
        issues.append({'kind': 'asset-file-unexpected', 'path': EMOJIBASE_PATH.as_posix()})
        return None

    # The Vite config prefers Desktop's workspace install over the hoisted one.
    candidates = (source / 'apps/desktop/node_modules/emojibase-data',
                  source / 'node_modules/emojibase-data')
    origin = next((path.resolve() for path in candidates if path.is_dir()), None)
    row = next((row for row in rows if row['name'] == 'emojibase-data'
                and source / row['lock_path'] == origin), None)
    if row is None:
        if directory.exists():
            issues.append({'kind': 'asset-package-unmatched', 'path': EMOJIBASE_PATH.as_posix()})
        return None

    found = {path.relative_to(directory) for path in directory.rglob('*')
             if path.is_symlink() or not path.is_dir()}
    files = []
    for file in sorted(EMOJIBASE_FILES | found):
        path = (EMOJIBASE_PATH / file).as_posix()
        shipped, original = directory / file, origin / file
        if file not in EMOJIBASE_FILES:
            kind = 'asset-file-unexpected'
        elif file not in found:
            kind = 'asset-file-missing'
        elif (shipped.is_symlink() or not shipped.is_file() or not original.is_file()
              or original.resolve() != original):
            kind = 'asset-file-mismatch'
        else:
            data = original.read_bytes()
            if data and shipped.stat().st_size == len(data) and shipped.read_bytes() == data:
                files.append({'path': path, 'sha256': hashlib.sha256(data).hexdigest()})
                continue
            kind = 'asset-file-mismatch'
        issues.append({'kind': kind, 'path': path})

    return {**{key: row[key] for key in ('name', 'version', 'license', 'lock_path')}, 'files': files}


def file_sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(65536), b''):
            digest.update(chunk)
    return digest.hexdigest()


def packaged_hashes(packaged_app, directory, filenames):
    hashes = {}
    for filename in filenames:
        relative = directory / filename
        path = packaged_app / relative
        digest = None
        try:
            if path.is_file() and path.resolve() == path:
                digest = file_sha256(path)
        except (OSError, RuntimeError):
            pass  # A missing digest causes inventory verification to fail.
        hashes[relative.as_posix()] = digest
    return hashes


def bundle_relative_path(filename):
    if not isinstance(filename, str) or not filename.isprintable() or '\\' in filename or ':' in filename:
        raise ValueError
    path = PurePosixPath(filename)
    if path.is_absolute() or not path.parts or '..' in path.parts or path.as_posix() != filename:
        raise ValueError
    return path


def renderer_entry_outputs(entry, entries):
    """Validate Vite's manifest edges and return this entry's output filenames."""
    for field in ('imports', 'dynamicImports'):
        references = entry.get(field, [])
        if not isinstance(references, list) or any(
                not isinstance(reference, str) or reference not in entries for reference in references):
            raise ValueError

    outputs = [entry.get('file')]
    for field in ('css', 'assets'):
        filenames = entry.get(field, [])
        if not isinstance(filenames, list):
            raise ValueError
        outputs.extend(filenames)
    for filename in outputs:
        bundle_relative_path(filename)
    return outputs


def audit_renderer_manifest(source, packaged_app, known_paths, issues):
    """Verify Vite's packaged outputs and reconcile npm sources with the lockfile."""
    manifest = packaged_app / RENDERER_MANIFEST_PATH
    manifest_path = RENDERER_MANIFEST_PATH.as_posix()
    try:
        if manifest.is_symlink() or not manifest.is_file():
            raise ValueError
        data = manifest.read_bytes()
        entries = json.loads(data.decode('utf-8'))
        if (not isinstance(entries, dict)
                or not all(isinstance(entry, dict) for entry in entries.values())
                or not any(entry.get('isEntry') is True for entry in entries.values())):
            raise ValueError
    except (OSError, ValueError):
        issues.append({'kind': 'invalid-renderer-manifest', 'path': manifest_path})
        return None

    filenames = set()
    npm_entries = []
    for name, entry in sorted(entries.items()):
        src = entry.get('src')
        try:
            if src is not None and not isinstance(src, str):
                raise ValueError
            filenames.update(renderer_entry_outputs(entry, entries))
        except ValueError:
            issues.append({'kind': 'invalid-renderer-manifest', 'path': manifest_path})
            continue
        if not any('node_modules' in path.replace('\\', '/').split('/')
                   for path in (name, src or '')):
            continue

        if (src != name or '\\' in src or ':' in src or not src.isprintable()
                or PurePosixPath(src).is_absolute()):
            issues.append({'kind': 'invalid-renderer-manifest', 'path': manifest_path})
            continue
        # Vite uses paths relative to apps/desktop, including hoisted packages.
        normalized = posixpath.normpath(f'apps/desktop/{src}')
        parts = PurePosixPath(normalized).parts
        if ('node_modules' not in parts or parts[0] == '..'
                or posixpath.relpath(normalized, 'apps/desktop') != src):
            issues.append({'kind': 'invalid-renderer-manifest', 'path': manifest_path})
            continue
        start = len(parts) - parts[::-1].index('node_modules')
        if start >= len(parts):
            issues.append({'kind': 'invalid-renderer-manifest', 'path': manifest_path})
            continue
        end = start + (2 if parts[start].startswith('@') else 1)
        if end >= len(parts):
            issues.append({'kind': 'invalid-renderer-manifest', 'path': manifest_path})
            continue
        lock_path = '/'.join(parts[:end])
        if lock_path not in known_paths:
            issues.append({'kind': 'renderer-package-unmatched', 'path': lock_path})
            continue
        original = source / normalized
        if not original.is_file() or original.resolve() != original:
            issues.append({'kind': 'renderer-source-missing', 'path': normalized})
            continue
        npm_entries.append((normalized, lock_path, entry['file']))

    files = {}
    for filename in sorted(filenames):
        shipped = manifest.parent / filename
        path = shipped.relative_to(packaged_app).as_posix()
        try:
            if shipped.is_file() and shipped.resolve() == shipped:
                files[filename] = {'path': path, 'sha256': file_sha256(shipped)}
                continue
        except (OSError, RuntimeError):
            issues.append({'kind': 'renderer-file-unreadable', 'path': path})
            continue
        issues.append({'kind': 'renderer-file-missing', 'path': path})

    return {'path': manifest_path, 'sha256': hashlib.sha256(data).hexdigest(),
            'files': list(files.values()),
            'npm_entries': [{**files[filename], 'source_path': src, 'lock_path': lock_path}
                            for src, lock_path, filename in npm_entries if filename in files]}


def audit_renderer_assets_directory(packaged_app, listed, issues):
    """Check the packaged Vite output directory for files absent from its manifest."""
    assets = packaged_app / RENDERER_ASSETS_PATH
    if assets.is_symlink():
        issues.append({'kind': 'renderer-file-unexpected', 'path': RENDERER_ASSETS_PATH.as_posix()})
        return
    if not assets.exists():
        return

    pending = [assets]
    unexpected = []
    while pending:
        directory = pending.pop()
        try:
            with os.scandir(directory) as entries:
                for entry in entries:
                    path = Path(entry.path)
                    if entry.is_dir(follow_symlinks=False):
                        pending.append(path)
                    elif (relative := path.relative_to(packaged_app).as_posix()) not in listed:
                        unexpected.append(relative)
        except OSError:
            issues.append({'kind': 'renderer-assets-unreadable', 'path': directory.relative_to(packaged_app).as_posix()})

    issues.extend({'kind': 'renderer-file-unexpected', 'path': path} for path in sorted(unexpected))


def tree_file_paths(root):
    """List relative file and link paths without following links."""
    if root.is_symlink() or root.resolve() != root:
        raise ValueError('Invalid inventory directory')
    try:
        root.lstat()
    except FileNotFoundError:
        return set()

    def unreadable(error):
        raise error

    paths = set()
    for directory, subdirectories, filenames in os.walk(root, onerror=unreadable):
        parent = Path(directory)
        paths.update((parent / name).relative_to(root) for name in filenames)
        paths.update((parent / name).relative_to(root) for name in subdirectories if (parent / name).is_symlink())
    return paths


def audit_public_assets(desktop, packaged_app, issues):
    """Match Vite public copies and packaged public source against the build tree."""
    source_public = desktop / PUBLIC_ASSETS_PATH
    packaged_public = packaged_app / PUBLIC_ASSETS_PATH
    try:
        sources = tree_file_paths(source_public)
        packaged = tree_file_paths(packaged_public)
    except (OSError, RuntimeError, ValueError):
        issues.append({'kind': 'invalid-public-directory', 'path': PUBLIC_ASSETS_PATH.as_posix()})
        return []

    for filename in sorted(packaged - sources):
        issues.append({'kind': 'public-file-unexpected', 'path': (PUBLIC_ASSETS_PATH / filename).as_posix()})

    rows = []
    for filename in sorted(sources):
        original = source_public / filename
        source_path = (Path('apps/desktop') / PUBLIC_ASSETS_PATH / filename).as_posix()
        try:
            if original.resolve() != original or not original.is_file():
                raise ValueError('Invalid public source file')
            digest = file_sha256(original)
        except (OSError, RuntimeError, ValueError):
            issues.append({'kind': 'invalid-public-source', 'path': source_path})
            continue

        files = []
        for prefix in (PUBLIC_ASSETS_PATH, Path('dist')):
            relative = (prefix / filename).as_posix()
            shipped = packaged_app / relative
            kind = 'public-file-mismatch'
            try:
                if shipped.resolve() == shipped:
                    if not shipped.exists():
                        kind = 'public-file-missing'
                    elif shipped.is_file() and file_sha256(shipped) == digest:
                        files.append({'path': relative, 'sha256': digest})
                        continue
            except (OSError, RuntimeError):
                kind = 'public-file-unreadable'
            issues.append({'kind': kind, 'path': relative})
        rows.append({'source_path': source_path, 'files': files})
    return rows


def unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate inventory field')
        result[key] = value
    return result


def staged_metadata_matches(original, shipped):
    """Allow the fields electron-builder removes from dependency manifests."""
    source = json.loads(original.read_bytes(), object_pairs_hook=unique_json_object)
    packaged = json.loads(shipped.read_bytes(), object_pairs_hook=unique_json_object)
    if not isinstance(source, dict) or not isinstance(packaged, dict):
        return False
    removable = PACKAGER_METADATA_FIELDS | {key for key in source if key.startswith('_')}
    dependencies = source.get('dependencies')
    if isinstance(dependencies, dict) and not any(key.startswith('babel') for key in dependencies):
        removable.add('babel')
    expected = {key: value for key, value in source.items() if key in packaged or key not in removable}
    return json.dumps(expected, sort_keys=True) == json.dumps(packaged, sort_keys=True)


def audit_staged_files(desktop, packaged_app, directory, issues):
    """Match a target-specific tree to the files shipped outside the bundles."""
    scope, source_directory = STAGED_TREES[directory]
    staged = desktop / source_directory
    packaged = packaged_app / directory
    try:
        expected = tree_file_paths(staged)
        observed = tree_file_paths(packaged)
    except (OSError, RuntimeError, ValueError):
        issues.append({'kind': f'invalid-{scope}-directory', 'path': directory.as_posix()})
        return []

    rows = []
    for filename in sorted(expected | observed):
        path = (directory / filename).as_posix()
        original, shipped = staged / filename, packaged / filename
        if filename not in expected:
            kind = f'{scope}-file-unexpected'
        elif filename not in observed:
            kind = f'{scope}-file-missing'
        else:
            kind = f'{scope}-file-mismatch'
            try:
                if all(file.resolve() == file and file.is_file() for file in (original, shipped)):
                    digest = file_sha256(shipped)
                    npm_metadata = directory == STAGED_NPM_PATH and filename.name == 'package.json'
                    if file_sha256(original) == digest or (npm_metadata and staged_metadata_matches(original, shipped)):
                        rows.append({'path': path, 'sha256': digest})
                        continue
            except (OSError, RuntimeError, ValueError):
                pass
        issues.append({'kind': kind, 'path': path})
    return rows


def audit_bundle_inventory(packaged_app, inventory_file, scope, javascript, lock_sha256, issues,
                           *, renderer_assets=None):
    """Verify the npm graph and the packaged bytes listed in the build inventory."""
    inventory_path = inventory_file.as_posix()
    inventory = packaged_app / inventory_file
    try:
        if not inventory.is_file() or inventory.resolve() != inventory:
            raise ValueError
        data = inventory.read_bytes()
        result = json.loads(data.decode('utf-8'), object_pairs_hook=unique_json_object)
        version = 4 if renderer_assets is not None else 1
        if (not isinstance(result, dict) or type(result.get('schema_version')) is not int
                or result['schema_version'] != version or not isinstance(result.get('chunks'), dict)):
            raise ValueError
        inventory_lock = result.get('package_lock_sha256')
        if not isinstance(inventory_lock, str) or not SHA256.fullmatch(inventory_lock):
            raise ValueError
        chunks = {}
        for name, row in sorted(result['chunks'].items()):
            filename = bundle_relative_path(name)
            if not isinstance(row, dict):
                raise ValueError
            digest, lock_paths = row.get('sha256'), row.get('lock_paths')
            if (not isinstance(digest, str) or not SHA256.fullmatch(digest)
                    or not isinstance(lock_paths, list)):
                raise ValueError
            for path in lock_paths:
                parts = bundle_relative_path(path).parts
                if not ((len(parts) >= 2 and parts[-2] == 'node_modules' and not parts[-1].startswith('@'))
                        or (len(parts) >= 3 and parts[-3] == 'node_modules' and parts[-2].startswith('@'))):
                    raise ValueError
            if len(lock_paths) != len(set(lock_paths)):
                raise ValueError
            chunks[(inventory_file.parent / filename).as_posix()] = {
                'sha256': digest, 'lock_paths': lock_paths,
            }
        assets = {}
        for field in renderer_assets or {}:
            suffix, _ = RENDERER_ASSET_TYPES[field]
            if not isinstance(result.get(field), dict):
                raise ValueError
            assets[field] = {}
            for name, digest in sorted(result[field].items()):
                filename = bundle_relative_path(name)
                actual_suffix = filename.suffix.lower()
                valid_suffix = (actual_suffix == suffix if suffix is not None
                                else actual_suffix not in RENDERER_SEPARATE_SUFFIXES)
                if not valid_suffix or not isinstance(digest, str) or not SHA256.fullmatch(digest):
                    raise ValueError
                assets[field][(inventory_file.parent / filename).as_posix()] = digest
    except (OSError, RuntimeError, ValueError):
        issues.append({'kind': f'invalid-{scope}-npm-inventory', 'path': inventory_path})
        return None

    if inventory_lock != lock_sha256:
        issues.append({'kind': f'{scope}-lock-mismatch', 'path': inventory_path})
    for filename in sorted(javascript.keys() - chunks.keys()):
        issues.append({'kind': f'{scope}-chunk-uninventoried', 'path': filename})
    for filename, row in chunks.items():
        if javascript.get(filename) != row['sha256']:
            issues.append({'kind': f'{scope}-chunk-mismatch', 'path': filename})

    report = {'path': inventory_path, 'sha256': hashlib.sha256(data).hexdigest(),
              'package_lock_sha256': inventory_lock, 'chunks': chunks}
    for field, recorded in assets.items():
        expected = renderer_assets[field]
        _, label = RENDERER_ASSET_TYPES[field]
        for filename in sorted(expected.keys() - recorded.keys()):
            issues.append({'kind': f'renderer-{label}-uninventoried', 'path': filename})
        for filename, digest in recorded.items():
            if expected.get(filename) != digest:
                issues.append({'kind': f'renderer-{label}-mismatch', 'path': filename})
        report[field] = recorded
    return report


def spdx_license(value):
    try:
        from packaging.licenses import InvalidLicenseExpression, canonicalize_license_expression
    except ImportError as error:
        raise ValueError('npm SBOM requires Python packaging >= 24.2 in the offline audit environment') from error

    if isinstance(value, str) and not re.search(r'\bLicenseRef-', value, re.IGNORECASE):
        try:
            return canonicalize_license_expression(value)
        except InvalidLicenseExpression:
            pass
    return None


def load_font_notices(manifest):
    """Load reviewed license texts bound to paths and bytes in one artifact."""
    base = manifest.resolve(strict=True).parent
    entries = json.loads(manifest.read_text(encoding='utf-8'))
    if not isinstance(entries, list):
        raise ValueError('Font notice manifest must be a list')
    rows = []
    reviewed = set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError('Invalid font notice entry')
        name, license_id = entry.get('name'), spdx_license(entry.get('license'))
        if not isinstance(name, str) or not name.strip() or not name.isprintable() or not license_id:
            raise ValueError('Font notice requires a name and known SPDX license')
        filename, digest = entry.get('file'), entry.get('sha256')
        if not isinstance(filename, str) or not isinstance(digest, str) or not re.fullmatch(r'[0-9a-f]{64}', digest):
            raise ValueError('Font notice requires a file and SHA-256')
        candidate = Path(filename)
        if candidate.is_absolute() or '..' in candidate.parts:
            raise ValueError('Font notice file must be inside manifest directory')
        path = base / candidate
        if path.resolve(strict=True) != path or not path.is_file():
            raise ValueError('Font notice file must be a regular file inside manifest directory')
        content = path.read_bytes()
        text = content.decode('utf-8').strip()
        if not text or hashlib.sha256(content).hexdigest() != digest:
            raise ValueError('Empty font notice or mismatched notice digest')
        files = entry.get('fonts')
        if not isinstance(files, dict) or not files:
            raise ValueError('Font notice requires packaged font paths and SHA-256 digests')
        for name_in_app, font_digest in files.items():
            font = PurePosixPath(name_in_app)
            if (font.is_absolute() or '..' in font.parts or '\\' in name_in_app
                    or font.as_posix() != name_in_app or font.suffix.lower() not in FONT_SUFFIXES
                    or not isinstance(font_digest, str) or not re.fullmatch(r'[0-9a-f]{64}', font_digest)
                    or name_in_app in reviewed):
                raise ValueError('Invalid or duplicate packaged font path or digest')
            reviewed.add(name_in_app)
        row = {'name': name, 'license': license_id, 'copyleft_review': bool(COPYLEFT.search(license_id)),
               'notice_sha256': digest}
        rows.append((row, files, text))
    return rows


def audit_fonts(desktop, packaged_app, font_notices, issues):
    prompt_fonts = sorted((desktop / PROMPT_LICENSE_PATH.parent).glob('Prompt-*.ttf'))
    if not prompt_fonts:
        raise ValueError('No Prompt font files found in Desktop source')
    prompt = []
    prompt_hashes = set()
    prompt_paths = set()
    for file in [desktop / PROMPT_LICENSE_PATH, *prompt_fonts]:
        path = file.relative_to(desktop).as_posix()
        shipped = packaged_app / path
        if file.resolve() != file or not file.is_file():
            raise ValueError('Prompt source must contain regular font and notice files')
        data = file.read_bytes()
        if file in prompt_fonts:
            prompt_paths.add(path)
        if (not data or shipped.resolve() != shipped or not shipped.is_file()
                or data != shipped.read_bytes()):
            kind = 'font-license-mismatch' if file.name == PROMPT_LICENSE_PATH.name else 'font-file-mismatch'
            issues.append({'kind': kind, 'path': path})
            continue
        digest = hashlib.sha256(data).hexdigest()
        prompt.append({'path': path, 'sha256': digest})
        if path in prompt_paths:
            prompt_hashes.add(digest)

    rows = [{'name': 'Prompt', 'license': 'OFL-1.1', 'files': prompt}]
    expected = {}
    for info, files, _ in font_notices:
        row = {**info, 'files': []}
        rows.append(row)
        for path, digest in files.items():
            if path in prompt_paths:
                raise ValueError('Font notice duplicates the Prompt source inventory')
            expected[path] = (row, digest)

    for font in sorted(packaged_app.rglob('*')):
        if font.suffix.lower() not in FONT_SUFFIXES or (font.is_dir() and not font.is_symlink()):
            continue
        path = font.relative_to(packaged_app).as_posix()
        if path in prompt_paths:
            continue
        row, digest = expected.pop(path, (None, None))
        if font.is_symlink() or not font.is_file() or not font.stat().st_size:
            issues.append({'kind': 'font-file-mismatch', 'path': path})
            continue
        shipped_digest = file_sha256(font)
        file = {'path': path, 'sha256': shipped_digest}
        if row is not None:
            if shipped_digest == digest:
                row['files'].append(file)
            else:
                issues.append({'kind': 'font-file-mismatch', **file})
        elif shipped_digest in prompt_hashes:
            prompt.append(file)
        else:
            issues.append({'kind': 'unreviewed-font', **file})
    issues.extend({'kind': 'font-file-missing', 'path': path} for path in sorted(expected))
    return rows


def exclude_unshipped_optional_peers(source, lock, rows, bundled, shipped, issues):
    """Drop closure rows that only optional peers pull in and that nothing packaged contains.

    Fail closed: any closure package without a lock entry or with a malformed edge field disables
    exclusion, an npm-aliased install (install name differs from package name) is never excluded,
    every edge naming the package must be an optional peer, and the package must not be
    bundled, packaged, staged or an audited asset, or carry findings other than its license ones.
    """
    edges = {}
    for path in ['apps/desktop', *(row['lock_path'] for row in rows)]:
        entry = lock.get(path)
        if not isinstance(entry, dict) or not isinstance(meta := entry.get('peerDependenciesMeta') or {}, dict):
            return []
        for field in ('dependencies', 'optionalDependencies', 'peerDependencies'):
            names = entry.get(field) or {}
            if not isinstance(names, dict):
                return []
            for name in names:
                flags = meta.get(name)
                optional = field == 'peerDependencies' and isinstance(flags, dict) and flags.get('optional') is True
                edges.setdefault(name, []).append((path, optional))
    shipped_names, staged_paths = shipped
    excluded = []
    for row in list(rows):
        path, name = row['lock_path'], row['name']
        # Edges are keyed by install name; an npm alias installs under another name, so refuse it.
        parents = edges.get(name) if path.rsplit('node_modules/', 1)[-1] == name else None
        if (not parents or not all(optional for _, optional in parents) or source / path in bundled
                or row['packaged_paths'] or name in shipped_names
                or any(f'node_modules/{name}/' in staged for staged in staged_paths)
                or any(issue.get('path') == path and issue['kind'] not in {'unknown-license', 'missing-license-text'}
                       for issue in issues)):
            continue
        issues[:] = [issue for issue in issues if issue.get('path') != path]
        rows.remove(row)
        excluded.append({'name': name, 'version': row['version'], 'lock_path': path,
                         'reason': 'optional peer only (' + ', '.join(sorted({p for p, _ in parents}))
                                   + '); absent from packaged app and inventories'})
    return excluded


def audit_npm(packages, source, lock_bytes, lock, supplements, packaged_app, font_notices=()):
    issues = []
    if (packaged_app / 'dist').is_symlink():
        raise ValueError('Extracted application directory symlink is not allowed')
    renderer_issues = []
    renderer = audit_renderer_manifest(source, packaged_app, lock, renderer_issues)
    lock_sha256 = hashlib.sha256(lock_bytes).hexdigest()
    renderer_npm = None
    if not renderer_issues:
        audit_renderer_assets_directory(packaged_app, {row['path'] for row in renderer['files']}, issues)
        javascript = {}
        renderer_assets = {
            'stylesheets': {},
            'entry_pages': packaged_hashes(packaged_app, RENDERER_MANIFEST_PATH.parent, RENDERER_ENTRY_PAGES),
            'assets': {},
        }
        for row in renderer['files']:
            path, digest = row['path'], row['sha256']
            suffix = PurePosixPath(path).suffix.lower()
            if suffix in RENDERER_SCRIPT_SUFFIXES:
                javascript[path] = digest
            elif suffix == '.css':
                renderer_assets['stylesheets'][path] = digest
            elif suffix != '.html':
                renderer_assets['assets'][path] = digest
        renderer_npm = audit_bundle_inventory(packaged_app, RENDERER_NPM_INVENTORY_PATH, 'renderer',
                                              javascript, lock_sha256, renderer_issues,
                                              renderer_assets=renderer_assets)

    electron_javascript = packaged_hashes(packaged_app, ELECTRON_NPM_INVENTORY_PATH.parent, ELECTRON_BUNDLES)
    electron_npm = audit_bundle_inventory(packaged_app, ELECTRON_NPM_INVENTORY_PATH, 'electron',
                                          electron_javascript, lock_sha256, issues)

    bundled = set()
    for inventory, scope, findings in ((renderer_npm, 'renderer', renderer_issues),
                                       (electron_npm, 'electron', issues)):
        paths = {path for row in inventory['chunks'].values() for path in row['lock_paths']} if inventory else set()
        if scope == 'renderer' and renderer:
            paths.update(item['lock_path'] for item in renderer['npm_entries'])
        for path in sorted(paths):
            package = source / path
            metadata = package / 'package.json'
            if path not in lock:
                findings.append({'kind': f'{scope}-package-unmatched', 'path': path})
            elif not metadata.is_file() or metadata.resolve() != metadata:
                findings.append({'kind': f'{scope}-source-missing', 'path': path})
            else:
                bundled.add(package)

    def declaration(value, path):
        license_id = spdx_license(value)
        if license_id is None:
            issues.append({'kind': 'unknown-license', 'path': path})
        return license_id

    def copyleft_review(license_id):
        return bool(license_id and COPYLEFT.search(license_id))

    rows = []
    installed = {}
    for package in sorted(set(packages) | bundled):
        path = package.relative_to(source).as_posix()
        metadata = package_metadata(package)
        name, version = metadata['name'], metadata['version']
        license_id = declaration(metadata.get('license')
                                 or declared_override(package, metadata, source, lock, supplements), path)
        locked = lock.get(path, {})
        locked_name = locked.get('name', path.rsplit('node_modules/', 1)[-1])
        if (locked_name != name or locked.get('version') != version
                or locked.get('license') != metadata.get('license')):
            issues.append({'kind': 'lock-mismatch', 'path': path})
        content, has_license = license_texts(package, metadata, source, lock, supplements)
        if not has_license:
            issues.append({'kind': 'missing-license-text', 'path': path})
        row = {'name': name, 'version': version, 'license': license_id,
               'copyleft_review': copyleft_review(license_id), 'lock_path': path,
               'license_files': [filename for filename, _ in content], 'packaged_paths': []}
        rows.append(row)
        installed.setdefault((name, version, license_id), []).append(row)

    packaged = []
    for modules in sorted(packaged_npm_roots(packaged_app)):
        for package in packaged_npm_packages(modules):
            path = package.relative_to(packaged_app).as_posix()
            metadata = package_metadata(package)
            name, version = metadata['name'], metadata['version']
            license_id = declaration(metadata.get('license'), path)
            matches = installed.get((name, version, license_id), []) if license_id else []
            if not matches:
                issues.append({'kind': 'packaged-unmatched', 'path': path})
            for row in matches:
                row['packaged_paths'].append(path)
            packaged.append({'name': name, 'version': version, 'license': license_id,
                             'copyleft_review': copyleft_review(license_id), 'path': path})
    if not packaged:
        raise ValueError('No npm package directories found in the extracted application')
    desktop = source / 'apps/desktop'
    staged_npm_files = audit_staged_files(desktop, packaged_app, STAGED_NPM_PATH, issues)
    staged_native_files = audit_staged_files(desktop, packaged_app, STAGED_NATIVE_PATH, issues)
    asset_rows = audit_fonts(desktop, packaged_app, font_notices, issues)
    public_assets = audit_public_assets(desktop, packaged_app, issues)
    emojibase = audit_emojibase(source, packaged_app, rows, issues)
    if emojibase:
        asset_rows.append(emojibase)
    issues.extend(renderer_issues)
    shipped = ({row['name'] for row in packaged} | {row['name'] for row in asset_rows},
               [row['path'] for row in staged_npm_files + staged_native_files])
    excluded = exclude_unshipped_optional_peers(source, lock, rows, bundled, shipped, issues)
    return {'schema_version': 1, 'scope': 'desktop-npm-production-and-packaged-node-modules',
            'package_lock_sha256': lock_sha256, 'excluded_unshipped': excluded,
            'packages': rows, 'packaged_packages': packaged, 'staged_npm_files': staged_npm_files,
            'staged_native_files': staged_native_files,
            'assets': asset_rows, 'public_assets': public_assets,
            'renderer_manifest': renderer, 'renderer_npm_inventory': renderer_npm,
            'electron_npm_inventory': electron_npm, 'issues': issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='prepared source with a valid npm install')
    parser.add_argument('electron_distribution', type=Path, help='unpacked target Electron distribution')
    parser.add_argument('output', type=Path, help='new candidate notice file')
    parser.add_argument('--supplements', type=Path, help='owner-reviewed license supplement manifest')
    parser.add_argument('--asset-notice', type=Path, action='append', default=[], help='reviewed notice for an additional bundled asset (repeatable)')
    parser.add_argument('--font-notices', type=Path, help='reviewed digest-bound notices for bundled fonts')
    parser.add_argument('--sbom', type=Path, help='new JSON file for npm dependency and license audit results')
    parser.add_argument('--packaged-app', type=Path, help='app.asar extracted from the target artifact, including unpacked files')
    args = parser.parse_args()
    if bool(args.sbom) != bool(args.packaged_app):
        parser.error('--sbom and --packaged-app must be used together')
    if args.sbom and args.sbom.resolve() == args.output.resolve():
        parser.error('--sbom and the notice must use different output files')
    if args.font_notices and not args.packaged_app:
        parser.error('--font-notices requires --packaged-app and --sbom')
    try:
        source = args.source.resolve(strict=True)
        with tempfile.TemporaryDirectory(prefix='.notice-npm-', dir=source) as cache:
            env = {**os.environ, 'NPM_CONFIG_USERCONFIG': os.devnull, 'npm_config_userconfig': os.devnull,
                   'NPM_CONFIG_CACHE': cache, 'npm_config_cache': cache,
                   'NPM_CONFIG_OFFLINE': 'true', 'npm_config_offline': 'true',
                   'NPM_CONFIG_UPDATE_NOTIFIER': 'false', 'npm_config_update_notifier': 'false'}
            result = subprocess.run(['npm', 'ls', '--workspace', 'apps/desktop', '--omit=dev', '--all', '--parseable'],
                                    cwd=source, env=env, capture_output=True, text=True, check=True)
        packages = []
        for line in result.stdout.splitlines():
            path = Path(line).resolve(strict=True)
            if path == source or path == source / 'apps/desktop':
                continue
            if not path.is_relative_to(source):
                raise ValueError('npm package resolves outside prepared source')
            packages.append(path)
        if not packages:
            raise ValueError('npm returned an empty dependency tree')
        supplements = load_supplements(args.supplements) if args.supplements else {}
        lock_bytes = (source / 'package-lock.json').read_bytes()
        lock = json.loads(lock_bytes)['packages']
        font_notices = load_font_notices(args.font_notices) if args.font_notices else []
        runtime_issues = []
        runtime_notices, receipts = read_electron_notices(args.electron_distribution, runtime_issues)
        if args.sbom:
            if args.packaged_app.is_symlink():
                raise ValueError('Extracted application directory symlink is not allowed')
            packaged_app = args.packaged_app.resolve(strict=True)
            audit = audit_npm(packages, source, lock_bytes, lock, supplements, packaged_app, font_notices)
            # The ASAR index omits any leftovers in the adjacent unpacked tree.
            distribution = args.electron_distribution.resolve()
            resources = distribution / 'resources'
            if resources.is_symlink() or resources.exists():
                audit['unpacked_native_files'] = audit_staged_files(
                    source / 'apps/desktop', distribution, UNPACKED_NATIVE_PATH, audit['issues'])
            audit['electron_notices'] = receipts
            audit['issues'].extend(runtime_issues)
            with args.sbom.open('x', encoding='utf-8') as stream:
                stream.write(json.dumps(audit, indent=2, ensure_ascii=False) + '\n')
            if audit['issues']:
                raise ValueError(f'{len(audit["issues"])} Desktop SBOM findings; see the JSON report')
            packages = [source / row['lock_path'] for row in audit['packages']]
        elif runtime_issues:
            raise ValueError('Invalid or missing runtime notices: ' + ', '.join(issue['path'] for issue in runtime_issues))
        document = render_notices(packages, source / 'apps/desktop' / PROMPT_LICENSE_PATH,
                                  runtime_notices, source, lock, supplements,
                                  args.asset_notice, font_notices)
        with args.output.open('x', encoding='utf-8') as stream:
            stream.write(document)
    except (OSError, KeyError, UnicodeError, ValueError, subprocess.CalledProcessError) as error:
        print(f'REFUSED: {error}', file=sys.stderr)
        return 1
    print(f'Generated candidate for {len(packages)} installed package paths; review before distribution.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
