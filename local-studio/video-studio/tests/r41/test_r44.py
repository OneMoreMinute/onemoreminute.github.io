import array, copy, math, pathlib, tempfile, unittest, subprocess, json
import test_sync as F
S=F.S
from install import put, read, verify, digest

class R44Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name);self.wav=self.root/'voice.wav';S.wav(self.wav,F.voices[0][0])
 def tearDown(self):self.tmp.cleanup()
 def clip(self,start,duration,target=None,speed=1):
  r={};a=S.decode_clip(self.wav,'ffmpeg',{'start':start,'duration':duration},{'start':0,'duration':duration if target is None else target},speed,r,'ffprobe');return a,r
 def test_eof_metadata_mismatch(self):
  a,r=self.clip(0,2300000);self.assertEqual(len(a),96000);self.assertEqual(r['decodedDurationUs'],2000000);self.assertEqual(r['sourceDeltaUs'],-300000);self.assertIn('SOURCE_END_CLAMPED_TO_REAL_EOF',r['warnings'])
 def test_crop(self):
  a,r=self.clip(250000,1250000);self.assertEqual(len(a),60000);self.assertEqual(a,F.voices[0][0][12000:72000]);self.assertIn('SOURCE_TRIM_PRESERVED',r['warnings'])
 def test_crop_eof(self):
  a,r=self.clip(500000,1800000,1500000);self.assertEqual(len(a),72000);self.assertEqual(r['effectiveSourceUs']['duration'],1500000)
 def test_speed(self):
  a,r=self.clip(0,2000000,1000000,2);self.assertLess(abs(len(a)-48000),3000);self.assertIn('EXPLICIT_CONSTANT_SPEED_RENDERED',r['warnings'])
 def test_bad_speed_and_range(self):
  for args in [(0,2000000,2000000,2),(2100000,1000000,None,1),(0,1000000,None,0)]:
   with self.assertRaises(ValueError):self.clip(*args)
 def project(self,version='43',change_ids=True,missing=()):
  d=copy.deepcopy(F.D);d['name']='OMM Daily '+F.P['requestId']+'-v15r'+version+'-12345678';d['id']=S.uid();p=self.root/d['name'];p.mkdir();(p/'textReading').mkdir();track={'type':'audio','segments':[]};d['tracks'].append(track)
  text=d['tracks'][-2]['segments'];tm={m['id']:m for m in d['materials']['texts']}
  for i,(seg,(a,_)) in enumerate(zip(text,F.voices)):
   if change_ids:
    mid=S.uid();tm[seg['material_id']]['id']=mid;seg['material_id']=mid;seg['id']=S.uid()
   f=p/'textReading'/f'v{i}.wav'
   if i not in missing:S.wav(f,a)
   mid=S.uid();dur=F.lengths[i]*1000000+100000;d['materials']['audios'].append({'id':mid,'path':'##_draftpath_placeholder_0E685133-18CE-45ED-8CB8-2904A212EC80_##/textReading/'+f.name,'text_id':seg['material_id']});track['segments'].append({'material_id':mid,'source_timerange':{'start':0,'duration':dur},'target_timerange':{'start':seg['target_timerange']['start'],'duration':dur},'speed':1})
  put(p/'draft_content.json',d);return p,d
 def test_cross_version_and_real_samples(self):
  p,d=self.project();r={};x=S.load_draft(F.B,F.D,F.P,p,'ffmpeg',r,'ffprobe');self.assertEqual([len(a) for a,_ in x],[len(a) for a,_ in F.voices]);self.assertEqual(r['identity'],'EXACT_REQUEST_AND_NARRATION');self.assertEqual(r['status'],'PASS_WITH_WARNING');self.assertEqual(S.discover(self.root,F.D,F.P),[p/'draft_content.json'])
 def test_wrong_task_and_changed_text(self):
  p,d=self.project();d['name']=d['name'].replace(F.P['requestId'],'wrong-request');put(p/'draft_content.json',d);self.assertEqual(S.discover(self.root,F.D,F.P),[]);self.assertRaises(ValueError,S.load_draft,F.B,F.D,F.P,p,'ffmpeg');d['name']=p.name;d['materials']['texts'][0]['content']=json.dumps({'text':'wrong text'});put(p/'draft_content.json',d);self.assertRaises(ValueError,S.load_draft,F.B,F.D,F.P,p,'ffmpeg')
 def test_preflight_all_scenes(self):
  p,d=self.project(missing=(0,3));r={}
  with self.assertRaisesRegex(ValueError,'Scene 1.*Scene 4'):S.load_draft(F.B,F.D,F.P,p,'ffmpeg',r,'ffprobe')
  self.assertEqual(len(r['scenes']),6);self.assertEqual(sum(s['status']=='FAIL' for s in r['scenes']),2)
 def test_discover_multiple_and_stale(self):
  p,_=self.project('42');q,_=self.project('43');(self.root/'deleted').mkdir();self.assertEqual(set(S.discover(self.root,F.D,F.P)),{p/'draft_content.json',q/'draft_content.json'})
 def test_unknown_audio_block(self):
  p,d=self.project();d['materials']['audios'].append({'id':'random','path':'unknown.wav'});d['tracks'][-1]['segments'].append({'material_id':'random'});put(p/'draft_content.json',d);self.assertRaisesRegex(ValueError,'Unrecognized additional audio',S.load_draft,F.B,F.D,F.P,p,'ffmpeg')
 def test_cli_preflight_and_build(self):
  p,_=self.project();before=digest(p/'draft_content.json');pkg=self.root/'original';import shutil;shutil.copytree(F.B,pkg)
  # Runtime scripts in fixture are from actual exporter; use them, not source import injection.
  args=[__import__('sys').executable,str(pkg/'sync_r41.py'),'--project-root',str(self.root)]
  run=subprocess.run(args+['--preflight-only'],capture_output=True,text=True,timeout=90);self.assertEqual(run.returncode,0,run.stdout+run.stderr);self.assertEqual(read(pkg/'sync_preflight.json')['status'],'PREFLIGHT_PASS')
  out=self.root/'result';run=subprocess.run(args+['--out',str(out)],capture_output=True,text=True,timeout=90);self.assertEqual(run.returncode,0,run.stdout+run.stderr);verify(out);self.assertEqual(read(pkg/'sync_preflight.json')['status'],'SYNC_PACKAGE_CREATED');self.assertEqual(digest(p/'draft_content.json'),before)
