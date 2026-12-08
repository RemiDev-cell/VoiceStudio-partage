import contextlib,io,json,os,pathlib,tarfile,tempfile,unittest
from unittest.mock import patch
from partage.preflight import assess
from partage.common import REPO,inside,runtime_env,write,digest,extract
from partage.catalogue import bundled,import_bundled,installed,LANGUAGES
from partage.jobs import parse_text,filename
from partage.text import chunks

class Hardware(unittest.TestCase):
    def machine(self,**changes):
        h=dict(system='Windows',architecture='amd64',ram_gib=32,free_disk_gib=100,os_version='11',gpus=[dict(index=0,name='test GPU',vram_gib=6,compute_capability='8.9',driver='600.1')]);h.update(changes);return h
    def test_windows_reference(self):
        r=assess(self.machine());self.assertEqual(r['recommended_device'],'cuda');self.assertFalse(r['errors'])
    def test_no_gpu_requires_informed_cpu_choice(self):
        r=assess(self.machine(gpus=[]));self.assertEqual(r['device_choices'],['cpu']);self.assertEqual(r['status'],'adaptation_required');self.assertTrue(r['warnings'])
    def test_small_machine_blocked(self):
        self.assertTrue(assess(self.machine(ram_gib=8))['errors']);self.assertTrue(assess(self.machine(free_disk_gib=10))['errors'])
    def test_driver_and_gpu_selection(self):
        old=dict(index=0,name='old',vram_gib=8,compute_capability='8.0',driver='520.0')
        good=dict(index=1,name='new',vram_gib=8,compute_capability='8.0',driver='600.1')
        self.assertEqual(assess(self.machine(gpus=[old]))['recommended_device'],'cpu')
        self.assertEqual(assess(self.machine(gpus=[old,good]))['cuda_device_index'],1)
    def test_apple_silicon_discloses_qualification(self):
        r=assess(self.machine(system='Darwin',architecture='arm64',os_version='14.0',gpus=[],ram_gib=16));self.assertFalse(r['errors']);self.assertIn('mps',r['device_choices']);self.assertTrue(r['warnings'])
    def test_intel_mac_and_old_macos_blocked(self):
        self.assertTrue(assess(self.machine(system='Darwin',architecture='x86_64',os_version='14.0'))['errors'])
        self.assertTrue(assess(self.machine(system='Darwin',architecture='arm64',os_version='12.6'))['errors'])
    def test_new_gpu_architecture_not_assumed_cuda_compatible(self):
        self.assertEqual(assess(self.machine(gpus=[dict(name='future',vram_gib=16,compute_capability='12.0')]))['recommended_device'],'cpu')

class Isolation(unittest.TestCase):
    def test_paths_and_environment(self):
        with tempfile.TemporaryDirectory() as folder:
            root=pathlib.Path(folder).resolve();env=runtime_env(root,3920)
            for key in ('OMNIVOICE_DATA_DIR','OMNIVOICE_CACHE_DIR','OMNIVOICE_ENGINES_DIR','OMNIVOICE_ENV_FILE','HF_HOME','HF_TOKEN_PATH','TORCH_HOME'):
                self.assertTrue(pathlib.Path(env[key]).is_relative_to(root))
            self.assertEqual(env['OMNIVOICE_PUBLIC_API_BASE'],'http://127.0.0.1:3920')
            self.assertFalse(any(root.iterdir()))
            with self.assertRaises(ValueError):inside(root,'../outside')
    def test_inherited_desktop_and_remote_settings_removed(self):
        with patch.dict(os.environ,{'OMNIVOICE_DESKTOP_CONTAINED':'1','OMNIVOICE_DESKTOP_DRAIN_FD':'123','OMNIVOICE_REMOTE_KEY':'private','HF_TOKEN':'private'}):
            env=runtime_env(REPO/'unused')
            self.assertNotIn('OMNIVOICE_DESKTOP_CONTAINED',env);self.assertNotIn('OMNIVOICE_REMOTE_KEY',env);self.assertNotIn('HF_TOKEN',env)
    def test_archive_rejects_escape_and_links(self):
        with tempfile.TemporaryDirectory() as folder:
            root=pathlib.Path(folder);archive=root/'bad.tar'
            with tarfile.open(archive,'w') as t:
                item=tarfile.TarInfo('../outside');item.size=1;t.addfile(item,io.BytesIO(b'x'))
            with self.assertRaises(ValueError):extract(archive,root/'out')
    def test_vendor_archives_match_manifest(self):
        d=json.loads((REPO/'distribution.json').read_text());items=list(d['sources'].values())+[d['frontend']]
        for item in items:self.assertEqual(digest(REPO/item['file']),item['sha256'])

class Voices(unittest.TestCase):
    def test_accepted_settings_unchanged(self):
        voices=bundled();byid={v['id']:v for v in voices}
        for key,name in [('8fa0d721','Lucy - eng'),('f121b871','John - eng')]:
            v=byid[key];self.assertEqual(v['name'],name);self.assertEqual(v['language'],'en');self.assertEqual(len(v['styles']),8)
            self.assertEqual(v['generation'],dict(exaggeration=.4,cfg_weight=.35,temperature=.65,seed=20261204))
    def test_third_language_supported_with_one_reference(self):
        import sys,types
        fake=types.ModuleType('core.db');fake.init_db=lambda:None
        with tempfile.TemporaryDirectory() as folder,patch.dict(sys.modules,{'core.db':fake}):
            root=pathlib.Path(folder);(root/'data').mkdir()
            import sqlite3
            with contextlib.closing(sqlite3.connect(root/'data/omnivoice.db')) as db,db:db.execute('CREATE TABLE voice_profiles(id TEXT PRIMARY KEY,name TEXT,language TEXT,ref_audio_path TEXT,kind TEXT,seed INTEGER,created_at REAL)')
            local={'id':'additional','name':'Profil français test','language':'fr','gender':'female','default_style':'neutre','styles':{'neutre':'local.wav'},'generation':{},'source':'local'}
            write(root/'data/shared-catalogue.json',{'voices':[local]})
            import_bundled(root);import_bundled(root)
            voices=installed(root);self.assertEqual(next(v for v in voices if v['id']=='additional'),local)
            self.assertGreaterEqual(len(voices),3)
            self.assertTrue({'fr','en','es','de','it','ja','zh'}<=LANGUAGES.keys())
    def test_parse_unicode_multiple_profiles(self):
        voices=[{'id':'one','name':'John (eng)'},{'id':'two','name':'新しい声 (jpn)'},{'id':'three','name':'Sofia (esp)'}]
        rows=parse_text('John (eng) [curieux]: Why?\n新しい声 (jpn) [reflexion]: 考えてみましょう。\nSofia (esp): Sí.',voices)
        self.assertEqual([r['voice_id'] for r in rows],['one','two','three']);self.assertEqual(rows[1]['text'],'考えてみましょう。')
    def test_profile_renames_preserve_imports_and_only_migrate_old_names(self):
        import sys,types,sqlite3
        fake=types.ModuleType('core.db');fake.init_db=lambda:None
        voices=bundled();byid={v['id']:v for v in voices}
        renames=[('6da72fc6','Luis - esp','Luis'),('c867fcac','Alicia - esp','Alicia'),('8fa0d721','Lucy - eng','Lucy (eng)'),('f121b871','John - eng','John (eng)')]
        for key,name,old in renames:
            self.assertEqual(byid[key]['name'],name)
            self.assertEqual([r['voice_id'] for r in parse_text(f'{old}: Antes.\n{name}: Ahora.',voices)],[key,key])
        self.assertEqual([r['voice_id'] for r in parse_text('Lucy: First.\nJohn: Second.',voices)],['8fa0d721','f121b871'])
        with tempfile.TemporaryDirectory() as folder,patch.dict(sys.modules,{'core.db':fake}):
            root=pathlib.Path(folder);(root/'data').mkdir()
            with contextlib.closing(sqlite3.connect(root/'data/omnivoice.db')) as db,db:
                db.execute('CREATE TABLE voice_profiles(id TEXT PRIMARY KEY,name TEXT,language TEXT,ref_audio_path TEXT,kind TEXT,seed INTEGER,created_at REAL)')
                for key,name,old in renames:
                    db.execute('INSERT INTO voice_profiles VALUES (?,?,?,?,?,?,?)',(key,old,LANGUAGES[byid[key]['language']],'keep.wav','clone',42,123.0))
            import_bundled(root);import_bundled(root)
            with contextlib.closing(sqlite3.connect(root/'data/omnivoice.db')) as db,db:
                for key,name,old in renames:
                    self.assertEqual(db.execute('SELECT * FROM voice_profiles WHERE id=?',(key,)).fetchone(),(key,byid[key]['name'],LANGUAGES[byid[key]['language']],'keep.wav','clone',42,123.0))
                db.execute('UPDATE voice_profiles SET name=? WHERE id=?',('Mon Luis personnalisé','6da72fc6'))
            import_bundled(root)
            with contextlib.closing(sqlite3.connect(root/'data/omnivoice.db')) as db:
                self.assertEqual(db.execute('SELECT name FROM voice_profiles WHERE id=?',('6da72fc6',)).fetchone()[0],'Mon Luis personnalisé')
    def test_export_name_and_path_rejection(self):
        self.assertEqual(pathlib.Path(filename('ex04_partie1_es.txt')).with_suffix('.mp3').name,'ex04_partie1_es.mp3')
        for value in ('../escape.txt','a/b.txt','C:\\bad.txt'):
            with self.assertRaises(ValueError):filename(value)
    def test_short_paragraph_preserved_long_text_complete(self):
        text='I wonder why. Let us think about it. That makes sense.';self.assertEqual(chunks(text),[text])
        text='考えてみましょう。'*100;parts=chunks(text)
        self.assertEqual(''.join(parts),text);self.assertTrue(all(len(p)<=350 for p in parts))

if __name__=='__main__':unittest.main()
