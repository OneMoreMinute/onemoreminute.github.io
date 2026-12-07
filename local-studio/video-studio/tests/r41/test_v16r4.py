import pathlib, tempfile, shutil, unittest, json
from unittest.mock import Mock, patch
import test_sync as F
import batch_capcut as B
from install import read, put, digest, verify

class R4Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();cls.seed=pathlib.Path(cls.tmp.name)/'synced';F.S.build(F.B,cls.seed,F.voices);verify(cls.seed)
 @classmethod
 def tearDownClass(cls):cls.tmp.cleanup()
 def setUp(self):
  self.tmp2=tempfile.TemporaryDirectory();self.home=pathlib.Path(self.tmp2.name);self.folder=self.home/'EP4';self.folder.mkdir();self.task=self.folder/'be headed for';self.task.mkdir();self.pkg=self.task/'original';shutil.copytree(F.B,self.pkg);self.synced=self.task/'UVT_SYNCED'/'calibrated';shutil.copytree(self.seed,self.synced);self.root=self.home/'capcut';self.root.mkdir();put(self.root/'root_meta_info.json',{'all_draft_store':[]});self.rid=F.P['requestId'];self.title=read(self.synced/'Draft/draft_content.json')['name'];self.mp4=self.task/(self.title+'.mp4');self.mp4.write_bytes(b'fixture');self.audit=self.folder/'UVT_batch_audit_report.json';self.fake=Mock(return_value={'profile':'formal','status':'TECHNICAL_PASS','metrics':{'durationSeconds':1},'checks':{}})
 def tearDown(self):self.tmp2.cleanup()
 def quality(self,mode='audit',mapping=None,retry=False,**kwargs):return B.run_quality(self.folder,self.root,mode,self.audit if mode=='audit' else self.folder/'status.json',mapping,retry,audit_fn=self.fake,**kwargs)['items'][0]
 def test_synced_tools_current(self):
  self.assertEqual((self.synced/'audit_output.py').read_bytes(),pathlib.Path(B.A.__file__).read_bytes());self.assertEqual((self.synced/'batch_capcut.py').read_bytes(),pathlib.Path(B.__file__).read_bytes())
 def test_recursive_and_stage_isolation(self):
  self.assertEqual(B.discover_packages(self.folder),[self.pkg]);self.assertEqual(set(B.discover_packages(self.folder,True)),{self.pkg,self.synced})
 def test_install_synced_from_parent(self):
  r=B.run(self.folder,self.root,'install-synced',self.home/'install.json',check_closed=lambda:None);self.assertEqual(r['counts'],{'INSTALLED':1});self.assertFalse((self.root/F.D['name']).exists());self.assertTrue((self.root/self.title).is_dir());r=B.run(self.folder,self.root,'install-synced',self.home/'install.json',check_closed=lambda:None);self.assertEqual(r['counts'],{'ALREADY_INSTALLED':1})
 def test_exact_filename_and_expected_duration(self):
  r=self.quality();self.assertEqual(r['status'],'TECHNICAL_PASS');self.assertEqual(r['pairing'],'EXACT_SYNCED_PROJECT_FILENAME');self.fake.assert_called_once_with(self.mp4,read(self.synced/'sync_timeline.json')['durationFrames']/30,'formal')
 def test_renamed_requires_confirmation(self):
  f=self.mp4.rename(self.task/'beHeadedFor.mp4');r=self.quality();self.assertEqual(r['status'],'PAIRING_REQUIRED');self.assertIn(str(f),r['candidates']);self.fake.assert_not_called()
 def test_explicit_mapping(self):
  f=self.mp4.rename(self.task/'beHeadedFor.mp4');m=self.home/'mapping.json';put(m,{self.rid:str(f.relative_to(self.folder))});r=self.quality(mapping=m);self.assertEqual(r['pairing'],'USER_MAPPING');self.assertEqual(self.quality('status')['status'],'TECHNICAL_PASS')
 def test_interactive_confirmation(self):
  self.mp4.rename(self.task/'beHeadedFor.mp4')
  with patch('builtins.input',return_value='1'):self.assertEqual(self.quality(interactive=True)['pairing'],'USER_MAPPING')
 def test_retry_unchanged_and_modified(self):
  self.quality();self.assertTrue(self.quality(retry=True)['reused']);self.assertEqual(self.fake.call_count,1);self.mp4.write_bytes(b'changed');self.assertEqual(self.quality('status')['status'],'AUDIT_REQUIRED');self.quality(retry=True);self.assertEqual(self.fake.call_count,2)
 def test_failed_audit_is_not_reused(self):
  self.fake.return_value={'profile':'formal','status':'REVIEW_REQUIRED'};self.assertEqual(self.quality()['status'],'REVIEW_REQUIRED');self.quality(retry=True);self.assertEqual(self.fake.call_count,2)
 def test_duplicate_synced_blocks(self):
  shutil.copytree(self.synced,self.task/'UVT_SYNCED'/'duplicate');r=self.quality();self.assertEqual(r['status'],'FAIL');self.assertIn('Multiple packages',r['error']);self.fake.assert_not_called()
 def test_missing_and_bad_timeline(self):
  self.mp4.unlink();self.assertEqual(self.quality()['status'],'WAIT_MP4');d=read(self.synced/'sync_timeline.json');d['durationFrames']+=1;put(self.synced/'sync_timeline.json',d);self.assertEqual(self.quality()['status'],'FAIL')
 def test_wrong_mapping_blocked(self):
  f=self.home/'outside.mp4';f.write_bytes(b'x');m=self.home/'map.json';put(m,{self.rid:'../outside.mp4'});self.assertRaisesRegex(ValueError,'Invalid mapping',self.quality,mapping=m)
 def test_status_without_capcut_and_wait_sync(self):
  shutil.rmtree(self.root);shutil.rmtree(self.synced);r=self.quality('status');self.assertEqual(r['status'],'WAIT_SYNC');self.assertIsNone(r['installed']['original']);self.fake.assert_not_called()
 def test_real_mp4_sample_fails_formal_and_duration(self):
  # Real user-provided transfer sample is not needed: generate a tiny known wrong-format clip.
  import subprocess
  self.mp4.unlink();subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=s=320x568:r=30','-f','lavfi','-i','sine=f=440:r=48000','-t','0.5','-c:v','libx264','-threads','1','-c:a','aac',str(self.mp4)],check=True)
  r=B.run_quality(self.folder,self.root,'audit',self.audit)['items'][0];self.assertEqual(r['status'],'REVIEW_REQUIRED');self.assertEqual(r['audit']['checks']['resolution']['status'],'FAIL');self.assertEqual(r['audit']['checks']['duration']['status'],'FAIL')
if __name__=='__main__':unittest.main()
