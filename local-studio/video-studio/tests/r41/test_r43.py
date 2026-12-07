import json, os, pathlib, subprocess, sys, tempfile, unittest
from unittest.mock import patch
here=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent.parent/'engine/native'))
from tts_paths import resolve_audio
import runtime_env as R
from audit_output import audit
TOKEN='##_draftpath_placeholder_0E685133-18CE-45ED-8CB8-2904A212EC80_##'
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name);self.audio=self.root/'textReading'/'voice.wav';self.audio.parent.mkdir();self.audio.write_bytes(b'fixture')
 def tearDown(self):self.tmp.cleanup()
 def test_placeholder(self):self.assertEqual(resolve_audio(TOKEN+r'\textReading\voice.wav',self.root),self.audio)
 def test_stale_prefix(self):self.assertEqual(resolve_audio('C:/old/'+TOKEN+'/textReading/voice.wav',self.root),self.audio)
 def test_relative_absolute_and_root(self):
  for s in ('textReading/voice.wav',str(self.audio),'__PROJECT_ROOT__/textReading/voice.wav'):self.assertEqual(resolve_audio(s,self.root),self.audio)
 def test_unique_fallback(self):self.assertEqual(resolve_audio(TOKEN+'/old/voice.wav',self.root),self.audio)
 def test_ambiguous(self):
  p=self.root/'duplicate';p.mkdir();(p/'voice.wav').write_bytes(b'x');self.assertRaisesRegex(ValueError,'Ambiguous',resolve_audio,TOKEN+'/old/voice.wav',self.root)
 def test_missing(self):self.assertRaisesRegex(ValueError,'searched project',resolve_audio,TOKEN+'/textReading/absent.wav',self.root)
 def test_unsafe(self):
  for s in ('https://example.org/voice.wav','//server/share/voice.wav',TOKEN+'/../voice.wav','../voice.wav',TOKEN+TOKEN+'/voice.wav'):
   self.assertRaises(ValueError,resolve_audio,s,self.root)
 def test_runtime_env_dir(self):
  p=self.root/('ffmpeg.exe' if os.name=='nt' else 'ffmpeg');p.write_bytes(b'x')
  with patch.dict(os.environ,{'UVT_FFMPEG_DIR':str(self.root)}):self.assertEqual(R.resolve_tool('ffmpeg'),str(p))
 def test_runtime_explicit_missing(self):self.assertRaisesRegex(RuntimeError,'Explicit tool not found',R.resolve_tool,'ffmpeg',str(self.root/'missing'))
 def test_runtime_config(self):
  p=self.root/('ffprobe.exe' if os.name=='nt' else 'ffprobe');p.write_bytes(b'x');cfg=self.root/'runtime.json';cfg.write_text(json.dumps({'ffmpegBin':str(self.root)}))
  with patch.object(R,'config_path',return_value=cfg),patch.dict(os.environ,{'UVT_FFMPEG_DIR':''}):self.assertEqual(R.resolve_tool('ffprobe'),str(p))
 def test_audit_formal_sample(self):
  f=self.root/'sample.mp4';subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=s=480x854:r=30','-f','lavfi','-i','sine=f=440:r=48000','-af','volume=2','-t','1','-c:v','libx264','-threads','1','-c:a','aac',str(f)],check=True)
  x=audit(f);self.assertEqual(x['checks']['resolution']['status'],'FAIL');self.assertEqual(x['checks']['fps']['status'],'FAIL');self.assertEqual(x['checks']['video_codec']['status'],'PASS');self.assertEqual(x['status'],'REVIEW_REQUIRED')
  x=audit(f,profile='sample');self.assertEqual(x['checks']['resolution']['status'],'NOT_ASSESSED');self.assertEqual(x['checks']['fps']['status'],'NOT_ASSESSED');self.assertNotEqual(x['status'],'TECHNICAL_PASS')
 def test_4k60_real(self):
  f=self.root/'formal.mp4';subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=s=2160x3840:r=60','-f','lavfi','-i','sine=f=440:r=48000','-af','volume=2','-t','0.5','-c:v','libx264','-preset','ultrafast','-threads','1','-c:a','aac',str(f)],check=True)
  x=audit(f);self.assertEqual(x['checks']['resolution']['status'],'PASS');self.assertEqual(x['checks']['fps']['status'],'PASS');self.assertEqual(x['checks']['video_codec']['status'],'PASS');self.assertEqual(x['checks']['container']['status'],'PASS')
if __name__=='__main__':unittest.main(verbosity=2)
