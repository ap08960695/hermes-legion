"""Owner 2026-11-30: no Codex by default. Shipped defaults select Claude; Web lanes are retired.

Codex and Web profile templates stay registered (opt-in alternates, never preferred) so existing
installed profiles and exported bundles keep working; only what the kit selects by default changes.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODEX = re.compile(r'openai-codex|chatgpt-web|\bgpt-[0-9]', re.I)


def load(rel):
    return json.loads((ROOT / rel).read_text())


class ClaudeDefaults(unittest.TestCase):
    def test_default_team_is_claude_only(self):
        team = load('examples/team.small.json')
        self.assertIsNone(CODEX.search(json.dumps(team)))
        self.assertEqual({p['provider'] for p in team['profiles']}, {'anthropic'})
        self.assertIsNone(CODEX.search((ROOT / 'examples/models.small.synthetic.json').read_text()))

    def test_full_team_prefers_claude_for_every_role(self):
        by_role = {}
        for p in load('examples/team.full.json')['profiles']:
            by_role.setdefault(p['role'], []).append(p)
        for role, profiles in by_role.items():
            best = min(profiles, key=lambda p: (p['priority'], p['id']))
            self.assertEqual(best['provider'], 'anthropic', role)
            for p in profiles:
                if p['provider'] != 'anthropic':
                    self.assertGreater(p['priority'], best['priority'], p['id'])

    def test_web_lanes_are_never_preferred(self):
        full = load('examples/team.full.json')['profiles']
        native = [p['priority'] for p in full if not p['id'].endswith('-web')]
        for p in full:
            if p['id'].endswith('-web'):
                self.assertGreater(p['priority'], max(native), p['id'])

    def test_planner_and_role_fragments_are_claude(self):
        cfg = load('profiles/native/legion-strategist.config.example.json')
        self.assertEqual(cfg['model']['provider'], 'anthropic')
        for name in ['developer-think', 'developer-action']:
            wf = load(f'examples/native/{name}.fragment.json')['bot_workflow']
            self.assertEqual(wf['family'], 'claude')
            self.assertIsNone(CODEX.search(wf['counterpart']))

    def test_routing_text_has_no_web_first_rule(self):
        for rel in ['profiles/legatus/SOUL.md', 'profiles/scout/SOUL.md',
                    'skills/role-based-routing/SKILL.md']:
            text = (ROOT / rel).read_text()
            self.assertNotRegex(text, r'(?i)suitable (ready )?Web (bots|specialist)', rel)
            self.assertNotRegex(text, r'(?i)text or Web lane', rel)


if __name__ == '__main__':
    unittest.main()
