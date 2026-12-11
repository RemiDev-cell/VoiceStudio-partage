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

GERMAN = {'b56ff438','74c4a3a0'}
LEGACY = {'8fa0d721','f121b871','6da72fc6','c867fcac','96d03129','8d449edc'}
DIALOGUE = REPO / 'dialogues/Hans_Livia_v1'
DSP = all(importlib.util.find_spec(name) for name in ('numpy', 'scipy', 'soundfile', 'imageio_ffmpeg'))


class GermanProfiles(unittest.TestCase):
    def test_accepted_profiles_and_isolated_pair(self):
        voices = {v['id']:v for v in bundled()}
        for key in GERMAN:
            voice=voices[key]
            self.assertEqual(voice['language'],'de')
            self.assertEqual(len(voice['styles']),8)
            validate_processing(voice['postprocessing'])
        self.assertEqual(recipe_for([{'voice_id':key} for key in GERMAN],voices)['id'],'hans-livia-de-v5')
        self.assertIsNone(recipe_for([{'voice_id':'b56ff438'},{'voice_id':'51a5f653'}],voices))
        for key in GERMAN:
            voice=voices[key]
            for rule in voice['generation_overrides']:
                self.assertEqual(generation_settings(voice,rule['text'],voice['styles'][rule['style']],seed=1),rule['generation'])
                self.assertEqual(generation_settings(voice,'Ein anderer Text.',voice['styles'][rule['style']],seed=1),voice['generation']|{'seed':1})

@unittest.skipUnless(DSP, 'Audio dependencies required')
class GermanAudioReplay(unittest.TestCase):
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
                self.assertEqual(kwargs['language'], 'de')
                resolved = generation_settings(voices[row['voice_id']], text, kwargs['ref_audio'], seed=kwargs['seed'])
                self.assertEqual(resolved, row['generation'])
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
            job = dict(id='replay', status='queued', progress=0, total=len(rows), filename='Hans_Livia_dialogue_v1.txt', rows=rows)
            render(root, job, voices, root)
            self.assertEqual(job['status'], 'done', job.get('error'))
            self.assertEqual(len(calls), 8)
            output = root / job['output']
            actual, sr = sf.read(output, dtype='float32')
            approved, expected_sr = sf.read(DIALOGUE / 'reference/Hans_Livia_dialogue_v1.mp3', dtype='float32')
            self.assertEqual(sr, expected_sr)
            self.assertEqual(actual.shape, approved.shape)
            self.assertGreater(float(np.corrcoef(actual, approved)[0, 1]), .995)
            self.assertLessEqual(float(measure(output)['input_tp']), -1.5)
            accepted = read(DIALOGUE / 'reference/Hans_Livia_dialogue_v1_reperes.json')['timeline']
            for row, expected in zip(job['timeline'], accepted):
                self.assertAlmostEqual(row['start_s'], expected['start_s'], places=3)
                self.assertAlmostEqual(row['end_s'], expected['end_s'], places=3)
                self.assertEqual(row['pause_after_s'], expected['pause_after_s'])
            self.assertEqual(job['dialogue_processing']['recipe_id'], 'hans-livia-de-v5')
