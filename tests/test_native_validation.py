import hashlib,json,os,pathlib,shutil,subprocess,sys,tarfile,tempfile,unittest
from partage.common import REPO
from installer.native_validation_report import build,EXPECTED,NAMES

def fixture(raw,native=True):
    raw.mkdir();cases=[]
    for name,ids in zip(NAMES,[['f121b871','8fa0d721'],['6da72fc6','c867fcac'],['96d03129','8d449edc']]):
        audio=raw/(name+'.mp3');audio.write_bytes(b'SYNTHETIC TEST FIXTURE - NOT AN AUDIO VALIDATION')
        (raw/(name+'.txt')).write_text('Fixed test text')
        cases.append(dict(name=name,voice_ids=ids,sha256=hashlib.sha256(audio.read_bytes()).hexdigest(),metrics={'duration_s':5},elapsed_s=10))
    data=dict(success=True,device='cuda',container=not native,wsl_kernel=not native,server_stopped=True,observed_peak_gpu_memory_mib=4000,
              torch_probe={'tensor_device':'cuda:0','cuda_version':'12.4','private_path':'MUST_NOT_SHARE'},cases=cases,
              hardware={'hardware':{'destination':'/home/private/person','gpus':[{'name':'NVIDIA','uuid':'MUST_NOT_SHARE'}]}})
    (raw/'result.json').write_text(json.dumps(data));(raw/'.env').write_text('MUST_NOT_SHARE');(raw/'database.db').write_text('MUST_NOT_SHARE')
    return data

class NativeReports(unittest.TestCase):
    def test_complete_native_report_copies_only_allowlisted_results(self):
        with tempfile.TemporaryDirectory() as name:
            root=pathlib.Path(name);raw=root/'raw';fixture(raw)
            result=build(raw,root/'send','complete','success',0)
            self.assertTrue(result['audio_validation']);self.assertEqual({i for c in result['cases'] for i in c['voice_ids']},set(EXPECTED))
            text=(root/'send/rapport_validation.json').read_text();self.assertNotIn('MUST_NOT_SHARE',text);self.assertNotIn('/home/private',text)
            self.assertFalse((root/'send/.env').exists());self.assertFalse((root/'send/database.db').exists())
            self.assertEqual(len(list((root/'send').glob('*.mp3'))),3)
    def test_wsl_and_corrupt_audio_cannot_pass_native_validation(self):
        for native,corrupt in [(False,False),(True,True)]:
            with tempfile.TemporaryDirectory() as name:
                root=pathlib.Path(name);fixture(root/'raw',native)
                if corrupt:(root/'raw'/(NAMES[0]+'.mp3')).write_bytes(b'changed')
                result=build(root/'raw',root/'send','complete','success',0)
                self.assertFalse(result['audio_validation']);self.assertEqual(result['status'],'incomplete')
    def test_failed_or_interrupted_run_keeps_partial_results_without_passing(self):
        with tempfile.TemporaryDirectory() as name:
            root=pathlib.Path(name);data=fixture(root/'raw');data['cases']=data['cases'][:1];data['success']=False
            (root/'raw/result.json').write_text(json.dumps(data))
            result=build(root/'raw',root/'send','generation','interrupted',130)
            self.assertFalse(result['audio_validation']);self.assertEqual(len(result['cases']),1)

@unittest.skipUnless(sys.platform.startswith('linux') and not pathlib.Path('/.dockerenv').exists(),'Native Linux shell orchestration runs on Ubuntu CI')
class NativeShell(unittest.TestCase):
    def prepare(self,root,mode='success'):
        repo=root/'depot';repo.mkdir();(repo/'installer').mkdir()
        shutil.copyfile(REPO/'Tester-Linux-NVIDIA.sh',repo/'Tester-Linux-NVIDIA.sh')
        shutil.copyfile(REPO/'installer/native_validation_report.py',repo/'installer/native_validation_report.py')
        installer='''#!/usr/bin/env bash
set -euo pipefail
if [[ "$*" == *--diagnostic-only* ]]; then
  echo 'Diagnostic fixture'; [[ "${FIXTURE_MODE}" != blocked ]]; exit
fi
read -r answer; [[ "$answer" == INSTALLER ]]
echo 'PRIVATE INSTALLATION LOG MUST_NOT_SHARE'
[[ "$FIXTURE_MODE" != failure ]] || exit 13
mkdir -p "$VOICE_SHARED_HOME/envs/backend/bin"
ln -s "$FIXTURE_PYTHON" "$VOICE_SHARED_HOME/envs/backend/bin/python"
echo '{}' > "$VOICE_SHARED_HOME/installation.json"
'''
        (repo/'Installer-Linux.sh').write_text(installer)
        generator="""import argparse,json,pathlib,hashlib
p=argparse.ArgumentParser();p.add_argument('--root');p.add_argument('--output');p.add_argument('--device');p.add_argument('--require-native',action='store_true');a=p.parse_args();assert a.require_native and a.device=='cuda'
out=pathlib.Path(a.output);out.mkdir(exist_ok=True);cases=[]
for name,ids in zip(NAMES,[['f121b871','8fa0d721'],['6da72fc6','c867fcac'],['96d03129','8d449edc']]):
 audio=out/(name+'.mp3');audio.write_bytes(b'SYNTHETIC FIXTURE');(out/(name+'.txt')).write_text('Fixture')
 cases.append(dict(name=name,voice_ids=ids,sha256=hashlib.sha256(audio.read_bytes()).hexdigest(),metrics={'duration_s':5},elapsed_s=10))
(out/'result.json').write_text(json.dumps(dict(success=True,device='cuda',container=False,wsl_kernel=False,server_stopped=True,observed_peak_gpu_memory_mib=4000,torch_probe={'tensor_device':'cuda:0'},cases=cases)))
""".replace('zip(NAMES,','zip('+repr(NAMES)+',')
        (repo/'installer/qualify_linux_audio.py').write_text(generator)
        home=root/'home avec espace';home.mkdir();original=root/'instance personnelle';original.mkdir();(original/'keep.txt').write_text('preserve')
        env=dict(os.environ,HOME=str(home),VOICE_SHARED_HOME=str(original),FIXTURE_PYTHON=sys.executable,FIXTURE_MODE=mode)
        env.pop('WSL_INTEROP',None);env.pop('WSL_DISTRO_NAME',None)
        return repo,home,original,env
    def run_case(self,root,mode='success',answer='TESTER\n',args=()):
        repo,home,original,env=self.prepare(root,mode)
        result=subprocess.run(['bash',str(repo/'Tester-Linux-NVIDIA.sh'),*args],input=answer,text=True,capture_output=True,env=env,timeout=30)
        self.assertEqual(list(original.iterdir()),[original/'keep.txt']);self.assertEqual((original/'keep.txt').read_text(),'preserve')
        return result,home
    def test_single_command_creates_archive_with_all_voices_and_no_private_logs(self):
        with tempfile.TemporaryDirectory() as name:
            result,home=self.run_case(pathlib.Path(name));self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            archives=list((home/'VoiceStudio-validations').glob('*.tar.gz'));self.assertEqual(len(archives),1)
            with tarfile.open(archives[0]) as archive:
                names=archive.getnames();self.assertEqual(sum(n.endswith('.mp3') for n in names),3)
                report=json.load(archive.extractfile('./rapport_validation.json'));self.assertTrue(report['audio_validation'])
                self.assertFalse(any('journal' in n or n.endswith('.db') or n.endswith('.env') for n in names))
                for n in names:
                    member=archive.getmember(n)
                    if member.isfile():self.assertNotIn(b'MUST_NOT_SHARE',archive.extractfile(member).read())
    def test_blocked_and_installation_failure_produce_failure_archives(self):
        for mode,expected in [('blocked',2),('failure',13)]:
            with tempfile.TemporaryDirectory() as name:
                result,home=self.run_case(pathlib.Path(name),mode);self.assertEqual(result.returncode,expected,result.stdout+result.stderr)
                with tarfile.open(next((home/'VoiceStudio-validations').glob('*.tar.gz'))) as archive:
                    report=json.load(archive.extractfile('./rapport_validation.json'));self.assertFalse(report['audio_validation'])
    def test_declined_installation_creates_no_test_instance(self):
        with tempfile.TemporaryDirectory() as name:
            result,home=self.run_case(pathlib.Path(name),answer='NON\n');self.assertEqual(result.returncode,0)
            self.assertEqual(list(home.iterdir()),[])
    def test_diagnostic_only_does_not_install_or_claim_audio_success(self):
        with tempfile.TemporaryDirectory() as name:
            result,home=self.run_case(pathlib.Path(name),args=('--diagnostic-only',));self.assertEqual(result.returncode,0)
            self.assertFalse(list((home/'VoiceStudio-tests-nvidia').glob('*/instance')))
            with tarfile.open(next((home/'VoiceStudio-validations').glob('*.tar.gz'))) as archive:
                report=json.load(archive.extractfile('./rapport_validation.json'));self.assertEqual(report['status'],'diagnostic_only');self.assertFalse(report['audio_validation'])
