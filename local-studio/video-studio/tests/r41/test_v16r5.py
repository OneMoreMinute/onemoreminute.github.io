"""R5 native report evidence regression; real package fixtures, mocked MP4 metrics."""
import unittest
import test_v16r4 as F
import batch_capcut as B
from install import put,digest
class R5EvidenceTests(unittest.TestCase):
 def setUp(self):
  self.fixture=F.R4Tests('test_exact_filename_and_expected_duration');F.R4Tests.setUpClass();self.fixture.setUp()
 def tearDown(self):self.fixture.tearDown();F.R4Tests.tearDownClass()
 def test_legacy_sync_without_receipt_reports_no_source_binding(self):
  r=self.fixture.quality();self.assertEqual(r['status'],'TECHNICAL_PASS');self.assertNotIn('originalManifestSHA256',r['evidence'])
 def test_receipt_reports_matching_original_hash_and_rejects_mismatch(self):
  x=self.fixture;source=digest(x.pkg/'manifest.json');put(x.synced/'batch_sync_receipt.json',{'input':{'manifest.json':source}});r=x.quality();self.assertEqual(r['evidence']['originalManifestSHA256'],source);put(x.synced/'batch_sync_receipt.json',{'input':{'manifest.json':'0'*64}});r=x.quality();self.assertEqual(r['status'],'FAIL');self.assertIn('differs',r['error'])
if __name__=='__main__':unittest.main()
