import ast
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from release_updates import check_latest, configured_repository, version_tuple
from source_integrity import function_digests


class Response(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *args): self.close()


class ReleaseTests(unittest.TestCase):
    def opener(self, data):
        def call(request, timeout):
            self.assertTrue(request.full_url.startswith('https://api.github.com/repos/'))
            self.assertEqual(timeout, 10)
            return Response(json.dumps(data).encode())
        return call

    def test_semantic_version_comparison(self):
        self.assertGreater(version_tuple('v1.10.0'), version_tuple('1.2.0'))
        for invalid in ('latest','v1.0','1.0.0-rc1','1.0.0+foo','01.0.0'):
            with self.assertRaises(ValueError): version_tuple(invalid)

    def test_new_release_uses_official_page(self):
        result = check_latest('owner/FischPull','1.0.0',self.opener(
            dict(tag_name='v1.0.1',html_url='https://untrusted.example/install')))
        self.assertTrue(result['newer'])
        self.assertEqual(result['url'],'https://github.com/owner/FischPull/releases/latest')

    def test_no_upgrade_for_same_or_older(self):
        for tag in ('v1.0.0','v0.9.0'):
            self.assertFalse(check_latest('owner/repo','1.0.0',self.opener(dict(tag_name=tag)))['newer'])

    def test_refuses_unsafe_repository_and_prerelease(self):
        for name in ('https://example.com/repo','../repo','owner/repo/extra','owner/repo?token=x'):
            with self.assertRaises(ValueError):check_latest(name,'1.0.0',lambda *a,**k:self.fail('Invalid repository reached the network'))
        with self.assertRaises(ValueError):
            check_latest('owner/repo','1.0.0',self.opener(dict(tag_name='v1.1.0',prerelease=True)))

    def test_response_is_bounded(self):
        with self.assertRaises(ValueError):
            check_latest('owner/repo','1.0.0',lambda *a,**k:Response(b' '*(1024*1024+1)))

    def test_source_functions_unchanged(self):
        expected=json.loads((ROOT/'SOURCE_PROVENANCE.json').read_text(encoding='utf-8'))['function_digests']
        for name, digests in expected.items():
            actual=function_digests((ROOT/'src'/(name+'.py')).read_text(encoding='utf-8'))
            self.assertEqual(actual,digests,name)

    def test_userdata_outside_program_and_migration(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {'LOCALAPPDATA':folder}):
            spec=importlib.util.spec_from_file_location('test_paths',ROOT/'src'/'app_paths.py')
            paths=importlib.util.module_from_spec(spec);spec.loader.exec_module(paths)
            legacy=Path(folder)/'FischPullApp';legacy.mkdir()
            (legacy/'fisch_settings.json').write_text('{"delay_ms":200}')
            (legacy/'fisch_panel_settings.json').write_text('invalid json')
            (legacy/'fisch_result_caught.png').write_bytes(b'example calibration')
            (legacy/'unrelated.py').write_text('do not copy')
            self.assertEqual(paths.DATA_DIR,Path(folder)/'FischPull')
            self.assertEqual(set(paths.migrate_legacy()),{'fisch_settings.json','fisch_result_caught.png'})
            settings=paths.DATA_DIR/'fisch_settings.json';settings.write_text('{"delay_ms":300}')
            paths.migrate_legacy();self.assertEqual(json.loads(settings.read_text())['delay_ms'],300)
            self.assertFalse((paths.DATA_DIR/'unrelated.py').exists())
            self.assertTrue((legacy/'fisch_settings.json').exists())


if __name__=='__main__':unittest.main()
