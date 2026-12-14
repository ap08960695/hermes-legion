"""Run the packaged Linux fixture's launch block against a synthetic bridge."""
import json
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches/stable-full/0001-stable-full.patch"
LAUNCHER = "apps/desktop/electron/pet-overlay-linux-fixture/launch.mjs"
NODE = shutil.which("node")
PROBE = r"""
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const [backend, result] = process.argv.slice(1);
const window = {};
const report = { calls: [], events: [], waits: 0, publishes: 0, error: null };
const ctx = {
  assert, backend, supported: backend === 'x11', openCount: 0, overlay: null,
  log: name => report.events.push(name),
  measure: async () => ({}),
  publish: async () => { ++report.publishes; },
  sleep: async () => {},
  geometry: async () => ({ pets: [] }),
  waitFor: async (name, predicate) => {
    ++report.waits;
    if (!await predicate()) throw new Error('unready: ' + name);
  },
};
const open = async request => {
  report.calls.push(request);
  if (request.kind !== 'characters' || result === 'reject') return { ok: false };
  ++ctx.openCount;
  ctx.overlay = { getBounds: () => request.bounds };
  window.fixtureOverlayReady = true;
  return { ok: true, bounds: request.bounds };
};
ctx.backdrop = { webContents: { executeJavaScript: source => vm.runInNewContext(
  source, { window, hermesDesktop: { petOverlay: { open } } }
) } };
try {
  await vm.runInNewContext('(async () => {\n' + fs.readFileSync(0, 'utf8') + '\n})()', ctx);
} catch (error) {
  report.error = error.message;
}
console.log(JSON.stringify({ ...report, openCount: ctx.openCount }));
"""


@unittest.skipUnless(NODE, "Node is required for the Electron fixture contract")
class LinuxCharacterFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        marker = f"diff --git a/{LAUNCHER} b/{LAUNCHER}\n"
        section = PATCH.read_text(encoding="utf-8").split(marker, 1)[1]
        section = section.partition("\ndiff --git ")[0]
        lines = section.splitlines()
        source = "\n".join(line[1:] for line in lines
                           if line.startswith("+") and not line.startswith("+++ "))
        start = '  log("capability", supported);'
        stop = "  const positions = Array.from"
        cls.launch = start + source.split(start, 1)[1].split(stop, 1)[0]

    def probe(self, backend, result="accept"):
        run = subprocess.run(
            [NODE, "--input-type=module", "-e", PROBE, backend, result],
            input=self.launch, text=True, capture_output=True, check=True, timeout=10,
        )
        return json.loads(run.stdout)

    def assert_open_request(self, outcome):
        self.assertEqual(outcome["calls"], [{
            "kind": "characters", "screen": True,
            "bounds": {"x": 100, "y": 150, "width": 220, "height": 220},
        }])

    def test_x11_opens_and_waits_for_the_ready_document(self):
        outcome = self.probe("x11")
        self.assertIsNone(outcome["error"])
        self.assert_open_request(outcome)
        self.assertEqual(outcome["events"], ["capability", "baseline"])
        self.assertEqual((outcome["openCount"], outcome["waits"]), (1, 1))

    def test_wayland_checks_the_bounded_overlay(self):
        outcome = self.probe("wayland")
        self.assertIsNone(outcome["error"])
        self.assert_open_request(outcome)
        self.assertEqual(outcome["events"], ["capability", "native-wayland-guard"])
        self.assertEqual((outcome["openCount"], outcome["publishes"], outcome["waits"]), (1, 1, 0))

    def test_rejected_open_stops_before_readiness_or_publication(self):
        for backend in ("x11", "wayland"):
            with self.subTest(backend=backend):
                outcome = self.probe(backend, "reject")
                self.assertEqual(outcome["error"].splitlines()[0],
                                 "Character overlay open request was rejected")
                self.assert_open_request(outcome)
                self.assertEqual((outcome["openCount"], outcome["waits"], outcome["publishes"]), (0, 0, 0))
