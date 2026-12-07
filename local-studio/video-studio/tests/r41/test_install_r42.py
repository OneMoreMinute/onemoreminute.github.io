import sys,pathlib,unittest,tempfile,subprocess,shutil
here=pathlib.Path(__file__).resolve().parent;tmp=tempfile.TemporaryDirectory();root=pathlib.Path(tmp.name);sys.path.insert(0,str(here.parent.parent/'engine/native'));subprocess.run(['node',str(here/'fixture.cjs'),str(root)],check=True)
from install import verify,install,read,put
from audit_output import audit
class Tests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory(dir=root);self.p=pathlib.Path(self.temp.name);self.b=self.p/'pkg';shutil.copytree(root/'fixture-false',self.b);self.r=self.p/'capcut';self.r.mkdir();self.idx=self.r/'root_meta_info.json';put(self.idx,{'all_draft_store':[]});self.m=read(self.b/'Draft/draft_meta_info.json');self.dest=self.r/self.m['draft_name']
 def tearDown(self):self.temp.cleanup()
 def install(self):return install(self.b,self.r,check_closed=lambda:None)
 def test_ignore_os_cache(self):
  (self.b/'Draft/Resources/Thumbs.db').write_bytes(b'x');(self.b/'Draft/desktop.ini').write_text('x');verify(self.b);self.install();self.assertFalse((self.dest/'Resources/Thumbs.db').exists());self.assertFalse((self.dest/'desktop.ini').exists())
 def test_missing(self):
  (self.b/'Draft/draft_cover.jpg').unlink();self.assertRaisesRegex(RuntimeError,'Missing: draft_cover.jpg',verify,self.b)
 def test_unexpected(self):
  (self.b/'Draft/unknown.json').write_text('{}');self.assertRaisesRegex(RuntimeError,'Unexpected: unknown.json',verify,self.b)
 def test_hash(self):
  (self.b/'Draft/draft_cover.jpg').write_bytes(b'bad');self.assertRaisesRegex(RuntimeError,'SHA256 mismatch: draft_cover.jpg',verify,self.b)
 def test_first_install(self):
  self.install();self.assertTrue(self.dest.exists());self.assertEqual(len(read(self.idx)['all_draft_store']),1)
 def test_deleted_and_stale_index(self):
  self.install();shutil.rmtree(self.dest);other={'draft_name':'Other','draft_id':'other','draft_fold_path':str(self.r/'Other')};r=read(self.idx);r['all_draft_store'].append(other);put(self.idx,r);result=self.install();self.assertEqual(result['stale_target_records_removed'],1);self.assertEqual(read(self.idx)['all_draft_store'][1],other)
 def test_deleted_and_clean_index(self):
  self.install();shutil.rmtree(self.dest);put(self.idx,{'all_draft_store':[]});self.install();self.assertEqual(len(read(self.idx)['all_draft_store']),1)
 def test_existing_project_no_overwrite(self):
  self.install();before=self.idx.read_bytes();self.assertRaisesRegex(RuntimeError,'Target already exists',self.install);self.assertEqual(self.idx.read_bytes(),before)
 def test_conflict_other_path(self):
  put(self.idx,{'all_draft_store':[{'draft_id':self.m['draft_id'],'draft_name':self.m['draft_name'],'draft_fold_path':str(self.r/'other')}]});before=self.idx.read_bytes();self.assertRaisesRegex(RuntimeError,'ambiguous registry conflict',self.install);self.assertEqual(self.idx.read_bytes(),before)
 def test_distinct_project_preserved(self):
  other={'draft_name':'Old','draft_id':'old','draft_fold_path':str(self.r/'Old')};(self.r/'Old').mkdir();put(self.idx,{'all_draft_store':[other]});self.install();self.assertEqual(read(self.idx)['all_draft_store'][1],other);self.assertTrue((self.r/'Old').exists())
 def test_audit_fixture(self):
  f=self.p/'test.mp4';subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=s=480x854:r=30','-f','lavfi','-i','sine=f=440:r=48000','-t','1','-c:v','libx264','-threads','1','-c:a','aac',str(f)],check=True);r=audit(f,1);self.assertEqual(r['checks']['resolution']['status'],'FAIL');self.assertEqual(r['checks']['fps']['status'],'FAIL');self.assertEqual(r['checks']['duration']['status'],'PASS');self.assertEqual(r['status'],'REVIEW_REQUIRED')
if __name__=='__main__':unittest.main(verbosity=2)
