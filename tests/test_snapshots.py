import copy,tempfile,unittest
from pathlib import Path
from helpers import *
from storage import write_json_atomic,read_json
try:
    from snapshots import freeze_round,verify_round
except ImportError:
    freeze_round=verify_round=None
class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(callable(freeze_round),'snapshot implementation missing')
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.run=run_fixture();write_json_atomic(self.root/'run.json',self.run)
        self.r=empty_research(self.run,catalog_fixture())
    def test_freeze_preserves_before(self):
        rec=freeze_round(self.root,self.r,round_id='round-001');self.r['coverage'].pop()
        self.assertEqual(288,len(read_json(self.root/'snapshots/round-001.json')['coverage']))
        self.assertEqual([],verify_round(self.root,round_id='round-001'))
    def test_existing_round_refused(self):
        freeze_round(self.root,self.r,round_id='round-001')
        with self.assertRaises(FileExistsError):freeze_round(self.root,self.r,round_id='round-001')
    def test_whitespace_change_invalidates(self):
        freeze_round(self.root,self.r,round_id='round-001');p=self.root/'snapshots/round-001.json';p.write_text(p.read_text()+' ')
        self.assertIn('E_SNAPSHOT_HASH',{x.code for x in verify_round(self.root,round_id='round-001')})
    def test_receipt_contains_run_hash(self):
        from storage import sha256_file
        r=freeze_round(self.root,self.r,round_id='round-001');self.assertEqual(sha256_file(self.root/'run.json'),r['run_sha256'])
    def test_new_source_does_not_change_snapshot(self):
        freeze_round(self.root,self.r,round_id='round-001');self.r['sources'].append({'source_id':'new'})
        self.assertEqual([],read_json(self.root/'snapshots/round-001.json')['sources'])
    def test_run_changed_blocked(self):
        freeze_round(self.root,self.r,round_id='round-001');self.run['language']='en';write_json_atomic(self.root/'run.json',self.run,overwrite=True)
        self.assertTrue(verify_round(self.root,round_id='round-001'))
    def test_path_component_only(self):
        with self.assertRaises(ValueError):freeze_round(self.root,self.r,round_id='../outside')
