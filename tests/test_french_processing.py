import contextlib
import copy
import hashlib
import importlib.util
import pathlib
import sqlite3
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

from partage.common import REPO, read, write
from partage.catalogue import bundled, import_bundled, installed
from partage.dialogue import recipe_for, pause_for
from partage.generation import generation_settings
from partage.voice_processing import validate_processing

FRENCH = {'51a5f653', '806f8426'}
LEGACY = {'8fa0d721','f121b871','6da72fc6','c867fcac','96d03129','8d449edc'}
DIALOGUE = REPO / 'dialogues/Pierre_Sophie_V5_v1'
DSP = all(importlib.util.find_spec(name) for name in ('numpy', 'scipy', 'soundfile', 'imageio_ffmpeg'))


class FrenchProfiles(unittest.TestCase):
    def setUp(self):
        self.voices = {voice['id']: voice for voice in bundled()}

    def test_profiles_and_only_french_postprocessing_are_preserved(self):
        self.assertTrue(FRENCH <= self.voices.keys())
        for key, name in [('51a5f653', 'Pierre - fr'), ('806f8426', 'Sophie - fr')]:
            voice = self.voices[key]
            self.assertEqual((voice['name'], voice['language']), (name, 'fr'))
            self.assertEqual(len(voice['styles']), 8)
            self.assertEqual(voice['generation'], dict(exaggeration=.4, cfg_weight=.35, temperature=.65, seed=20261204))
            validate_processing(voice['postprocessing'])
            self.assertEqual(set(voice['postprocessing']['equalization_by_style']), {'curieux', 'reflexion', 'satisfaction'})
        for key, voice in self.voices.items():
            if key in LEGACY:
                self.assertNotIn('postprocessing', voice)

    def test_import_keeps_processing_and_unrelated_local_voice(self):
        fake = types.ModuleType('core.db')
        fake.init_db = lambda: None
        with tempfile.TemporaryDirectory() as folder, patch.dict(sys.modules, {'core.db': fake}):
            root = pathlib.Path(folder)
            (root / 'data').mkdir()
            with contextlib.closing(sqlite3.connect(root / 'data/omnivoice.db')) as db, db:
                db.execute('CREATE TABLE voice_profiles(id TEXT PRIMARY KEY,name TEXT,language TEXT,ref_audio_path TEXT,kind TEXT,seed INTEGER,created_at REAL)')
            local = dict(id='my-local', name='Ma voix', source='local', language='fr', gender='female',
                         default_style='neutre', styles={'neutre': 'local.wav'}, generation={})
            write(root / 'data/shared-catalogue.json', {'voices': [local]})
            import_bundled(root)
            import_bundled(root)
            actual = {v['id']: v for v in installed(root)}
            self.assertEqual(actual['my-local'], local)
            for key in FRENCH:
                self.assertEqual(actual[key]['postprocessing'], self.voices[key]['postprocessing'])

    def test_pair_selected_by_ids_without_cross_applying_other_recipes(self):
        rows = [{'voice_id': key} for key in sorted(FRENCH)]
        recipe = recipe_for(rows, self.voices)
        self.assertEqual(recipe['id'], 'pierre-sophie-fr-v5')
        self.assertEqual(recipe_for(rows[::-1], self.voices), recipe)
        self.assertIsNone(recipe_for(rows[:1], self.voices))
        self.assertIsNone(recipe_for(rows + [{'voice_id': '8fa0d721'}], self.voices))
        spanish = recipe_for([{'voice_id': '6da72fc6'}, {'voice_id': 'c867fcac'}], self.voices)
        self.assertEqual(spanish['volume_alignment']['method'], 'match_to_quietest_integrated_lufs')

    def test_every_accepted_dialogue_pause_is_recovered(self):
        rows = read(DIALOGUE / 'reference/Pierre_Sophie_dialogue_V5_v1_reperes.json')['timeline']
        recipe = recipe_for(rows, self.voices)
        for i, row in enumerate(rows):
            following = rows[i + 1] if i + 1 < len(rows) else None
            actual = pause_for(recipe, row['style'], following['style'] if following else None,
                               row['voice_id'], following['voice_id'] if following else None)
            self.assertEqual(actual, row['pause_after_s'])
        self.assertEqual(pause_for(recipe, 'neutre', 'amusement'), .24)

    def test_sophie_exception_is_limited_to_its_text_and_reference(self):
        voice = self.voices['806f8426']
        rule = voice['generation_overrides'][0]
        self.assertEqual(generation_settings(voice, rule['text'], voice['styles']['reflexion'], seed=7), rule['generation'])
        self.assertEqual(generation_settings(voice, 'Un autre texte.', voice['styles']['reflexion'], seed=7), voice['generation'] | {'seed': 7})
        with tempfile.TemporaryDirectory() as folder:
            changed = pathlib.Path(folder) / 'changed.wav'
            changed.write_bytes(b'different recording')
            altered = copy.deepcopy(voice)
            altered['styles']['reflexion'] = str(changed)
            self.assertEqual(generation_settings(altered, rule['text'], changed, seed=7), voice['generation'] | {'seed': 7})


@unittest.skipUnless(DSP, 'Native audio dependencies are tested after installation in CI')
class FrenchAudioReplay(unittest.TestCase):
    def test_legacy_profiles_keep_the_original_audio_path(self):
        from partage.audio import process_voice_segment
        sentinel = object()
        with patch('partage.audio.process_segment', return_value=sentinel) as old:
            for voice in bundled():
                if voice['id'] in LEGACY:
                    self.assertIs(process_voice_segment([0], voice, 'curieux'), sentinel)
            self.assertEqual(old.call_count, 6)

    def test_gain_is_recalculated_for_a_changed_input_level(self):
        import numpy as np
        import soundfile as sf
        from partage.audio import process_voice_segment, measure
        voice = next(v for v in bundled() if v['id'] == '806f8426')
        plan = read(DIALOGUE / 'reference_validee/plan.json')
        raw, sr = sf.read(DIALOGUE / plan[1]['file'], dtype='float32')
        reference = process_voice_segment(raw, voice, 'reflexion', sr)
        quieter = process_voice_segment(raw * .25, voice, 'reflexion', sr)
        with tempfile.TemporaryDirectory() as folder:
            for i, audio in enumerate((reference, quieter)):
                path = pathlib.Path(folder) / f'{i}.wav'
                sf.write(path, audio, sr, subtype='FLOAT')
                self.assertLessEqual(abs(float(measure(path)['input_i']) + 20), .2)

    def test_real_shared_job_replays_the_accepted_dialogue(self):
        import numpy as np
        import soundfile as sf
        from partage.jobs import render
        from partage.audio import measure
        plan = read(DIALOGUE / 'reference_validee/plan.json')
        voices = {v['id']: v for v in bundled()}

        class Wave:
            def __init__(self, value): self.value = value
            def squeeze(self): return self
            def numpy(self): return self.value

        calls = []

        class Backend:
            def generate_raw(inner, text, **kwargs):
                row = plan[len(calls)]
                self.assertEqual(text, row['text'])
                self.assertEqual(kwargs['language'], 'fr')
                self.assertEqual(kwargs['seed'], row['seed'])
                self.assertEqual(hashlib.sha256(pathlib.Path(kwargs['ref_audio']).read_bytes()).hexdigest(), row['reference_sha256'])
                calls.append(row['index'])
                return Wave(sf.read(DIALOGUE / row['file'], dtype='float32')[0])

        fake = types.ModuleType('services.tts_backend')
        fake.get_engine_instance_for = lambda name: Backend()
        package = types.ModuleType('services')
        package.__path__ = []
        with tempfile.TemporaryDirectory() as folder, patch.dict(sys.modules, {'services': package, 'services.tts_backend': fake}):
            root = pathlib.Path(folder)
            rows = [{key: row[key] for key in ('voice_id', 'style', 'text')} for row in plan]
            job = dict(id='replay', status='queued', progress=0, total=len(rows), filename='Pierre_Sophie_dialogue_V5_v1.txt', rows=rows)
            render(root, job, voices, root)
            self.assertEqual(job['status'], 'done', job.get('error'))
            self.assertEqual(len(calls), 8)
            output = root / job['output']
            actual, sr = sf.read(output, dtype='float32')
            approved, expected_sr = sf.read(DIALOGUE / 'reference/Pierre_Sophie_dialogue_V5_v1.mp3', dtype='float32')
            self.assertEqual(sr, expected_sr)
            self.assertEqual(actual.shape, approved.shape)
            self.assertGreater(float(np.corrcoef(actual, approved)[0, 1]), .995)
            self.assertLessEqual(float(measure(output)['input_tp']), -1.5)
            accepted = read(DIALOGUE / 'reference/Pierre_Sophie_dialogue_V5_v1_reperes.json')['timeline']
            for row, expected in zip(job['timeline'], accepted):
                self.assertAlmostEqual(row['start_s'], expected['start_s'], places=3)
                self.assertAlmostEqual(row['end_s'], expected['end_s'], places=3)
                self.assertEqual(row['pause_after_s'], expected['pause_after_s'])
            self.assertEqual(job['dialogue_processing']['recipe_id'], 'pierre-sophie-fr-v5')


if __name__ == '__main__':
    unittest.main()
