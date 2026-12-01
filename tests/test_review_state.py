import copy,unittest
from helpers import *
try:
    from review_state import validate_reviews
    from helpers import derive_fixture_final as derive_final
except ImportError:
    validate_reviews=derive_final=None
class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(callable(derive_final),'review implementation missing');self.run,self.r,self.v=approved_case();self.catalog=catalog_fixture()
    def result(self):return derive_final(self.run,self.r,self.v,self.catalog)
    def test_complete_chain_available(self):
        f,p=self.result();self.assertEqual('available',f['cells'][0]['final_status']);self.assertTrue(f['coverage_complete'])
    def test_confidence_alone_insufficient(self):
        self.v['decisions'][0]['confidence']=99;self.v['decisions'][0]['checks']['source_scope_matches']=None
        f,p=self.result();self.assertIsNone(f['cells'][0]['final_status'])
    def test_negated_apl_not_token_approved(self):
        self.r['evidence'][0]['paraphrase']='kein Ethernet-APL';self.v['decisions'][0]['checks']['technology_or_function_explicit']=False
        self.assertIsNone(self.result()[0]['cells'][0]['final_status'])
    def test_unreviewed_keeps_null(self):
        self.v['decisions']=[];f,p=self.result();self.assertIsNone(f['cells'][0]['final_status']);self.assertFalse(f['coverage_complete'])
    def test_searched_rejected_no_info(self):
        self.v['decisions'][0].update(outcome='rejected',final_status='no_info',reason='Insufficient evidence')
        f,p=self.result();self.assertEqual('no_info',f['cells'][0]['final_status']);self.assertEqual(1,len(self.r['candidates']))
    def test_negative_requires_category_scope(self):
        self.v['decisions'][0]['final_status']='not_available'
        self.assertIsNone(self.result()[0]['cells'][0]['final_status'])
    def test_criterion_rejected_claim_preserved(self):
        self.r['criteria']=[{'criterion_id':'k1','candidate_id':'c1','key':'license_model','value':'premium','unit':None,'evidence_ids':['e1'],'provisional_confidence':80}]
        self.v['decisions'].append({**self.v['decisions'][0],'decision_id':'d2','target_id':'k1','target_type':'criterion','outcome':'rejected','final_status':None})
        f,p=self.result();self.assertEqual('available',f['cells'][0]['final_status']);self.assertIsNone(f['criteria'][0]['value'])
    def test_two_active_decisions_conflict(self):
        self.v['decisions'].append({**self.v['decisions'][0],'decision_id':'d2','outcome':'rejected'})
        self.assertIn('E_REVIEW_CONFLICT',{p.code for p in self.result()[1]})
    def test_supersedes_and_target_validation(self):
        self.v['decisions'][0]['supersedes_decision_id']='missing'
        self.assertIn('E_REVIEW_TARGET',{p.code for p in self.result()[1]})
    def test_historical_gap_visible(self):
        self.v['decisions'][0]['historical_checks']={'baseline_supported':None}
        f,p=self.result();self.assertEqual('available',f['cells'][0]['final_status']);self.assertEqual('open',f['cells'][0]['historical_state'])
    def test_review_kind_honest(self):
        self.run['review_policy']='independent_required';self.assertIsNone(self.result()[0]['cells'][0]['final_status'])
    def test_pdf_visual_requirement(self):
        self.r['evidence'][0]['pdf_visual_check']='not_done';self.assertIsNone(self.result()[0]['cells'][0]['final_status'])
    def test_verification_requires_execution(self):
        self.run,self.r,self.v=approved_case('verification');self.v['decisions'][0]['checks']['active_or_guided_execution']=False
        self.assertIsNone(self.result()[0]['cells'][0]['final_status'])
    def test_snapshot_binding(self):
        errors=validate_reviews(self.run,self.r,{'research_sha256':'1'*64},self.v,self.catalog)
        self.assertIn('E_SNAPSHOT_HASH',{x.code for x in errors})
    def test_evidence_cannot_be_borrowed(self):
        self.v['decisions'][0]['evidence_ids']=['missing'];self.assertTrue(any(p.code.startswith('E_') for p in self.result()[1]))
    def test_empty_search_can_be_reviewed_without_fake_product(self):
        self.r['candidates']=[];self.r['evidence']=[];self.r['coverage'][0]['candidate_ids']=[]
        self.v['decisions']=[{**self.v['decisions'][0],'target_type':'coverage','target_id':self.r['coverage'][0]['coverage_id'],'final_status':'no_info','evidence_ids':[]}]
        self.assertEqual('no_info',self.result()[0]['cells'][0]['final_status'])
