"""Run the offline Desktop verifier CLI security cases against a prepared source tree."""
import os
import subprocess
import unittest


class ReleaseManifestCliTest(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("COMMROOM_DESKTOP_SOURCE"), "set COMMROOM_DESKTOP_SOURCE to an offline prepared Desktop tree")
    def test_adversarial_manifests(self):
        result = subprocess.run(["node", "--input-type=module"], input=NODE_TEST, text=True, capture_output=True, env=os.environ.copy())
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


NODE_TEST = r'''
// Run with COMMROOM_DESKTOP_SOURCE set to an already prepared, offline Desktop tree.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { generateKeyPairSync, sign } from 'node:crypto'
import { spawnSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import path from 'node:path'

test('offline verifier rejects corrupt and old manifests without advancing state', () => {
  const source = process.env.COMMROOM_DESKTOP_SOURCE
  assert.ok(source && path.isAbsolute(source), 'set COMMROOM_DESKTOP_SOURCE to the prepared Desktop directory')
  const dir = mkdtempSync(path.join(process.cwd(), 'manifest-test-'))
  try {
    const pair = generateKeyPairSync('ed25519')
    const other = generateKeyPairSync('ed25519')
    const key = path.join(dir, 'public.pem')
    const file = path.join(dir, 'manifest.json')
    const state = path.join(dir, 'state.json')
    writeFileSync(key, pair.publicKey.export({ type: 'spki', format: 'pem' }))
    const date = days => new Date(Date.now() + days * 86400000).toISOString().replace(/\.\d{3}Z$/, 'Z')
    const payload = { schema: 1, product: 'commroom', channel: 'stable', sequence: 4, version: '1.2.0',
      issuedAt: date(-1), expiresAt: date(1), artifacts: [{ platform: 'linux-x64', name: 'app.AppImage', size: 3,
        sha256: 'a'.repeat(64), url: 'https://release.invalid/app.AppImage' }] }
    const envelope = (data, privateKey = pair.privateKey) => {
      const bytes = Buffer.from(JSON.stringify(data))
      return JSON.stringify({ payload: bytes.toString('base64url'), signature: sign(null, bytes, privateKey).toString('base64url') })
    }
    const run = () => spawnSync(process.execPath, ['--import', 'tsx', 'scripts/verify-update-manifest.ts',
      file, key, 'https://release.invalid', 'linux-x64', '1.0.0', state], { cwd: source, encoding: 'utf8' })
    const old = envelope(payload)
    writeFileSync(file, old)
    assert.equal(run().status, 0, 'initial valid manifest')
    writeFileSync(file, envelope({ ...payload, sequence: 5, version: '1.3.0' }))
    assert.equal(run().status, 0, 'advance valid manifest')
    const saved = readFileSync(state, 'utf8')
    const tampered = JSON.parse(envelope({ ...payload, sequence: 6 }))
    tampered.signature = Buffer.alloc(64).toString('base64url')
    const cases = [
      ['tampered signature', JSON.stringify(tampered)],
      ['wrong signing key', envelope({ ...payload, sequence: 6 }, other.privateKey)],
      ['truncated envelope', envelope({ ...payload, sequence: 6 }).slice(0, -8)],
      ['replayed old manifest', old],
      ['higher sequence with version downgrade', envelope({ ...payload, sequence: 6, version: '1.1.0' })],
      ['lower sequence rollback', envelope({ ...payload, sequence: 3 })],
    ]
    for (const [label, content] of cases) {
      writeFileSync(file, content)
      assert.notEqual(run().status, 0, label)
      assert.equal(readFileSync(state, 'utf8'), saved, `${label} must preserve state`)
    }
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
})

'''
