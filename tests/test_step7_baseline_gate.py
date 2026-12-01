"""Normalized baselines must be approved complete final states, not drafts."""
import copy
import tempfile
import unittest
from pathlib import Path
from helpers import approved_case,catalog_fixture
from helpers import derive_fixture_final as derive_final
from run_pipeline import baseline_state
from storage import write_json_atomic,sha256_file

class Step7BaselineGateTests(unittest.TestCase):
    def setUp(self):
        self.run,research,reviews=approved_case()
        self.catalog=catalog_fixture()
        self.state,_=derive_final(self.run,research,reviews,self.catalog)
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'normalized.json'
        self.baseline={'approval_state':'approved','normalized_path':str(self.path)}

    def load(self):
        write_json_atomic(self.path,self.state,overwrite=True)
        self.baseline['normalized_sha256']=sha256_file(self.path)
        return baseline_state(self.baseline,self.run,self.catalog)

    def test_approved_complete_baseline_can_load(self):
        self.assertEqual('available',self.load()['cells'][0]['final_status'])

    def test_unapproved_registration_cannot_supply_final_values(self):
        self.baseline['approval_state']='legacy_unreviewed'
        with self.assertRaisesRegex(ValueError,'E_BASELINE_APPROVAL'):self.load()

    def test_draft_final_state_cannot_be_promoted_by_path_alone(self):
        self.state.update(content_release='partial',coverage_complete=False)
        with self.assertRaisesRegex(ValueError,'E_BASELINE_APPROVAL'):self.load()

    def test_cells_key_alone_is_not_a_reviewed_final_state(self):
        self.state={'cells':self.state['cells']}
        with self.assertRaisesRegex(ValueError,'E_BASELINE_APPROVAL'):self.load()

    def test_falsely_complete_baseline_with_missing_cell_rejected(self):
        self.state['cells']=[]
        with self.assertRaisesRegex(ValueError,'E_BASELINE_APPROVAL'):self.load()

    def test_baseline_route_mismatch_rejected(self):
        self.state['route_id']='verification'
        with self.assertRaisesRegex(ValueError,'E_BASELINE_APPROVAL'):self.load()

    def test_baseline_null_cell_cannot_claim_approval(self):
        self.state['cells'][0]['final_status']=None
        with self.assertRaisesRegex(ValueError,'E_BASELINE_APPROVAL'):self.load()
