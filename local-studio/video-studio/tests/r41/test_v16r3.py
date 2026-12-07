import pathlib, tempfile, shutil, unittest, copy
import test_sync as F
import batch_capcut as B
from install import read, put, digest, verify

class R3Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.home=pathlib.Path(self.tmp.name);self.packages=self.home/'packages';self.packages.mkdir();self.root=self.home/'capcut';self.root.mkdir();put(self.root/'root_meta_info.json',{'all_draft_store':[]});self.pkg=self.packages/'a';shutil.copytree(F.B,self.pkg)
 def tearDown(self):self.tmp.cleanup()
 def run_batch(self,mode,folder=None):return B.run(folder or self.packages,self.root,mode,self.home/'report.json',check_closed=lambda:None)
 def state(self,mode):return self.run_batch(mode)['items'][0]['status']
 def voice(self,missing=(),name=None):
  d=copy.deepcopy(F.D)
  if name:d['name']=name;d['id']=F.S.uid()
  path=self.root/d['name'];path.mkdir(exist_ok=True);(path/'textReading').mkdir(exist_ok=True);track={'type':'audio','segments':[]};d['tracks'].append(track)
  for i,(a,_) in enumerate(F.voices):
   f=path/'textReading'/f'v{i}.wav'
   if i not in missing:F.S.wav(f,a)
   mid=F.S.uid();dur=F.lengths[i]*1000000;seg=d['tracks'][-2]['segments'][i];d['materials']['audios'].append({'id':mid,'path':'##_draftpath_placeholder_0E685133-18CE-45ED-8CB8-2904A212EC80_##/textReading/'+f.name,'text_id':seg['material_id']});track['segments'].append({'material_id':mid,'source_timerange':{'start':0,'duration':dur},'target_timerange':{'start':seg['target_timerange']['start'],'duration':dur},'speed':1})
  put(path/'draft_content.json',d);return path
 def test_install_retry_preserves_existing(self):
  self.assertEqual(self.state('install'),'INSTALLED');idx=self.root/'root_meta_info.json';before=idx.read_bytes();self.assertEqual(self.state('install'),'ALREADY_INSTALLED');self.assertEqual(before,idx.read_bytes())
 def test_wait_tts(self):
  self.assertEqual(self.state('install'),'INSTALLED');self.assertEqual(self.state('scan'),'WAIT_TTS');self.assertEqual(read(self.home/'report.json')['status'],'REVIEW_REQUIRED')
 def test_missing_tts_review(self):
  self.state('install');self.voice(missing=(0,));self.assertEqual(self.state('scan'),'TTS_REVIEW_REQUIRED')
 def test_sync_actual_pcm_retry_and_install(self):
  self.state('install');live=self.voice();before=digest(live/'draft_content.json');self.assertEqual(self.state('scan'),'TTS_READY');r=self.run_batch('sync')['items'][0];self.assertEqual(r['status'],'SYNC_PACKAGE_CREATED');out=pathlib.Path(r['output']);verify(out);self.assertEqual(digest(live/'draft_content.json'),before);self.assertEqual(self.state('sync'),'ALREADY_SYNCED');self.assertEqual(self.run_batch('install',out.parent)['items'][0]['status'],'INSTALLED');self.assertEqual(self.run_batch('scan',out.parent)['items'][0]['status'],'SYNC_PACKAGE_READY')
 def test_ambiguous_cross_version(self):
  self.state('install');self.voice();self.voice(name='OMM Daily '+F.P['requestId']+'-v15r43-12345678');self.assertEqual(self.state('sync'),'AMBIGUOUS_TTS');self.assertFalse((self.packages/'UVT_SYNCED').exists())
 def test_duplicate_original_blocks_both(self):
  shutil.copytree(self.pkg,self.packages/'b');r=self.run_batch('install');self.assertEqual(r['counts'],{'FAIL':2});self.assertEqual(read(self.root/'root_meta_info.json')['all_draft_store'],[])
 def test_bad_package_other_continues(self):
  bad=self.packages/'0bad';shutil.copytree(self.pkg,bad);(bad/'Draft/draft_cover.jpg').write_bytes(b'corrupt');r=self.run_batch('install');self.assertEqual(r['counts'],{'FAIL':1,'INSTALLED':1});self.assertIn('SHA256',r['items'][0]['error'])
 def test_wrong_existing_identity_blocks(self):
  self.state('install');path=self.root/F.D['name']/'draft_content.json';d=read(path);d['id']='OTHER';put(path,d);self.assertEqual(self.state('install'),'FAIL');self.assertEqual(read(path)['id'],'OTHER')
 def test_no_capcut_running(self):
  def closed():raise RuntimeError('CapCut open')
  with self.assertRaisesRegex(RuntimeError,'CapCut open'):B.run(self.packages,self.root,'install',self.home/'r.json',check_closed=closed)
  self.assertEqual(read(self.root/'root_meta_info.json')['all_draft_store'],[])
 def test_no_package(self):
  empty=self.home/'empty';empty.mkdir();self.assertRaisesRegex(ValueError,'No extracted',B.discover_packages,empty)
 def test_two_distinct_tasks_partial_ready(self):
  second=self.packages/'b';shutil.copytree(F.C,second);dd=second/'Draft';plan=read(second/'timeline_plan.json');plan['requestId']='daily-11111111-1111-4111-8111-111111111111';put(second/'timeline_plan.json',plan)
  d=read(dd/'draft_content.json');old=d['name'];d['name']='OMM Daily '+plan['requestId']+'-v16r3-12345678';put(dd/'draft_content.json',d);put(dd/'Timelines'/d['id']/'draft_content.json',d)
  m=read(dd/'draft_meta_info.json');m['draft_name']=d['name'];put(dd/'draft_meta_info.json',m);put(second/'manifest.json',{f.relative_to(dd).as_posix():digest(f) for f in dd.rglob('*') if f.is_file()});verify(second)
  self.assertEqual(self.run_batch('install')['counts'],{'INSTALLED':2});self.voice();self.assertEqual(self.run_batch('scan')['counts'],{'TTS_READY':1,'WAIT_TTS':1});r=self.run_batch('sync');self.assertEqual(r['counts'],{'SYNC_PACKAGE_CREATED':1,'WAIT_TTS':1});self.assertEqual(r['status'],'REVIEW_REQUIRED');verify(pathlib.Path(r['items'][0]['output']))
