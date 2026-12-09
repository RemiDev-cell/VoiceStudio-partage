import json,os,pathlib,subprocess,sys,tempfile,unittest
from unittest.mock import patch
from partage.common import REPO
from partage.install import torch_requirements
from partage.preflight import assess,physical_memory

class LinuxHardware(unittest.TestCase):
    def machine(self,**changes):
        h=dict(system='Linux',architecture='x86_64',os_version='test',ram_gib=32,free_disk_gib=100,
               libc_name='glibc',libc_version='2.35',gpus=[]);h.update(changes);return h
    def test_linux_cpu_is_explicit_and_slow(self):
        r=assess(self.machine());self.assertFalse(r['errors']);self.assertEqual(r['device_choices'],['cpu']);self.assertTrue(r['warnings'])
    def test_linux_cuda_checks_driver_memory_and_architecture(self):
        gpu=dict(index=2,name='NVIDIA',vram_gib=6,compute_capability='8.9',driver='550.54.14')
        r=assess(self.machine(gpus=[gpu]));self.assertEqual(r['recommended_device'],'cuda');self.assertEqual(r['cuda_device_index'],2)
        for update in (dict(driver='550.40'),dict(vram_gib=4),dict(compute_capability='12.0'),dict(driver='N/A')):
            self.assertEqual(assess(self.machine(gpus=[gpu|update]))['device_choices'],['cpu'])
    def test_unsupported_linux_stops_before_installation(self):
        for changes in (dict(architecture='aarch64'),dict(architecture='i686'),dict(libc_name='musl'),dict(libc_version='2.27'),dict(ram_gib=8),dict(free_disk_gib=10)):
            self.assertTrue(assess(self.machine(**changes))['errors'])
    def test_container_memory_limit_is_used(self):
        with patch('partage.preflight.platform.system',return_value='Linux'),patch('partage.preflight.os.sysconf',side_effect=lambda name:4096 if name=='SC_PAGE_SIZE' else 16*1024*1024,create=True),patch('pathlib.Path.read_text',side_effect=['8589934592','max']):
            self.assertEqual(physical_memory(),8)
    def test_linux_torch_indexes_match_the_selected_device(self):
        self.assertEqual(torch_requirements('2.6.0','cuda','Linux')[-1],'https://download.pytorch.org/whl/cu124')
        self.assertEqual(torch_requirements('2.6.0','cpu','Linux')[-1],'https://download.pytorch.org/whl/cpu')
        self.assertEqual(torch_requirements('2.8.0','cpu','Windows')[-1],'https://download.pytorch.org/whl/cpu')
        self.assertEqual(torch_requirements('2.8.0','mps','Darwin'),['torch==2.8.0','torchaudio==2.8.0'])
    def test_linux_bootstrap_matches_pinned_manifest(self):
        entry=json.loads((REPO/'distribution.json').read_text(encoding='utf-8'))['uv']['linux-x64']
        shell=(REPO/'Installer-Linux.sh').read_text(encoding='utf-8')
        self.assertIn(entry['url'],shell);self.assertIn(entry['sha256'],shell)

@unittest.skipUnless(sys.platform.startswith('linux'),'Native Bash tests run on Linux CI')
class LinuxBootstrap(unittest.TestCase):
    def invoke(self,folder,input_text='',env_changes=None,args=()):
        tools=folder/'tools';tools.mkdir();marker=folder/'network-called'
        commands={
          'uname': '#!/bin/sh\nif [ "$1" = -s ]; then echo Linux; else echo "${TEST_ARCH:-x86_64}"; fi\n',
          'getconf': '#!/bin/sh\ncase "$1" in GNU_LIBC_VERSION) echo "${TEST_LIBC:-glibc 2.35}";; _PHYS_PAGES) echo "${TEST_PAGES:-8388608}";; PAGE_SIZE) echo 4096;; esac\n',
          'df': '#!/bin/sh\nprintf "Filesystem 1024-blocks Used Available Capacity Mounted\\nfixture 209715200 0 104857600 0%% /\\n"\n',
          'cat': '#!/bin/sh\ncase "$1" in /sys/fs/cgroup/*) echo max;; *) exec /bin/cat "$@";; esac\n',
          'nvidia-smi': '#!/bin/sh\nif [ -n "$TEST_GPU_ROWS" ]; then printf "%s\\n" "$TEST_GPU_ROWS"; else exit 1; fi\n',
          'curl': '#!/bin/sh\ntouch "$TEST_NETWORK_MARKER"\nexit 99\n'}
        for name,body in commands.items():
            path=tools/name;path.write_text(body);path.chmod(0o700)
        root=folder/'donnees utilisateur'
        env=dict(os.environ,PATH=str(tools)+os.pathsep+os.environ['PATH'],VOICE_SHARED_HOME=str(root),TEST_NETWORK_MARKER=str(marker))
        env.update(env_changes or {})
        result=subprocess.run(['bash',str(REPO/'Installer-Linux.sh'),*args],input=input_text,capture_output=True,text=True,env=env,timeout=10)
        return result,root,marker
    def test_declined_installation_writes_and_downloads_nothing(self):
        with tempfile.TemporaryDirectory() as name:
            result,root,marker=self.invoke(pathlib.Path(name),'\nNON\n')
            self.assertEqual(result.returncode,0,result.stdout+result.stderr);self.assertFalse(root.exists());self.assertFalse(marker.exists())
    def test_insufficient_ram_blocks_before_network_or_data(self):
        with tempfile.TemporaryDirectory() as name:
            result,root,marker=self.invoke(pathlib.Path(name),env_changes={'TEST_PAGES':'1048576'})
            self.assertNotEqual(result.returncode,0);self.assertIn('ARRET',result.stdout);self.assertFalse(root.exists());self.assertFalse(marker.exists())
    def test_arm_and_musl_block_before_network(self):
        for env in ({'TEST_ARCH':'aarch64'},{'TEST_LIBC':'musl 1.2.5'}):
            with tempfile.TemporaryDirectory() as name:
                result,root,marker=self.invoke(pathlib.Path(name),env_changes=env)
                self.assertNotEqual(result.returncode,0);self.assertFalse(root.exists());self.assertFalse(marker.exists())
    def test_cuda_cannot_be_forced_without_an_eligible_gpu(self):
        with tempfile.TemporaryDirectory() as name:
            result,root,marker=self.invoke(pathlib.Path(name),'cuda\nINSTALLER\n')
            self.assertNotEqual(result.returncode,0);self.assertFalse(root.exists());self.assertFalse(marker.exists())
    def test_cuda_only_diagnostic_rejects_cpu_before_writes(self):
        with tempfile.TemporaryDirectory() as name:
            result,root,marker=self.invoke(pathlib.Path(name),args=('--diagnostic-only','--require-cuda'))
            self.assertNotEqual(result.returncode,0);self.assertFalse(root.exists());self.assertFalse(marker.exists())
    def test_cuda_only_installation_has_one_confirmation_and_no_cpu_choice(self):
        with tempfile.TemporaryDirectory() as name:
            result,root,marker=self.invoke(pathlib.Path(name),'NON\n',{'TEST_GPU_ROWS':'0, Test NVIDIA, 6144, 8.9, 550.54.14'},args=('--require-cuda',))
            self.assertEqual(result.returncode,0,result.stdout+result.stderr);self.assertFalse(root.exists());self.assertFalse(marker.exists())
    def test_shell_selects_cuda_for_a_compatible_nvidia_gpu(self):
        with tempfile.TemporaryDirectory() as name:
            result,root,marker=self.invoke(pathlib.Path(name),'cuda\nNON\n',{'TEST_GPU_ROWS':'0, Test NVIDIA, 6144, 8.9, 550.54.14'})
            self.assertEqual(result.returncode,0,result.stdout+result.stderr);self.assertIn('recommande : cuda',result.stdout)
            self.assertFalse(root.exists());self.assertFalse(marker.exists())
    def test_unrelated_existing_directory_is_preserved(self):
        with tempfile.TemporaryDirectory() as name:
            folder=pathlib.Path(name);target=folder/'donnees utilisateur';target.mkdir();existing=target/'keep.txt';existing.write_text('Preserve')
            result,root,marker=self.invoke(folder,'\nINSTALLER\n')
            self.assertNotEqual(result.returncode,0);self.assertEqual(existing.read_text(),'Preserve');self.assertFalse(marker.exists())
    def test_diagnostic_only_does_not_prompt_or_create_files(self):
        with tempfile.TemporaryDirectory() as name:
            result,root,marker=self.invoke(pathlib.Path(name),args=('--diagnostic-only',))
            self.assertEqual(result.returncode,0,result.stdout+result.stderr);self.assertFalse(root.exists());self.assertFalse(marker.exists())
    def test_bootstrap_can_resume_after_a_download_failure(self):
        with tempfile.TemporaryDirectory() as name:
            result,root,marker=self.invoke(pathlib.Path(name),'\nINSTALLER\n')
            self.assertEqual(result.returncode,99,result.stdout+result.stderr);self.assertTrue(marker.exists())
            identity=json.loads((root/'instance.json').read_text());self.assertEqual(identity['distribution'],'VoiceStudio-partage')
            env=dict(os.environ,VOICE_SHARED_HOME=str(root),PATH=str(pathlib.Path(name)/'tools')+os.pathsep+os.environ['PATH'],TEST_NETWORK_MARKER=str(marker))
            retry=subprocess.run(['bash',str(REPO/'Installer-Linux.sh')],input='\nNON\n',capture_output=True,text=True,env=env,timeout=10)
            self.assertEqual(retry.returncode,0,retry.stdout+retry.stderr);self.assertEqual(json.loads((root/'instance.json').read_text()),identity)
