import hashlib
import importlib.util
import json
from os import scandir
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location('desktop_notices', Path(__file__).resolve().parents[1] / 'scripts' / 'desktop_notices.py')
notices = importlib.util.module_from_spec(spec)
spec.loader.exec_module(notices)

RUNTIME_NOTICES = {
    'LICENSE.electron.txt': 'Electron license terms',
    'LICENSES.chromium.html': '<html>Chromium licenses</html>',
}


def write_renderer_manifest(app, entries=None):
    dist = app / 'dist'
    dist.mkdir(exist_ok=True)
    path = dist / 'renderer-manifest.json'
    manifest = {'index.html': {'file': 'assets/index.js', 'src': 'index.html', 'isEntry': True}}
    (dist / 'assets').mkdir(exist_ok=True)
    (dist / 'assets/index.js').write_text('/* App */')
    for page in ('index.html', 'mermaid-render.html'):
        (dist / page).write_text(f'<!doctype html><title>{page}</title>')
    path.write_text(json.dumps({**manifest, **(entries or {})}))
    return path


def write_renderer_npm_inventory(app, lock_file, chunks, stylesheets=(), assets=()):
    dist = app / 'dist'
    path = dist / 'renderer-npm-inventory.json'
    path.write_text(json.dumps({
        'schema_version': 4,
        'package_lock_sha256': hashlib.sha256(lock_file.read_bytes()).hexdigest(),
        'chunks': {name: {
            'sha256': hashlib.sha256((dist / name).read_bytes()).hexdigest(),
            'lock_paths': dependencies,
        } for name, dependencies in chunks.items()},
        'stylesheets': {name: hashlib.sha256((dist / name).read_bytes()).hexdigest()
                        for name in stylesheets},
        'entry_pages': {name: hashlib.sha256((dist / name).read_bytes()).hexdigest()
                        for name in ('index.html', 'mermaid-render.html')},
        'assets': {name: hashlib.sha256((dist / name).read_bytes()).hexdigest()
                   for name in assets},
    }))
    return path


ELECTRON_BUNDLES = ('electron-main.mjs', 'electron-preload.js', 'preview-guest-preload.js')


def write_electron_npm_inventory(app, lock_file, main_dependencies=()):
    dist = app / 'dist'
    path = dist / 'electron-npm-inventory.json'
    outputs = {}
    for name in ELECTRON_BUNDLES:
        (dist / name).write_text(f'/* {name} */')
        outputs[name] = {
            'sha256': hashlib.sha256((dist / name).read_bytes()).hexdigest(),
            'lock_paths': list(main_dependencies) if name == ELECTRON_BUNDLES[0] else [],
        }
    path.write_text(json.dumps({
        'schema_version': 1,
        'package_lock_sha256': hashlib.sha256(lock_file.read_bytes()).hexdigest(),
        'chunks': outputs,
    }))
    return path


class DesktopNoticesTest(unittest.TestCase):
    def test_unknown_license_declaration_is_rejected_even_with_license_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / 'fixture'
            package.mkdir()
            (package / 'LICENSE').write_text('Unreviewed terms')
            common = root / 'common'
            common.write_text('notice')
            for declaration in (None, '', 'UNKNOWN', 'UNLICENSED'):
                with self.subTest(declaration=declaration):
                    metadata = {'name': 'fixture', 'version': '1.0.0'}
                    if declaration is not None:
                        metadata['license'] = declaration
                    (package / 'package.json').write_text(json.dumps(metadata))
                    with self.assertRaisesRegex(ValueError, 'fixture@1.0.0'):
                        notices.render_notices([package], common, RUNTIME_NOTICES)

    def test_includes_package_text_and_electron_and_font_notices(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / 'node_modules' / 'fixture'
            package.mkdir(parents=True)
            (package / 'package.json').write_text(json.dumps({'name': 'fixture', 'version': '1.2.3', 'license': 'MIT'}))
            (package / 'LICENSE').write_text('Fixture copyright and MIT terms')
            font = root / 'font.txt'
            font.write_text('Prompt OFL terms')
            result = notices.render_notices([package], font, RUNTIME_NOTICES)
            for text in ('fixture@1.2.3', 'Fixture copyright and MIT terms', 'Prompt OFL terms', 'Electron license terms', 'Chromium licenses'):
                self.assertIn(text, result)
            self.assertNotIn(str(root), result)

    def test_additional_asset_notices_are_included_without_file_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / 'fixture'
            package.mkdir()
            (package / 'package.json').write_text(json.dumps({'name': 'fixture', 'version': '1.0.0', 'license': 'MIT'}))
            (package / 'LICENSE').write_text('Package license')
            common = root / 'common'
            common.write_text('common')
            extra = root / 'asset-notice.txt'
            extra.write_text('Embedded font copyright and license')
            result = notices.render_notices([package], common, RUNTIME_NOTICES, asset_notices=[extra])
            self.assertIn('Embedded font copyright and license', result)
            self.assertNotIn(str(root), result)

    def test_accepts_license_with_spdx_suffix(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / 'fixture'
            package.mkdir()
            (package / 'package.json').write_text(json.dumps({'name': 'fixture', 'version': '1.0.0', 'license': 'MIT'}))
            (package / 'LICENSE-MIT').write_text('MIT license and copyright')
            notice = root / 'notice'
            notice.write_text('notice')
            result = notices.render_notices([package], notice, RUNTIME_NOTICES)
            self.assertIn('MIT license and copyright', result)

    def test_supplement_requires_matching_lock_integrity_and_content_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / 'source/node_modules/fixture'
            package.mkdir(parents=True)
            (package / 'package.json').write_text(json.dumps({'name': 'fixture', 'version': '1.0.0', 'license': 'MIT'}))
            supplemental = root / 'license.txt'
            supplemental.write_text('Verified upstream license and copyright')
            manifest = root / 'supplements.json'
            entry = {'name': 'fixture', 'version': '1.0.0', 'integrity': 'sha512-fixture',
                     'file': 'license.txt', 'sha256': hashlib.sha256(supplemental.read_bytes()).hexdigest()}
            manifest.write_text(json.dumps([entry]))
            lock = {'node_modules/fixture': {'version': '1.0.0', 'integrity': 'sha512-fixture'}}
            notice = root / 'notice'
            notice.write_text('notice')
            supplements = notices.load_supplements(manifest)
            result = notices.render_notices([package], notice, RUNTIME_NOTICES, root / 'source', lock, supplements)
            self.assertIn('Verified upstream license and copyright', result)
            lock['node_modules/fixture']['integrity'] = 'sha512-other'
            with self.assertRaisesRegex(ValueError, 'fixture@1.0.0'):
                notices.render_notices([package], notice, RUNTIME_NOTICES, root / 'source', lock, supplements)
            supplemental.write_text('changed')
            with self.assertRaisesRegex(ValueError, 'digest'):
                notices.load_supplements(manifest)

    def test_workspace_supplement_is_bound_to_path_and_source_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'source'
            package = source / 'apps/shared'
            package.mkdir(parents=True)
            (package / 'package.json').write_text(json.dumps({'name': '@fixture/shared', 'version': '0.0.0', 'license': 'MIT'}))
            (package / 'source.ts').write_text('reviewed source')
            supplemental = root / 'license.txt'
            supplemental.write_text('Reviewed workspace license')
            manifest = root / 'supplements.json'
            entry = {'name': '@fixture/shared', 'version': '0.0.0', 'workspace_path': 'apps/shared',
                     'workspace_sha256': notices.workspace_digest(package), 'file': 'license.txt',
                     'sha256': hashlib.sha256(supplemental.read_bytes()).hexdigest()}
            manifest.write_text(json.dumps([entry]))
            supplements = notices.load_supplements(manifest)
            lock = {'apps/shared': {'name': '@fixture/shared', 'version': '0.0.0'}}
            common = root / 'common'
            common.write_text('common')
            self.assertIn('Reviewed workspace license', notices.render_notices([package], common, RUNTIME_NOTICES, source, lock, supplements))
            (package / 'source.ts').write_text('changed source')
            with self.assertRaisesRegex(ValueError, '@fixture/shared@0.0.0'):
                notices.render_notices([package], common, RUNTIME_NOTICES, source, lock, supplements)
            (package / 'source.ts').write_text('reviewed source')
            lock['apps/other'] = lock.pop('apps/shared')
            with self.assertRaisesRegex(ValueError, '@fixture/shared@0.0.0'):
                notices.render_notices([package], common, RUNTIME_NOTICES, source, lock, supplements)
            lock['apps/shared'] = lock.pop('apps/other')
            lock['apps/shared']['integrity'] = 'sha512-registry'
            with self.assertRaisesRegex(ValueError, '@fixture/shared@0.0.0'):
                notices.render_notices([package], common, RUNTIME_NOTICES, source, lock, supplements)
            (package / 'link').symlink_to(common)
            with self.assertRaisesRegex(ValueError, 'symlink'):
                notices.workspace_digest(package)

    def test_package_license_symlink_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / 'fixture'
            package.mkdir()
            (package / 'package.json').write_text(json.dumps({'name': 'fixture', 'version': '1.0.0', 'license': 'MIT'}))
            external = root / 'outside'
            external.write_text('not a package license')
            (package / 'LICENSE').symlink_to(external)
            with self.assertRaisesRegex(ValueError, 'symlink'):
                notices.render_notices([package], external, RUNTIME_NOTICES)

    def test_notice_alone_is_not_a_license(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / 'fixture'
            package.mkdir()
            (package / 'package.json').write_text(json.dumps({'name': 'fixture', 'version': '1.0.0', 'license': 'MIT'}))
            (package / 'NOTICE').write_text('Attributions only')
            notice = root / 'notice'
            notice.write_text('notice')
            with self.assertRaisesRegex(ValueError, 'fixture@1.0.0'):
                notices.render_notices([package], notice, RUNTIME_NOTICES)

    def test_cli_never_creates_incomplete_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'source'
            package = source / 'node_modules/fixture'
            package.mkdir(parents=True)
            (package / 'package.json').write_text(json.dumps({'name': 'fixture', 'version': '1.0.0', 'license': 'MIT'}))
            (source / 'package-lock.json').write_text(json.dumps({'packages': {}}))
            font = source / 'apps/desktop/assets/splash/fonts/OFL.txt'
            font.parent.mkdir(parents=True)
            font.write_text('Prompt OFL')
            electron = root / 'electron'
            electron.mkdir()
            (electron / 'LICENSE.electron.txt').write_text('Electron terms')
            (electron / 'LICENSES.chromium.html').write_text('Chromium terms')
            output = root / 'THIRD-PARTY-NOTICES.txt'
            result = type('Result', (), {'stdout': str(package) + '\n'})()
            with patch('sys.argv', ['desktop_notices', str(source), str(electron), str(output)]), \
                 patch.object(notices.subprocess, 'run', return_value=result) as npm:
                self.assertEqual(notices.main(), 1)
                self.assertEqual(npm.call_args.kwargs['env']['NPM_CONFIG_CACHE'], npm.call_args.kwargs['env']['npm_config_cache'])
            self.assertFalse(output.exists())
            (package / 'LICENSE').write_text('License and copyright')
            extra = root / 'font-notice'
            extra.write_text('Reviewed font notice')
            with patch('sys.argv', ['desktop_notices', str(source), str(electron), str(output), '--asset-notice', str(extra)]), \
                 patch.object(notices.subprocess, 'run', return_value=result):
                self.assertEqual(notices.main(), 0)
            self.assertIn('License and copyright', output.read_text())
            self.assertIn('Reviewed font notice', output.read_text())

            (electron / 'LICENSES.chromium.html').write_text(' \n\t')
            incomplete_output = root / 'INCOMPLETE-NOTICE.md'
            with patch('sys.argv', ['desktop_notices', str(source), str(electron), str(incomplete_output)]), \
                 patch.object(notices.subprocess, 'run', return_value=result):
                self.assertEqual(notices.main(), 1)
            self.assertFalse(incomplete_output.exists())

    def test_missing_package_license_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / 'fixture'
            package.mkdir()
            (package / 'package.json').write_text(json.dumps({'name': 'fixture', 'version': '1.0.0', 'license': 'MIT'}))
            notice = root / 'notice'
            notice.write_text('notice')
            with self.assertRaisesRegex(ValueError, 'fixture@1.0.0'):
                notices.render_notices([package], notice, RUNTIME_NOTICES)

    def test_renderer_manifest_verifies_shared_chunks_styles_and_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            app = root / 'app'
            app.mkdir()
            manifest = write_renderer_manifest(app, {
                'index.html': {
                    'file': 'assets/index.js', 'src': 'index.html', 'isEntry': True,
                    'imports': ['_shared.js'], 'dynamicImports': ['src/lazy.ts'],
                    'css': ['assets/index.css'], 'assets': ['assets/logo.png'],
                },
                '_shared.js': {'file': 'assets/shared.js'},
                'src/lazy.ts': {'file': 'assets/lazy.js', 'imports': ['_shared.js']},
            })
            files = {
                'assets/index.js': b'/* App */', 'assets/shared.js': b'/* Shared */',
                'assets/lazy.js': b'/* Lazy */', 'assets/index.css': b'body {}',
                'assets/logo.png': b'fixture asset',
            }
            for name, data in files.items():
                (manifest.parent / name).write_bytes(data)

            for name in files:
                with self.subTest(missing_output=name):
                    output = manifest.parent / name
                    output.unlink()
                    issues = []
                    notices.audit_renderer_manifest(root, app, [], issues)
                    self.assertEqual(issues, [{'kind': 'renderer-file-missing', 'path': f'dist/{name}'}])
                    output.write_bytes(files[name])

            issues = []
            report = notices.audit_renderer_manifest(root, app, [], issues)
            self.assertEqual(issues, [])
            self.assertEqual(report.get('files'), [
                {'path': f'dist/{name}', 'sha256': hashlib.sha256(data).hexdigest()}
                for name, data in sorted(files.items())
            ])

    def test_renderer_manifest_refuses_unresolved_or_malformed_references(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            app = root / 'app'
            app.mkdir()
            for field, value in (
                ('imports', ['_missing.js']), ('dynamicImports', ['src/missing.ts']),
                ('imports', '_shared.js'), ('css', ['../style.css']),
                ('assets', [None]), ('assets', ['assets\\logo.png']),
            ):
                with self.subTest(field=field, value=value):
                    write_renderer_manifest(app, {'index.html': {
                        'file': 'assets/index.js', 'isEntry': True, field: value,
                    }})
                    issues = []
                    notices.audit_renderer_manifest(root, app, [], issues)
                    self.assertEqual(issues, [{
                        'kind': 'invalid-renderer-manifest', 'path': 'dist/renderer-manifest.json',
                    }])

    def test_native_files_require_exact_bytes_even_for_metadata_and_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            desktop, app = root / 'desktop', root / 'app'
            staged, shipped = desktop / 'dist/native', app / 'dist/native'

            def audit():
                issues = []
                files = notices.audit_staged_files(desktop, app, notices.STAGED_NATIVE_PATH, issues)
                return files, issues

            # A cross-target build can omit the entire helper tree.
            self.assertEqual(audit(), ([], []))
            staged.mkdir(parents=True)
            (staged / 'monitor.exe').write_bytes(b'fixture')
            (staged / 'package.json').write_text('{"scripts": {}}')
            (staged / 'pdf-raster.sb').write_text('fixture policy')
            shipped.parent.mkdir(parents=True)
            shipped.symlink_to(staged, target_is_directory=True)
            self.assertEqual(audit(), ([], [
                {'kind': 'invalid-staged-native-directory', 'path': 'dist/native'},
            ]))
            shipped.unlink()
            shipped.mkdir()
            (shipped / 'monitor.exe').symlink_to(staged / 'monitor.exe')
            (shipped / 'package.json').write_text('{}')
            (shipped / 'old').mkdir()
            (shipped / 'old/helper').write_bytes(b'unlisted')
            files, issues = audit()
            self.assertEqual(files, [])
            self.assertCountEqual(issues, [
                {'kind': 'staged-native-file-mismatch', 'path': 'dist/native/monitor.exe'},
                {'kind': 'staged-native-file-mismatch', 'path': 'dist/native/package.json'},
                {'kind': 'staged-native-file-missing', 'path': 'dist/native/pdf-raster.sb'},
                {'kind': 'staged-native-file-unexpected', 'path': 'dist/native/old/helper'},
            ])

    def test_sbom_reconciles_packaged_npm_with_lock_and_keeps_failed_audit(self):
        try:
            import packaging.licenses  # noqa: F401
        except ImportError:
            self.skipTest('SBOM audit needs the offline packaging >= 24.2 dependency')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'source'
            packaged = root / 'app'
            folder = 'node_modules/@fixture/core'
            package = source / folder
            package.mkdir(parents=True)
            installed = {'name': '@fixture/core', 'version': '1.2.3', 'license': 'MIT OR MPL-2.0'}
            (package / 'package.json').write_text(json.dumps(installed))
            (package / 'LICENSE').write_text('Fixture license terms')
            (source / 'package-lock.json').write_text(json.dumps({'packages': {folder: {
                'version': '1.2.3', 'license': 'MIT OR MPL-2.0', 'integrity': 'sha512-fixture'
            }}}))
            packaged_metadata = packaged / 'dist' / folder / 'package.json'
            packaged_metadata.parent.mkdir(parents=True)
            packaged_metadata.write_text(json.dumps(installed))
            font = source / 'apps/desktop/assets/splash/fonts/OFL.txt'
            font.parent.mkdir(parents=True)
            font.write_text('Prompt OFL')
            packaged_font = packaged / 'assets/splash/fonts/OFL.txt'
            packaged_font.parent.mkdir(parents=True)
            packaged_font.write_bytes(font.read_bytes())
            (font.parent / 'Prompt-Regular.ttf').write_bytes(b'fixture font')
            packaged_font.with_name('Prompt-Regular.ttf').write_bytes(b'fixture font')
            electron = root / 'electron'
            electron.mkdir()
            (electron / 'LICENSE.electron.txt').write_text('Electron terms')
            (electron / 'LICENSES.chromium.html').write_text('Chromium terms')
            output = root / 'NOTICE.md'
            sbom = root / 'sbom.json'
            result = type('Result', (), {'stdout': str(package) + '\n'})()

            def run(notice, audit):
                args = ['desktop_notices', str(source), str(electron), str(notice),
                        '--sbom', str(audit), '--packaged-app', str(packaged)]
                with patch('sys.argv', args), patch.object(notices.subprocess, 'run', return_value=result):
                    return notices.main()

            extra_path = 'extensions/fixture/' + folder
            extra_metadata = packaged / extra_path / 'package.json'
            extra_metadata.parent.mkdir(parents=True)
            extra_metadata.write_bytes(packaged_metadata.read_bytes())
            nested_path = 'dist/' + folder + '/' + folder
            nested_metadata = packaged / nested_path / 'package.json'
            nested_metadata.parent.mkdir(parents=True)
            nested_metadata.write_bytes(packaged_metadata.read_bytes())

            staged_modules = source / 'apps/desktop/dist/node_modules'
            shipped_modules = packaged / 'dist/node_modules'
            shutil.copytree(shipped_modules, staged_modules)
            staged_metadata = staged_modules / '@fixture/core/package.json'
            staged_metadata.write_text(json.dumps({**installed, 'scripts': {'install': 'fixture'}}))
            native_files = {'@fixture/core/index.js': b'export default 1',
                            '@fixture/core/bridge.node': b'fixture native binary'}
            for tree in (staged_modules, shipped_modules):
                for filename, content in native_files.items():
                    (tree / filename).write_bytes(content)

            module_src = '../../' + folder + '/index.js'
            (package / 'index.js').write_text('export default 1')
            manifest = write_renderer_manifest(packaged, {
                module_src: {'file': 'assets/fixture.js', 'src': module_src, 'isDynamicEntry': True},
            })
            renderer_chunk = manifest.parent / 'assets/fixture.js'
            renderer_chunk.write_text('export default 1')
            write_renderer_npm_inventory(packaged, source / 'package-lock.json',
                                         {'assets/index.js': [], 'assets/fixture.js': [folder]})
            write_electron_npm_inventory(packaged, source / 'package-lock.json')

            image = 'ds-assets/background.jpg'
            image_bytes = b'fixture public image'
            public_paths = ['public/' + image, 'dist/' + image]
            for path in [source / 'apps/desktop/public' / image,
                         *(packaged / filename for filename in public_paths)]:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(image_bytes)
            packaged_public, vite_copy = (packaged / filename for filename in public_paths)
            vite_copy.write_bytes(b'changed public image')
            candidate = root / 'changed-public-NOTICE.md'
            report = root / 'changed-public-sbom.json'
            self.assertEqual(run(candidate, report), 1)
            self.assertFalse(candidate.exists())
            changed = json.loads(report.read_text())
            self.assertEqual(changed['issues'], [
                {'kind': 'public-file-mismatch', 'path': public_paths[1]},
            ])
            vite_copy.write_bytes(image_bytes)

            helper = 'dist/native/linux-x64/monitor'
            original = source / 'apps/desktop' / helper
            shipped = packaged / helper
            original.parent.mkdir(parents=True)
            shipped.parent.mkdir(parents=True)
            original.write_bytes(b'fixture binary')
            shipped.write_bytes(b'different binary')
            candidate = root / 'changed-native-NOTICE.md'
            report = root / 'changed-native-sbom.json'
            self.assertEqual(run(candidate, report), 1)
            self.assertFalse(candidate.exists())
            self.assertEqual(json.loads(report.read_text())['issues'], [
                {'kind': 'staged-native-file-mismatch', 'path': helper},
            ])
            shipped.write_bytes(original.read_bytes())
            # ASAR extraction only copies files referenced by the archive index.
            unpacked = electron / 'resources/app.asar.unpacked'
            physical = unpacked / helper
            physical.parent.mkdir(parents=True)
            physical.write_bytes(original.read_bytes())
            extra = physical.with_name('unlisted-helper')
            extra.write_bytes(b'leftover')
            candidate = root / 'unlisted-native-NOTICE.md'
            report = root / 'unlisted-native-sbom.json'
            self.assertEqual(run(candidate, report), 1)
            self.assertFalse(candidate.exists())
            self.assertEqual(json.loads(report.read_text())['issues'], [
                {'kind': 'unpacked-native-file-unexpected', 'path': extra.relative_to(electron).as_posix()},
            ])
            extra.unlink()
            self.assertEqual(run(output, sbom), 0)
            self.assertIn('Fixture license terms', output.read_text())
            audit = json.loads(sbom.read_text())
            self.assertEqual(audit['issues'], [])
            self.assertEqual(audit['staged_native_files'], [
                {'path': helper, 'sha256': hashlib.sha256(original.read_bytes()).hexdigest()},
            ])
            self.assertEqual(audit['unpacked_native_files'], [
                {'path': physical.relative_to(electron).as_posix(),
                 'sha256': hashlib.sha256(original.read_bytes()).hexdigest()},
            ])
            digest = hashlib.sha256(image_bytes).hexdigest()
            self.assertEqual(audit['public_assets'], [
                {'source_path': 'apps/desktop/' + public_paths[0],
                 'files': [{'path': filename, 'sha256': digest} for filename in public_paths]},
            ])
            row, = audit['packages']
            self.assertEqual(row['lock_path'], folder)
            expected_paths = ['dist/' + folder, nested_path, extra_path]
            self.assertEqual(row['packaged_paths'], expected_paths)
            self.assertEqual([item['path'] for item in audit['packaged_packages']], expected_paths)
            self.assertEqual(row['license'], 'MIT OR MPL-2.0')
            self.assertTrue(row['copyleft_review'])
            self.assertEqual(audit['assets'][0]['license'], 'OFL-1.1')
            self.assertEqual([file['path'] for file in audit['assets'][0]['files']],
                             ['assets/splash/fonts/OFL.txt', 'assets/splash/fonts/Prompt-Regular.ttf'])
            self.assertNotIn(str(root), sbom.read_text())
            self.assertEqual(audit.get('electron_notices'), [
                {'path': 'LICENSE.electron.txt', 'sha256': hashlib.sha256(b'Electron terms').hexdigest()},
                {'path': 'LICENSES.chromium.html', 'sha256': hashlib.sha256(b'Chromium terms').hexdigest()},
            ])
            self.assertEqual(audit.get('renderer_manifest'), {
                'path': 'dist/renderer-manifest.json',
                'sha256': hashlib.sha256(manifest.read_bytes()).hexdigest(),
                'files': [
                    {'path': 'dist/assets/fixture.js', 'sha256': hashlib.sha256(renderer_chunk.read_bytes()).hexdigest()},
                    {'path': 'dist/assets/index.js', 'sha256': hashlib.sha256(b'/* App */').hexdigest()},
                ],
                'npm_entries': [{
                    'source_path': folder + '/index.js',
                    'lock_path': folder,
                    'path': 'dist/assets/fixture.js',
                    'sha256': hashlib.sha256(renderer_chunk.read_bytes()).hexdigest(),
                }],
            })

            binary = shipped_modules / '@fixture/core/bridge.node'
            entry = shipped_modules / '@fixture/core/index.js'
            extra_file = shipped_modules / '@fixture/core/leftover.js'
            binary.write_bytes(b'changed native binary')
            entry.unlink()
            extra_file.write_bytes(b'unlisted code')
            packaged_metadata.write_text(json.dumps({**installed, 'main': 'leftover.js'}))
            candidate = root / 'changed-staged-npm-NOTICE.md'
            report = root / 'changed-staged-npm-sbom.json'
            self.assertEqual(run(candidate, report), 1)
            self.assertFalse(candidate.exists())
            changed = json.loads(report.read_text())
            self.assertCountEqual(changed['issues'], [
                {'kind': kind, 'path': path.relative_to(packaged).as_posix()}
                for kind, path in (
                    ('staged-npm-file-mismatch', binary),
                    ('staged-npm-file-missing', entry),
                    ('staged-npm-file-unexpected', extra_file),
                    ('staged-npm-file-mismatch', packaged_metadata),
                )
            ])
            binary.write_bytes((staged_modules / '@fixture/core/bridge.node').read_bytes())
            extra_file.unlink()
            packaged_metadata.write_text(json.dumps(installed))
            entry.symlink_to(staged_modules / '@fixture/core/index.js')
            candidate = root / 'linked-staged-npm-NOTICE.md'
            report = root / 'linked-staged-npm-sbom.json'
            self.assertEqual(run(candidate, report), 1)
            self.assertFalse(candidate.exists())
            self.assertEqual(json.loads(report.read_text())['issues'], [
                {'kind': 'staged-npm-file-mismatch', 'path': entry.relative_to(packaged).as_posix()},
            ])
            entry.unlink()
            entry.write_bytes((staged_modules / '@fixture/core/index.js').read_bytes())
            self.assertEqual(audit.get('staged_npm_files'), [
                {'path': file.relative_to(packaged).as_posix(),
                 'sha256': hashlib.sha256(file.read_bytes()).hexdigest()}
                for file in sorted(shipped_modules.rglob('*')) if file.is_file()
            ])

            packaged_public.unlink()
            vite_copy.unlink()
            vite_copy.symlink_to(source / 'apps/desktop/public' / image)
            unexpected_public = packaged / 'public' / 'leftover.txt'
            unexpected_public.write_text('Unlisted public file')
            candidate = root / 'invalid-public-NOTICE.md'
            report = root / 'invalid-public-sbom.json'
            self.assertEqual(run(candidate, report), 1)
            self.assertFalse(candidate.exists())
            self.assertCountEqual(json.loads(report.read_text())['issues'], [
                {'kind': 'public-file-missing', 'path': public_paths[0]},
                {'kind': 'public-file-mismatch', 'path': public_paths[1]},
                {'kind': 'public-file-unexpected', 'path': 'public/leftover.txt'},
            ])
            unexpected_public.unlink()
            vite_copy.unlink()
            packaged_public.write_bytes(image_bytes)
            vite_copy.write_bytes(image_bytes)

            leftover_chunk = manifest.parent / 'assets/old-build/leftover.js'
            leftover_chunk.parent.mkdir()
            leftover_chunk.write_text('/* Stale renderer output */')
            linked_directory = manifest.parent / 'assets/external'
            linked_directory.symlink_to(leftover_chunk.parent, target_is_directory=True)
            candidate = root / 'unexpected-renderer-NOTICE.md'
            report = root / 'unexpected-renderer-sbom.json'
            self.assertEqual(run(candidate, report), 1)
            self.assertFalse(candidate.exists())
            unexpected = json.loads(report.read_text())
            self.assertEqual(unexpected['issues'], [
                {'kind': 'renderer-file-unexpected', 'path': 'dist/assets/external'},
                {'kind': 'renderer-file-unexpected', 'path': 'dist/assets/old-build/leftover.js'},
            ])
            self.assertEqual(unexpected['renderer_npm_inventory'], audit['renderer_npm_inventory'])
            linked_directory.unlink()
            leftover_chunk.unlink()

            original_manifest = manifest.read_bytes()
            for label, expected_kind in (
                ('missing-manifest', 'invalid-renderer-manifest'),
                ('invalid-json', 'invalid-renderer-manifest'),
                ('unknown-package', 'renderer-package-unmatched'),
                ('missing-source', 'renderer-source-missing'),
                ('missing-chunk', 'renderer-file-missing'),
                ('unsafe-chunk', 'invalid-renderer-manifest'),
                ('linked-chunk', 'renderer-file-missing'),
            ):
                with self.subTest(renderer=label):
                    data = json.loads(original_manifest)
                    chunk = data.pop(module_src)
                    entry = module_src
                    if label == 'unknown-package':
                        entry = '../../node_modules/unlocked/index.js'
                    elif label == 'missing-source':
                        entry = '../../' + folder + '/absent.js'
                    elif label == 'missing-chunk':
                        chunk['file'] = 'assets/absent.js'
                    elif label == 'unsafe-chunk':
                        chunk['file'] = '../assets/splash/fonts/OFL.txt'
                    elif label == 'linked-chunk':
                        renderer_chunk.unlink()
                        renderer_chunk.symlink_to(packaged_font)
                    data[entry] = {**chunk, 'src': entry}
                    manifest.write_text(json.dumps(data))
                    if label == 'missing-manifest':
                        manifest.unlink()
                    elif label == 'invalid-json':
                        manifest.write_text('{')
                    candidate = root / f'{label}-NOTICE.md'
                    report = root / f'{label}-sbom.json'
                    self.assertEqual(run(candidate, report), 1)
                    self.assertFalse(candidate.exists())
                    self.assertEqual([issue['kind'] for issue in json.loads(report.read_text())['issues']],
                                     [expected_kind])
                    manifest.write_bytes(original_manifest)
                    if label == 'linked-chunk':
                        renderer_chunk.unlink()
                        renderer_chunk.write_text('export default 1')

            chromium = electron / 'LICENSES.chromium.html'
            for case in ('missing', 'blank', 'linked', 'invalid-utf8'):
                with self.subTest(runtime_notice=case):
                    chromium.unlink()
                    if case == 'blank':
                        chromium.write_text(' \n\t')
                    elif case == 'linked':
                        chromium.symlink_to(electron / 'LICENSE.electron.txt')
                    elif case == 'invalid-utf8':
                        chromium.write_bytes(b'\xff')
                    runtime_output = root / f'{case}-runtime-NOTICE.md'
                    runtime_audit = root / f'{case}-runtime-sbom.json'
                    self.assertEqual(run(runtime_output, runtime_audit), 1)
                    self.assertFalse(runtime_output.exists())
                    report = json.loads(runtime_audit.read_text())
                    self.assertEqual(report['electron_notices'], [audit['electron_notices'][0]])
                    self.assertEqual(report['issues'], [
                        {'kind': 'invalid-runtime-notice', 'path': 'LICENSES.chromium.html'},
                    ])
                    if case == 'linked':
                        chromium.unlink()
                    chromium.write_text('Chromium terms')

            extra_metadata.write_text(json.dumps({**installed, 'license': 'UNKNOWN'}))
            extra_output = root / 'extra-NOTICE.md'
            extra_audit = root / 'extra-sbom.json'
            self.assertEqual(run(extra_output, extra_audit), 1)
            self.assertFalse(extra_output.exists())
            self.assertEqual(json.loads(extra_audit.read_text())['issues'], [
                {'kind': 'unknown-license', 'path': extra_path},
                {'kind': 'packaged-unmatched', 'path': extra_path},
            ])
            extra_metadata.write_bytes(packaged_metadata.read_bytes())

            unreadable_directory = packaged / 'extensions/fixture'

            def scan_with_unreadable_directory(path):
                if path in (unreadable_directory, str(unreadable_directory)):
                    raise PermissionError('Fixture artifact directory cannot be read')
                return scandir(path)

            unreadable_output = root / 'unreadable-NOTICE.md'
            with patch.object(notices.os, 'scandir', side_effect=scan_with_unreadable_directory):
                self.assertEqual(run(unreadable_output, root / 'unreadable-sbom.json'), 1)
            self.assertFalse(unreadable_output.exists())

            packaged_metadata.write_text(json.dumps({**installed, 'version': '2.0.0', 'license': 'Bogus-License'}))
            (package / 'LICENSE').unlink()
            invalid_output = root / 'invalid-NOTICE.md'
            invalid_audit = root / 'invalid-sbom.json'
            self.assertEqual(run(invalid_output, invalid_audit), 1)
            self.assertFalse(invalid_output.exists())
            self.assertEqual({issue['kind'] for issue in json.loads(invalid_audit.read_text())['issues']},
                             {'missing-license-text', 'packaged-unmatched', 'staged-npm-file-mismatch', 'unknown-license'})

            (package / 'LICENSE').write_text('Fixture license terms')
            changed = json.dumps({**installed, 'license': 'MIT'})
            staged_nested = staged_modules / nested_metadata.relative_to(shipped_modules)
            for metadata in (package / 'package.json', staged_metadata, staged_nested,
                             packaged_metadata, nested_metadata, extra_metadata):
                metadata.write_text(changed)
            packaged_font.write_text('Wrong packaged license')
            packaged_font.with_name('Prompt-Regular.ttf').unlink()
            mismatched_audit = root / 'mismatched-sbom.json'
            self.assertEqual(run(invalid_output, mismatched_audit), 1)
            self.assertFalse(invalid_output.exists())
            self.assertEqual({issue['kind'] for issue in json.loads(mismatched_audit.read_text())['issues']},
                             {'lock-mismatch', 'font-license-mismatch', 'font-file-mismatch'})

    def test_sbom_audits_npm_modules_inlined_into_a_shared_renderer_chunk(self):
        try:
            import packaging.licenses  # noqa: F401
        except ImportError:
            self.skipTest('SBOM audit needs the offline packaging >= 24.2 dependency')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, app, electron = (root / name for name in ('source', 'app', 'electron'))
            package_names = ('fixture', '@fixture/inlined', '@fixture/main-only')
            lock = {}
            for name in package_names:
                path = f'node_modules/{name}'
                package = source / path
                package.mkdir(parents=True)
                metadata = {'name': name, 'version': '1.0.0', 'license': 'MIT'}
                (package / 'package.json').write_text(json.dumps(metadata))
                (package / 'LICENSE').write_text(f'{name} fixture license text')
                lock[path] = {'version': '1.0.0', 'license': 'MIT'}

            production = source / 'node_modules/fixture'
            inlined = 'node_modules/@fixture/inlined'
            main_only = 'node_modules/@fixture/main-only'
            lock_file = source / 'package-lock.json'
            lock_file.write_text(json.dumps({'packages': lock}))
            packaged_metadata = app / 'node_modules/fixture/package.json'
            packaged_metadata.parent.mkdir(parents=True)
            packaged_metadata.write_bytes((production / 'package.json').read_bytes())
            for base in (source / 'apps/desktop', app):
                font = base / 'assets/splash/fonts/OFL.txt'
                font.parent.mkdir(parents=True)
                font.write_text('Prompt OFL')
                font.with_name('Prompt-Regular.ttf').write_bytes(b'fixture font')
            electron.mkdir()
            for name, content in RUNTIME_NOTICES.items():
                (electron / name).write_text(content)
            manifest = write_renderer_manifest(app, {
                'index.html': {'file': 'assets/index.js', 'isEntry': True, 'imports': ['_shared.js'],
                               'css': ['assets/index.css'], 'assets': ['assets/logo.png']},
                '_shared.js': {'file': 'assets/shared.js'},
            })
            shared = manifest.parent / 'assets/shared.js'
            shared.write_text('/* contains inlined package */')
            style_name = 'assets/index.css'
            stylesheet = manifest.parent / style_name
            original_style = b'body { color: black }'
            stylesheet.write_bytes(original_style)
            logo_name = 'assets/logo.png'
            logo = manifest.parent / logo_name
            original_logo = b'fixture image'
            logo.write_bytes(original_logo)
            chunks = {'assets/index.js': [], 'assets/shared.js': [inlined]}
            inventory = write_renderer_npm_inventory(app, lock_file, chunks, [style_name], [logo_name])
            electron_inventory = write_electron_npm_inventory(app, lock_file, [main_only])
            result = type('Result', (), {'stdout': str(production) + '\n'})()

            def run(case, expected):
                output, sbom = root / f'{case}.md', root / f'{case}.json'
                args = ['desktop_notices', str(source), str(electron), str(output),
                        '--sbom', str(sbom), '--packaged-app', str(app)]
                with patch('sys.argv', args), patch.object(notices.subprocess, 'run', return_value=result):
                    self.assertEqual(notices.main(), expected)
                self.assertEqual(output.exists(), expected == 0)
                return output, json.loads(sbom.read_text())

            output, report = run('valid', 0)
            self.assertIn('@fixture/inlined fixture license text', output.read_text())
            self.assertIn('@fixture/main-only fixture license text', output.read_text())
            self.assertEqual([row['lock_path'] for row in report['packages']],
                             [inlined, main_only, 'node_modules/fixture'])
            native = report['electron_npm_inventory']
            self.assertEqual(native['chunks']['dist/electron-main.mjs']['lock_paths'], [main_only])
            self.assertEqual(set(native['chunks']), {f'dist/{name}' for name in ELECTRON_BUNDLES})
            self.assertEqual(report['renderer_npm_inventory']['stylesheets'],
                             {f'dist/{style_name}': hashlib.sha256(original_style).hexdigest()})
            self.assertEqual(report['renderer_npm_inventory']['assets'],
                             {f'dist/{logo_name}': hashlib.sha256(original_logo).hexdigest()})

            original_renderer_inventory = inventory.read_text()
            for case, expected in (
                ('modified', 'renderer-asset-mismatch'),
                ('omitted', 'renderer-asset-uninventoried'),
                ('extra', 'renderer-asset-mismatch'),
                ('traversal', 'invalid-renderer-npm-inventory'),
                ('overlap', 'invalid-renderer-npm-inventory'),
                ('legacy', 'invalid-renderer-npm-inventory'),
            ):
                with self.subTest(asset=case):
                    data = json.loads(original_renderer_inventory)
                    if case == 'modified':
                        logo.write_bytes(b'replaced image')
                    elif case == 'omitted':
                        del data['assets'][logo_name]
                    elif case == 'extra':
                        data['assets']['assets/unknown.png'] = '0' * 64
                    elif case == 'traversal':
                        data['assets']['../outside.png'] = '0' * 64
                    elif case == 'overlap':
                        data['assets'][style_name] = data['stylesheets'][style_name]
                    else:
                        data['schema_version'] = 3
                        del data['assets']
                    inventory.write_text(json.dumps(data))
                    _, rejected = run(f'asset-{case}', 1)
                    self.assertEqual([issue['kind'] for issue in rejected['issues']], [expected])
                    inventory.write_text(original_renderer_inventory)
                    logo.write_bytes(original_logo)
            self.assertEqual(report['renderer_npm_inventory']['entry_pages'], {
                f'dist/{page}': hashlib.sha256((manifest.parent / page).read_bytes()).hexdigest()
                for page in ('index.html', 'mermaid-render.html')
            })
            for page in ('index.html', 'mermaid-render.html'):
                with self.subTest(entry_page=page):
                    entry = manifest.parent / page
                    original_page = entry.read_bytes()
                    entry.write_bytes(original_page + b'\n<!-- fixture alteration -->')
                    _, rejected = run(f'changed-{page}', 1)
                    self.assertEqual(rejected['issues'], [
                        {'kind': 'renderer-entry-page-mismatch', 'path': f'dist/{page}'},
                    ])
                    entry.write_bytes(original_page)
            entry = manifest.parent / 'mermaid-render.html'
            original_page = entry.read_bytes()
            for case, expected in (
                ('missing', 'renderer-entry-page-mismatch'),
                ('linked', 'renderer-entry-page-mismatch'),
                ('omitted', 'renderer-entry-page-uninventoried'),
                ('unexpected', 'renderer-entry-page-mismatch'),
                ('legacy', 'invalid-renderer-npm-inventory'),
            ):
                with self.subTest(entry_page=case):
                    data = json.loads(original_renderer_inventory)
                    if case in ('missing', 'linked'):
                        entry.unlink()
                        if case == 'linked':
                            entry.symlink_to(manifest.parent / 'index.html')
                    elif case == 'omitted':
                        del data['entry_pages'][entry.name]
                    elif case == 'unexpected':
                        data['entry_pages']['other.html'] = '0' * 64
                    else:
                        data['schema_version'] = 2
                        del data['entry_pages']
                    inventory.write_text(json.dumps(data))
                    _, rejected = run(f'entry-page-{case}', 1)
                    self.assertEqual([issue['kind'] for issue in rejected['issues']], [expected])
                    inventory.write_text(original_renderer_inventory)
                    if case == 'linked':
                        entry.unlink()
                    entry.write_bytes(original_page)
            for case, expected in (
                ('modified', 'renderer-stylesheet-mismatch'),
                ('omitted', 'renderer-stylesheet-uninventoried'),
                ('extra', 'renderer-stylesheet-mismatch'),
                ('traversal', 'invalid-renderer-npm-inventory'),
                ('bad-digest', 'invalid-renderer-npm-inventory'),
                ('old-schema', 'invalid-renderer-npm-inventory'),
            ):
                with self.subTest(stylesheet=case):
                    data = json.loads(original_renderer_inventory)
                    if case == 'modified':
                        stylesheet.write_bytes(b'body { color: red }')
                    elif case == 'omitted':
                        del data['stylesheets'][style_name]
                    elif case == 'extra':
                        data['stylesheets']['assets/unknown.css'] = '0' * 64
                    elif case == 'traversal':
                        data['stylesheets']['../outside.css'] = '0' * 64
                    elif case == 'bad-digest':
                        data['stylesheets'][style_name] = 'not a checksum'
                    else:
                        data['schema_version'] = 1
                        del data['stylesheets']
                    inventory.write_text(json.dumps(data))
                    _, rejected = run(f'stylesheet-{case}', 1)
                    self.assertEqual([issue['kind'] for issue in rejected['issues']], [expected])
                    inventory.write_text(original_renderer_inventory)
                    stylesheet.write_bytes(original_style)

            original_inventory = electron_inventory.read_bytes()
            for case, expected in (
                ('missing', 'invalid-electron-npm-inventory'),
                ('incomplete', 'electron-chunk-uninventoried'),
                ('lock', 'electron-lock-mismatch'),
                ('unknown-package', 'electron-package-unmatched'),
                ('modified', 'electron-chunk-mismatch'),
                ('linked', 'electron-chunk-mismatch'),
            ):
                with self.subTest(electron=case):
                    data = json.loads(original_inventory)
                    preload = app / 'dist/preview-guest-preload.js'
                    original_preload = preload.read_bytes()
                    if case == 'incomplete':
                        del data['chunks'][preload.name]
                    elif case == 'lock':
                        data['package_lock_sha256'] = '0' * 64
                    elif case == 'unknown-package':
                        data['chunks']['electron-main.mjs']['lock_paths'] = ['node_modules/absent']
                    elif case == 'modified':
                        preload.write_bytes(b'/* replaced */')
                    elif case == 'linked':
                        preload.unlink()
                        preload.symlink_to(shared)
                    electron_inventory.write_text(json.dumps(data))
                    if case == 'missing':
                        electron_inventory.unlink()
                    _, rejected = run(f'electron-{case}', 1)
                    self.assertEqual([issue['kind'] for issue in rejected['issues']], [expected])
                    electron_inventory.write_bytes(original_inventory)
                    if case == 'linked':
                        preload.unlink()
                    preload.write_bytes(original_preload)

            self.assertEqual(report['renderer_npm_inventory']['chunks']['dist/assets/shared.js']['lock_paths'], [inlined])

            original_lock = lock_file.read_bytes()
            lock_file.write_bytes(original_lock + b'\n')
            _, report = run('different-lockfile', 1)
            self.assertIn({'kind': 'renderer-lock-mismatch', 'path': 'dist/renderer-npm-inventory.json'}, report['issues'])
            self.assertIn({'kind': 'electron-lock-mismatch', 'path': 'dist/electron-npm-inventory.json'}, report['issues'])
            lock_file.write_bytes(original_lock)

            meta = source / inlined / 'package.json'
            saved_metadata = meta.read_text()
            meta.write_text(json.dumps({**json.loads(saved_metadata), 'license': 'Unknown'}))
            _, report = run('unknown-license', 1)
            self.assertIn({'kind': 'unknown-license', 'path': inlined}, report['issues'])
            meta.write_text(saved_metadata)

            write_renderer_npm_inventory(app, lock_file, {**chunks, 'assets/shared.js': ['node_modules/absent']},
                                         [style_name], [logo_name])
            _, report = run('unlocked', 1)
            self.assertIn({'kind': 'renderer-package-unmatched', 'path': 'node_modules/absent'}, report['issues'])

            write_renderer_npm_inventory(app, lock_file, {'assets/index.js': []}, [style_name], [logo_name])
            _, report = run('partial', 1)
            self.assertIn({'kind': 'renderer-chunk-uninventoried', 'path': 'dist/assets/shared.js'}, report['issues'])

            write_renderer_npm_inventory(app, lock_file, chunks, [style_name], [logo_name])
            shared.write_text('/* different chunk */')
            _, report = run('altered', 1)
            self.assertIn({'kind': 'renderer-chunk-mismatch', 'path': 'dist/assets/shared.js'}, report['issues'])

            inventory.unlink()
            _, report = run('absent', 1)
            self.assertIn({'kind': 'invalid-renderer-npm-inventory', 'path': 'dist/renderer-npm-inventory.json'}, report['issues'])

    def test_sbom_checks_copied_emojibase_data_against_the_locked_package(self):
        try:
            import packaging.licenses  # noqa: F401
        except ImportError:
            self.skipTest('SBOM audit needs the offline packaging >= 24.2 dependency')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, app, electron = (root / name for name in ('source', 'app', 'electron'))
            lock_path = 'apps/desktop/node_modules/emojibase-data'
            package = source / lock_path
            package.mkdir(parents=True)
            metadata = {'name': 'emojibase-data', 'version': '16.0.3', 'license': 'MIT'}
            (package / 'package.json').write_text(json.dumps(metadata))
            (package / 'LICENSE').write_text('Emoji data license')
            (source / 'package-lock.json').write_text(json.dumps({'packages': {lock_path: metadata}}))
            shipped_package = app / 'dist/node_modules/emojibase-data'
            shipped_package.mkdir(parents=True)
            (shipped_package / 'package.json').write_text(json.dumps(metadata))
            shutil.copytree(shipped_package, source / 'apps/desktop/dist/node_modules/emojibase-data')
            write_renderer_manifest(app)
            write_renderer_npm_inventory(app, source / 'package-lock.json', {'assets/index.js': []})
            write_electron_npm_inventory(app, source / 'package-lock.json')
            for desktop in (source / 'apps/desktop', app):
                fonts = desktop / 'assets/splash/fonts'
                fonts.mkdir(parents=True)
                (fonts / 'OFL.txt').write_text('Prompt license')
                (fonts / 'Prompt-Regular.ttf').write_bytes(b'fixture font')
            electron.mkdir()
            for name in ('LICENSE.electron.txt', 'LICENSES.chromium.html'):
                (electron / name).write_text('Electron notices')
            files = {
                'en/data.json': b'[{"label":"fixture"}]',
                'en/messages.json': b'{"name":"fixture"}',
                'en/shortcodes/emojibase.json': b'{}',
            }
            copied = app / 'dist/emojibase'
            for name, data in files.items():
                for directory in (package, copied):
                    path = directory / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(data)

            def run(label):
                output, sbom = root / f'{label}-NOTICE.md', root / f'{label}-sbom.json'
                args = ['desktop_notices', str(source), str(electron), str(output),
                        '--sbom', str(sbom), '--packaged-app', str(app)]
                result = type('Result', (), {'stdout': str(package) + '\n'})()
                with patch('sys.argv', args), patch.object(notices.subprocess, 'run', return_value=result):
                    status = notices.main()
                return status, output, json.loads(sbom.read_text())

            status, output, audit = run('clean')
            self.assertEqual(status, 0)
            self.assertIn('Emoji data license', output.read_text())
            matching_assets = [row for row in audit['assets'] if row['name'] == 'emojibase-data']
            self.assertEqual(len(matching_assets), 1)
            asset, = matching_assets
            self.assertEqual((asset['lock_path'], asset['version'], asset['license']), (lock_path, '16.0.3', 'MIT'))
            self.assertEqual(asset['files'], [
                {'path': f'dist/emojibase/{name}', 'sha256': hashlib.sha256(data).hexdigest()}
                for name, data in files.items()
            ])

            (copied / 'en/data.json').write_bytes(b'[{"label":"altered"}]')
            (copied / 'en/messages.json').unlink()
            (copied / 'en/extra.json').write_bytes(b'{}')
            status, output, audit = run('altered')
            self.assertEqual(status, 1)
            self.assertFalse(output.exists())
            self.assertEqual({(issue['kind'], issue['path']) for issue in audit['issues']}, {
                ('asset-file-mismatch', 'dist/emojibase/en/data.json'),
                ('asset-file-missing', 'dist/emojibase/en/messages.json'),
                ('asset-file-unexpected', 'dist/emojibase/en/extra.json'),
            })

    def test_sbom_requires_reviewed_notices_for_renderer_fonts(self):
        try:
            import packaging.licenses  # noqa: F401
        except ImportError:
            self.skipTest('SBOM audit needs the offline packaging >= 24.2 dependency')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, app, electron = (root / name for name in ('source', 'app', 'electron'))
            package_path = 'node_modules/fixture'
            metadata = {'name': 'fixture', 'version': '1.0.0', 'license': 'MIT'}
            for tree in (source, app):
                package = tree / package_path
                package.mkdir(parents=True)
                (package / 'package.json').write_text(json.dumps(metadata))
                (package / 'LICENSE').write_text('Fixture license')
            (source / 'package-lock.json').write_text(json.dumps({'packages': {package_path: metadata}}))
            for desktop in (source / 'apps/desktop', app):
                fonts = desktop / 'assets/splash/fonts'
                fonts.mkdir(parents=True)
                (fonts / 'OFL.txt').write_text('Prompt license')
                (fonts / 'Prompt-Bold.ttf').write_bytes(b'fixture Prompt font')
            electron.mkdir()
            for name in ('LICENSE.electron.txt', 'LICENSES.chromium.html'):
                (electron / name).write_text('Electron notices')
            prompt_copy = app / 'dist/assets/Prompt-Bold-hash.ttf'
            prompt_copy.parent.mkdir(parents=True)
            prompt_copy.write_bytes(b'fixture Prompt font')
            extra = app / 'dist/assets/Other-hash.WOFF2'
            extra.write_bytes(b'fixture other font')
            extra_path = extra.relative_to(app).as_posix()
            extra_digest = hashlib.sha256(extra.read_bytes()).hexdigest()
            emitted_fonts = [path.relative_to(app / 'dist').as_posix() for path in (prompt_copy, extra)]
            write_renderer_manifest(app, {'index.html': {
                'file': 'assets/index.js', 'isEntry': True, 'assets': emitted_fonts,
            }})
            write_renderer_npm_inventory(app, source / 'package-lock.json', {'assets/index.js': []},
                                         assets=emitted_fonts)
            write_electron_npm_inventory(app, source / 'package-lock.json')

            def run(label, *options):
                output, sbom = root / f'{label}-NOTICE.md', root / f'{label}-sbom.json'
                args = ['desktop_notices', str(source), str(electron), str(output),
                        '--sbom', str(sbom), '--packaged-app', str(app), *options]
                result = type('Result', (), {'stdout': str(source / package_path) + '\n'})()
                with patch('sys.argv', args), patch.object(notices.subprocess, 'run', return_value=result):
                    status = notices.main()
                audit = json.loads(sbom.read_text()) if sbom.exists() else None
                return status, output, audit

            status, output, audit = run('unreviewed')
            self.assertEqual(status, 1)
            self.assertFalse(output.exists())
            self.assertEqual(audit['issues'], [
                {'kind': 'unreviewed-font', 'path': extra_path, 'sha256': extra_digest},
            ])
            self.assertIn(prompt_copy.relative_to(app).as_posix(),
                          [row['path'] for row in audit['assets'][0]['files']])

            license_file = root / 'other-license.txt'
            license_file.write_text('Reviewed font copyright and terms')
            manifest = root / 'font-notices.json'
            entry = {'name': 'Other', 'license': 'OFL-1.1', 'file': license_file.name,
                     'sha256': hashlib.sha256(license_file.read_bytes()).hexdigest(),
                     'fonts': {extra_path: extra_digest}}
            manifest.write_text(json.dumps([entry]))
            options = ('--font-notices', str(manifest))
            status, output, audit = run('reviewed', *options)
            self.assertEqual(status, 0)
            self.assertIn('Reviewed font copyright and terms', output.read_text())
            self.assertEqual(audit['issues'], [])
            other, = [font for font in audit['assets'] if font['name'] == 'Other']
            self.assertEqual(other['license'], 'OFL-1.1')
            self.assertEqual(other['notice_sha256'], entry['sha256'])
            self.assertEqual(other['files'], [{'path': extra_path, 'sha256': extra_digest}])

            extra.write_bytes(b'changed font')
            status, output, audit = run('changed', *options)
            self.assertEqual(status, 1)
            self.assertFalse(output.exists())
            self.assertEqual(audit['issues'], [
                {'kind': 'font-file-mismatch', 'path': extra_path,
                 'sha256': hashlib.sha256(extra.read_bytes()).hexdigest()},
                {'kind': 'renderer-asset-mismatch', 'path': extra_path},
            ])

            extra.unlink()
            status, output, audit = run('missing', *options)
            self.assertEqual(status, 1)
            self.assertFalse(output.exists())
            self.assertEqual(audit['issues'], [
                {'kind': 'font-file-missing', 'path': extra_path},
                {'kind': 'renderer-file-missing', 'path': extra_path},
            ])

            extra.symlink_to(prompt_copy)
            status, output, audit = run('linked', *options)
            self.assertEqual(status, 1)
            self.assertFalse(output.exists())
            self.assertEqual(audit['issues'], [
                {'kind': 'font-file-mismatch', 'path': extra_path},
                {'kind': 'renderer-file-missing', 'path': extra_path},
            ])

            extra.unlink()
            extra.write_bytes(b'fixture other font')
            for label, invalid in (
                ('unknown', {**entry, 'license': 'UNKNOWN'}),
                ('wrong-license-hash', {**entry, 'sha256': 'a' * 64}),
                ('unsafe-path', {**entry, 'fonts': {'../Other.woff2': extra_digest}}),
            ):
                with self.subTest(label=label):
                    manifest.write_text(json.dumps([invalid]))
                    status, output, audit = run(label, *options)
                    self.assertEqual(status, 1)
                    self.assertFalse(output.exists())
                    self.assertIsNone(audit)

    def test_declared_license_override_only_for_bound_permissive_no_license_packages(self):
        integrity = 'sha512-' + 'A' * 86 + '=='
        text = b'MIT License\n\nCopyright (c) fixture\n'

        def render(row_extra, metadata=None, locked_integrity=integrity):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                package = root / 'node_modules/fixture'
                package.mkdir(parents=True)
                (package / 'package.json').write_text(json.dumps(metadata or {'name': 'fixture', 'version': '1.0.0'}))
                (package / 'license').write_bytes(text)
                (root / 'text.md').write_bytes(text)
                row = {'name': 'fixture', 'version': '1.0.0', 'integrity': integrity,
                       'sha256': hashlib.sha256(text).hexdigest(), 'file': 'text.md', **row_extra}
                (root / 'supplements.json').write_text(json.dumps([row]))
                supplements = notices.load_supplements(root / 'supplements.json')
                lock = {'node_modules/fixture': {'version': '1.0.0', 'integrity': locked_integrity}}
                font = root / 'ofl.txt'
                font.write_text('OFL')
                return notices.render_notices([package], font, RUNTIME_NOTICES, root, lock, supplements)

        self.assertIn('Declared license: MIT (reviewed supplement override; package declares none)',
                      render({'declared_license': 'MIT'}))
        self.assertIn('Declared license: ISC\n', render(
            {'declared_license': 'MIT'}, {'name': 'fixture', 'version': '1.0.0', 'license': 'ISC'}))
        refused = {
            'no override': ({},),
            'copyleft id': ({'declared_license': 'GPL-3.0-only'},),
            'other integrity': ({'declared_license': 'MIT'}, None, 'sha512-' + 'B' * 86 + '=='),
            'declares UNLICENSED': ({'declared_license': 'MIT'},
                                    {'name': 'fixture', 'version': '1.0.0', 'license': 'UNLICENSED'}),
            'declares empty': ({'declared_license': 'MIT'}, {'name': 'fixture', 'version': '1.0.0', 'license': ''}),
            'workspace binding': ({'declared_license': 'MIT', 'integrity': None, 'workspace_path': 'a',
                                   'workspace_sha256': '0' * 64},),
        }
        for label, args in refused.items():
            with self.subTest(label=label), self.assertRaises(ValueError):
                render(*args)

    def test_sbom_excludes_only_unshipped_optional_peers(self):
        try:
            import packaging.licenses  # noqa: F401
        except ImportError:
            self.skipTest('SBOM audit needs the offline packaging >= 24.2 dependency')
        parent_path, peer_path = 'node_modules/fixture', 'node_modules/peer'
        parent = {'name': 'fixture', 'version': '1.0.0', 'license': 'MIT'}
        peer = {'name': 'peer', 'version': '3.0.0', 'license': "Standard 'no charge' license"}

        def run(peer_meta=True, extra_lock=None, setup=None, peer_at=peer_path):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                source, app, electron = (root / name for name in ('source', 'app', 'electron'))
                for tree in (source, app):
                    package = tree / parent_path
                    package.mkdir(parents=True)
                    (package / 'package.json').write_text(json.dumps(parent))
                    (package / 'LICENSE').write_text('Fixture license')
                (source / peer_at).mkdir(parents=True)
                (source / peer_at / 'package.json').write_text(json.dumps(peer))
                lock = {'apps/desktop': {'dependencies': {'fixture': '1.0.0'}},
                        parent_path: {**parent, 'peerDependencies': {'peer': '^3.0.0'},
                                      'peerDependenciesMeta': {'peer': {'optional': peer_meta}}},
                        peer_at: peer, **(extra_lock or {})}
                (source / 'package-lock.json').write_text(json.dumps({'packages': lock}))
                for desktop in (source / 'apps/desktop', app):
                    fonts = desktop / 'assets/splash/fonts'
                    fonts.mkdir(parents=True)
                    (fonts / 'OFL.txt').write_text('Prompt license')
                    (fonts / 'Prompt-Bold.ttf').write_bytes(b'fixture Prompt font')
                electron.mkdir()
                for name in ('LICENSE.electron.txt', 'LICENSES.chromium.html'):
                    (electron / name).write_text('Electron notices')
                write_renderer_manifest(app)
                chunks = {'assets/index.js': []}
                if setup:
                    setup(source, app, chunks)
                write_renderer_npm_inventory(app, source / 'package-lock.json', chunks)
                write_electron_npm_inventory(app, source / 'package-lock.json')
                output, sbom = root / 'NOTICE.md', root / 'sbom.json'
                args = ['desktop_notices', str(source), str(electron), str(output),
                        '--sbom', str(sbom), '--packaged-app', str(app)]
                listed = ''.join(f'{source / path}\n' for path in (parent_path, peer_at))
                result = type('Result', (), {'stdout': listed})()
                with patch('sys.argv', args), patch.object(notices.subprocess, 'run', return_value=result):
                    status = notices.main()
                notice = output.read_text() if output.exists() else None
                return status, notice, json.loads(sbom.read_text())

        status, notice, audit = run()
        self.assertEqual(status, 0)
        self.assertEqual(audit['issues'], [])
        self.assertEqual(audit['excluded_unshipped'], [{
            'name': 'peer', 'version': '3.0.0', 'lock_path': peer_path,
            'reason': f'optional peer only ({parent_path}); absent from packaged app and inventories'}])
        self.assertEqual([row['lock_path'] for row in audit['packages']], [parent_path])
        self.assertNotIn('peer@3.0.0', notice)

        def packaged(source, app, chunks):
            shutil.copytree(source / peer_path, app / peer_path)

        def bundled(source, app, chunks):
            chunks['assets/index.js'] = [peer_path]

        def staged(source, app, chunks):
            for tree in (source / 'apps/desktop', app):
                shutil.copytree(source / peer_path, tree / 'dist/node_modules/peer')

        flagged = {
            'packaged': ({'setup': packaged}, 'packaged-unmatched'),
            'bundled into a renderer chunk': ({'setup': bundled}, None),
            'staged next to the bundles': ({'setup': staged}, None),
            'required peer': ({'peer_meta': False}, None),
            'also a regular dependency': ({'extra_lock': {'apps/desktop': {
                'dependencies': {'fixture': '1.0.0', 'peer': '3.0.0'}}}}, None),
            'regular dependency through an npm alias': ({'peer_at': 'node_modules/alias', 'extra_lock': {
                'apps/desktop': {'dependencies': {'fixture': '1.0.0', 'alias': 'npm:peer@3.0.0'}}}}, None),
        }
        for label, (options, extra_kind) in flagged.items():
            with self.subTest(label=label):
                status, notice, audit = run(**options)
                path = options.get('peer_at', peer_path)
                self.assertEqual(status, 1)
                self.assertIsNone(notice)
                self.assertEqual(audit['excluded_unshipped'], [])
                self.assertIn({'kind': 'unknown-license', 'path': path}, audit['issues'])
                self.assertIn(path, [row['lock_path'] for row in audit['packages']])
                if extra_kind:
                    self.assertIn(extra_kind, [issue['kind'] for issue in audit['issues']])

if __name__ == '__main__':
    unittest.main()
