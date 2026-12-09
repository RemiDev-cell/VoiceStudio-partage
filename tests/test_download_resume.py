"""Exercise actual HTTP interruptions and Range responses, without the internet."""
import contextlib,hashlib,http.server,pathlib,tempfile,threading,unittest
from unittest.mock import patch
from partage.install import fetch

DATA=bytes(range(256))*(32*1024)

@contextlib.contextmanager
def server(mode,requests):
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            header=self.headers.get('Range');requests.append(header)
            if mode=='interrupt' and len(requests)==1:
                self.send_response(200);self.send_header('Content-Length',str(len(DATA)));self.end_headers()
                self.wfile.write(DATA[:5*1024*1024+123]);self.wfile.flush();self.close_connection=True;return
            if header and mode!='ignore':
                start=int(header.removeprefix('bytes=').removesuffix('-')) if mode!='wrong' else 0
                self.send_response(206);self.send_header('Content-Range',f'bytes {start}-{len(DATA)-1}/{len(DATA)}')
            else:start=0;self.send_response(200)
            self.send_header('Content-Length',str(len(DATA)-start));self.end_headers()
            if mode=='wrong':self.close_connection=True;return
            self.wfile.write(DATA[start:])
    instance=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
    thread=threading.Thread(target=instance.serve_forever,daemon=True);thread.start()
    try:yield f'http://127.0.0.1:{instance.server_port}/model'
    finally:instance.shutdown();instance.server_close();thread.join()

class DownloadResume(unittest.TestCase):
    def item(self,url):return {'url':url,'bytes':len(DATA),'sha256':hashlib.sha256(DATA).hexdigest()}
    def test_interrupted_transfer_resumes_at_verified_offset(self):
        requests=[]
        with tempfile.TemporaryDirectory() as folder,server('interrupt',requests) as url,patch('partage.install.time.sleep'):
            target=pathlib.Path(folder)/'model';fetch(self.item(url),target)
            self.assertEqual(target.read_bytes(),DATA);self.assertEqual(requests,[None,'bytes=5243003-'])
            self.assertFalse(target.with_name('model.part').exists())
    def test_server_ignoring_range_restarts_without_appending(self):
        requests=[]
        with tempfile.TemporaryDirectory() as folder,server('ignore',requests) as url:
            target=pathlib.Path(folder)/'model';target.with_name('model.part').write_bytes(DATA[:17])
            fetch(self.item(url),target);self.assertEqual(target.read_bytes(),DATA);self.assertEqual(requests,['bytes=17-'])
    def test_inconsistent_range_is_rejected_before_writing(self):
        requests=[]
        with tempfile.TemporaryDirectory() as folder,server('wrong',requests) as url:
            target=pathlib.Path(folder)/'model';partial=target.with_name('model.part');partial.write_bytes(DATA[:17])
            with self.assertRaisesRegex(ValueError,'Reprise HTTP'):fetch(self.item(url),target)
            self.assertFalse(target.exists());self.assertEqual(partial.read_bytes(),DATA[:17])
    def test_corrupt_final_file_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            target=pathlib.Path(folder)/'model';target.write_bytes(b'preserve this file')
            with self.assertRaises(ValueError):fetch(self.item('http://127.0.0.1:1/not-used'),target)
            self.assertEqual(target.read_bytes(),b'preserve this file')
    def test_bad_partial_prefix_cannot_pass_final_hash_validation(self):
        requests=[]
        with tempfile.TemporaryDirectory() as folder,server('resume',requests) as url:
            target=pathlib.Path(folder)/'model';target.with_name('model.part').write_bytes(b'wrong prefix')
            with self.assertRaisesRegex(ValueError,'Empreinte incorrecte'):fetch(self.item(url),target)
            self.assertFalse(target.exists());self.assertEqual(requests,['bytes=12-'])
