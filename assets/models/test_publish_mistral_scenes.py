"""Publication integrity checks: python3 -m unittest discover -s assets/models."""
import hashlib
import json
from pathlib import Path
import struct
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCENES = (
    'desert_relay', 'reactor_terraces', 'orbital_gate',
    'ice_array', 'canyon_habitat', 'ocean_launch',
)


class PublishedScenesTest(unittest.TestCase):
    def test_six_new_sheets_are_published_and_referenced(self):
        post = (ROOT / 'src/content/blog/trying-mistral-5.mdx').read_text()
        self.assertEqual(post.count('![Four studio views'), 6)
        for scene in SCENES:
            with self.subTest(scene=scene):
                slug = scene.replace('_', '-')
                url = f'/assets/images/blog/trying-mistral-5/{slug}.png'
                self.assertIn(f']({url})', post)
                published = (ROOT / 'public' / url.lstrip('/')).read_bytes()
                sheet = ROOT / 'reports/blender' / f'mistral_{scene}' / 'turntable.png'
                self.assertEqual(published, sheet.read_bytes())
                self.assertEqual(published[:8], b'\x89PNG\r\n\x1a\n')
                self.assertEqual(struct.unpack('>II', published[16:24]), (1024, 1024))
        self.assertIn('image: "/assets/images/blog/trying-mistral-5/desert-relay.png"', post)
        self.assertNotIn('](/assets/images/blog/trying-mistral-5/wind-observatory.png)', post)
        self.assertNotIn('](/assets/images/blog/trying-mistral-5/spiral-pavilion.png)', post)

    def test_manifests_match_sources_and_export_roundtrips(self):
        for scene in SCENES:
            with self.subTest(scene=scene):
                name = f'mistral_{scene}'
                folder = ROOT / 'assets/models' / name
                manifest = json.loads((folder / f'{name}.asset.json').read_text())
                source = (folder / f'{name}.py').read_bytes()
                self.assertEqual(manifest['source_sha256'], hashlib.sha256(source).hexdigest())
                self.assertEqual(manifest['up'], '+Y')
                self.assertEqual(manifest['units'], 'm')
                self.assertEqual(manifest['collision'], 'none')
                self.assertEqual(manifest['animations'], [])
                budget = 20000 if scene in SCENES[:2] else 5000
                self.assertLessEqual(manifest['triangles'], budget)
                self.assertGreater((folder / f'{name}.glb').stat().st_size, 0)
                report = ROOT / 'reports/blender' / name / 'export.json'
                exported = json.loads(report.read_text())
                self.assertEqual(exported['before'], exported['after'])
                self.assertEqual(manifest['triangles'], exported['before']['triangles'])


if __name__ == '__main__':
    unittest.main()
