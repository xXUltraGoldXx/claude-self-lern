import os, subprocess, sys, tempfile, unittest

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKRIPT = os.path.join(WURZEL, 'self-lern')
FELDER = ['--thema', 'Flaky Test', '--schief', 'a', '--besser', 'b\nzwei', '--gut', 'c', '--merke', 'erst lesen']


class SelfLern(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.datei = os.path.join(self.tmp.name, 'sub', 'LERNEN.md')

    def lauf(self, *args, env=None):
        umgebung = {**os.environ, 'SELF_LERN_DATEI': self.datei, **(env or {})}
        return subprocess.run([sys.executable, SKRIPT, *args], env=umgebung, capture_output=True, encoding='utf-8')

    def schreibe(self, text):
        os.makedirs(os.path.dirname(self.datei), exist_ok=True)
        with open(self.datei, 'w', encoding='utf-8') as f:
            f.write(text)

    def inhalt(self):
        with open(self.datei, encoding='utf-8') as f:
            return f.read()

    def test_eintrag_haengt_nur_an(self):
        self.schreibe('# Kopf\n')
        self.assertEqual(self.lauf('eintrag', *FELDER).returncode, 0)
        self.assertEqual(self.lauf('eintrag', *FELDER).returncode, 0)
        text = self.inhalt()
        self.assertTrue(text.startswith('# Kopf\n'))
        self.assertEqual(text.count('\n## '), 2)
        self.assertIn('Besser machen: b zwei', text)

    def test_leeres_feld_schreibt_nichts(self):
        r = self.lauf('eintrag', *FELDER[:-1], '  ')
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(os.path.exists(self.datei))

    def test_lesen_filtert(self):
        self.schreibe('## 2026-01-01 10:00 · a · Cache\n- Merke: x\n## 2026-01-02 10:00 · a · Datenbank\n- Merke: y\n')
        r = self.lauf('lesen', 'daten')
        self.assertIn('Datenbank', r.stdout)
        self.assertNotIn('Cache', r.stdout)
        self.assertIn('keine Eintraege', self.lauf('lesen', 'nichts').stdout)

    def test_lesen_ohne_datei(self):
        self.assertNotEqual(self.lauf('lesen').returncode, 0)

    def test_hook_ohne_datei(self):
        r = self.lauf('hook')
        self.assertEqual(r.returncode, 0)
        self.assertIn('Noch keine Eintraege', r.stdout)

    def test_hook_nimmt_die_letzten_40(self):
        self.schreibe(''.join(f'## 2026-01-01 10:00 · a · T{i}\n- Merke: regel-{i:02d}\n' for i in range(45)))
        aus = self.lauf('hook').stdout
        self.assertNotIn('regel-04', aus)
        self.assertIn('regel-05', aus)
        self.assertIn('regel-44', aus)

    def test_hook_schreibt_utf8_auf_cp1252_konsole(self):
        self.schreibe('## 2026-01-01 10:00 · a · t\n- Merke: a → b\n')
        r = self.lauf('hook', env={'PYTHONIOENCODING': 'cp1252'})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('a → b', r.stdout)


@unittest.skipIf(os.name == 'nt', 'install.sh ist fuer Linux und macOS')
class Installation(unittest.TestCase):
    def test_install_sh(self):
        with tempfile.TemporaryDirectory() as home:
            env = {'HOME': home, 'PATH': os.environ['PATH']}
            for _ in range(2):
                r = subprocess.run(['sh', os.path.join(WURZEL, 'install.sh')], env=env, capture_output=True, encoding='utf-8')
                self.assertEqual(r.returncode, 0, r.stderr)
            ziel = os.path.join(home, '.local', 'bin', 'self-lern')
            self.assertTrue(os.access(ziel, os.X_OK))
            self.assertTrue(os.path.isfile(os.path.join(home, '.claude', 'skills', 'self-lern', 'SKILL.md')))
            self.assertFalse(os.path.exists(os.path.join(home, '.claude', 'settings.json')))
            self.assertIn(f'{ziel}\\" hook', r.stdout)


if __name__ == '__main__':
    unittest.main()
