"""R4.1 regression: reproduce the user's swapped USER_MAPPING report.
Synthetic MP4 bytes, recorded metadata, no claim of actual MP4 re-audit.
"""
import json, pathlib, tempfile, unittest, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/"engine/native"))
from unittest.mock import patch, Mock
import batch_capcut as B
from install import put,digest

IDS=['daily-83701fea-0ece-4978-9423-fd28b3eddf00','daily-a990b770-6450-4e9d-9aeb-6a8cf2077c1f','daily-c8281e48-b319-4926-9a90-a9c2ab2b5037']
TOPICS=['apart from','be headed for','not a fan of']
DUR=[37.2,35.2,33.266666666666666]
ACT=[37.220998,35.200998,33.273991]

class PairingTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.folder=pathlib.Path(self.tmp.name);self.records={};self.files=[];self.paths=[]
  for i,(rid,topic) in enumerate(zip(IDS,TOPICS)):
   task=self.folder/topic;orig=task/'original';syn=task/'UVT_SYNCED'/'synced';orig.mkdir(parents=True);syn.mkdir(parents=True)
   info={'requestId':rid,'title':'OMM Daily '+rid+'-r41-12345678','draftId':str(i),'synced':True};plan={'durationFrames':round(DUR[i]*30)};d={'duration':round(DUR[i]*1e6)}
   self.records[rid]=[(orig,dict(info,synced=False),plan,d),(syn,info,plan,d)];self.paths.extend([orig,syn]);f=task/('OMM Daily '+rid[:38]+'.mp4');f.write_bytes(rid.encode());self.files.append(f);put(syn/'manifest.json',{});put(syn/'sync_timeline.json',plan)
 def tearDown(self):self.tmp.cleanup()
 def pair(self,mapping=None,warnings=None):return B.pair_mp4(self.folder,self.records,self.files,mapping or {},warnings)
 def test_real_truncated_ids(self):
  for rid,f in zip(IDS,self.files):self.assertEqual(self.pair()[rid],(f,'UNIQUE_REQUEST_ID_PREFIX'))
 def test_swapped_explicit_mappings(self):
  warnings={};r=self.pair(dict(zip(IDS,[self.files[0],self.files[2],self.files[1]])),warnings);self.assertEqual([r[x][0] for x in IDS],self.files);self.assertEqual(set(warnings),set(IDS[1:]));self.assertEqual(len(set(x[0] for x in r.values())),3)
 def test_unique_scope_preferred(self):
  duplicate=self.folder/self.files[0].name;duplicate.write_bytes(b'other');self.files.append(duplicate);self.assertEqual(self.pair()[IDS[0]][0],self.files[0])
 def test_same_scope_duplicates_require_confirmation(self):
  f=self.files[0].with_name(self.files[0].stem+' (1).mp4');f.write_bytes(b'other');self.files.append(f);self.assertIsNone(self.pair()[IDS[0]][0]);self.assertEqual(len(self.pair()[IDS[0]][1]),2)
 def test_unknown_and_short_id_blocked(self):
  for name in ['OMM Daily daily-deadbeef-0000-0000.mp4','OMM Daily daily-83701fea.mp4']:
   f=self.folder/name;f.write_bytes(b'x');self.assertFalse(B.pairing_allowed(self.folder,self.records,IDS[0],f))
 def test_ambiguous_prefix_blocked(self):
  other=IDS[0][:-1]+'1';self.records[other]=self.records[IDS[0]];self.assertFalse(B.pairing_allowed(self.folder,self.records,IDS[0],self.files[0]))
 def test_wrong_revision_blocked(self):
  f=self.folder/('OMM Daily '+IDS[0]+'-v16r2-12345678.mp4');self.assertFalse(B.pairing_allowed(self.folder,self.records,IDS[0],f))
 def test_other_task_generic_blocked(self):
  f=self.files[1].with_name('generic.mp4');self.assertFalse(B.pairing_allowed(self.folder,self.records,IDS[0],f));self.assertTrue(B.pairing_allowed(self.folder,self.records,IDS[1],f))
 def test_full_report_reaudit(self):
  # Match user's reported swapped IDs/lengths; actual media are not present.
  report=self.folder/'UVT_batch_audit_report.json';prior=[]
  for i,j in enumerate([0,2,1]):prior.append({'requestId':IDS[i],'status':'TECHNICAL_PASS' if i==0 else 'REVIEW_REQUIRED','pairing':'USER_MAPPING','mp4':str(self.files[j]),'evidence':{'draftId':str(i),'mp4SHA256':digest(self.files[j])}})
  put(report,{'version':'UVT V1.6 R4','mode':'audit','packageRoot':str(self.folder),'items':prior})
  descriptions={row[0]:row[1:] for rows in self.records.values() for row in rows}
  def audit(f,expected,profile):
   actual=ACT[self.files.index(f)];return {'profile':profile,'status':'TECHNICAL_PASS' if abs(actual-expected)<=.1 else 'REVIEW_REQUIRED','metrics':{'durationSeconds':actual}}
  fake=Mock(side_effect=audit)
  with patch.object(B,'discover_packages',return_value=self.paths),patch.object(B,'describe',side_effect=lambda x:descriptions[x]),patch.object(B.I,'verify'),patch('builtins.input',side_effect=AssertionError('unexpected manual pairing')):
   r=B.run_quality(self.folder,self.folder/'capcut','audit',report,retry=True,audit_fn=fake,interactive=True)
  self.assertEqual(r['counts'],{'TECHNICAL_PASS':3});self.assertEqual(fake.call_count,3);self.assertEqual([x['mp4'] for x in r['items']],[str(x) for x in self.files]);self.assertIn('pairingWarnings',r['items'][1]);self.assertIn('pairingWarnings',r['items'][2])
if __name__=='__main__':unittest.main()
