import copy,unittest
from helpers import *
from helpers import derive_fixture_final as derive_final
try:
    from compare_matrices import compare_final
except ImportError:compare_final=None
class CompareTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(callable(compare_final),'structured comparison missing');self.run,r,v=approved_case();v['decisions'][0]['historical_checks']={'baseline_supported':True,'historical_scope_matches':True,'historical_evidence_ids':['e1'],'reason':'Synthetic same status at baseline'};self.new,_=derive_final(self.run,r,v,catalog_fixture());self.old=copy.deepcopy(self.new);self.old['current_as_of']=self.run['baseline_as_of']
    def event(self,d):
        self.old['cells'][0]['final_status']='planned';self.old['cells'][0]['products'][0].update(claim_status='planned',approved_profiles=[]);self.new['cells'][0]['historical_state']='open'
        self.new['cells'][0]['products'][0].update(historical_state='open',historical_claim=None,historical_evidence_ids=[],event_evidence_ids=['e1'])
        self.new['evidence'][0].update(temporal_basis='dated_event',event_type='availability_start',event_date=d,supports_fields=['status','event_date'])
        return compare_final(self.old,self.new,self.run)[0][0]
    def test_1999_not_new(self):self.assertNotEqual('new',self.event('1999-01-01')['delta_type'])
    def test_baseline_boundary_excluded(self):self.assertNotEqual('new',self.event('2026-06-29')['delta_type'])
    def test_current_boundary_included(self):self.assertEqual('new',self.event('2026-10-19')['delta_type'])
    def test_future_excluded(self):self.assertNotEqual('new',self.event('2026-10-20')['delta_type'])
    def test_missing_new_cell_not_removed(self):
        self.new['cells']=[];changes,problems=compare_final(self.old,self.new,self.run)
        self.assertIn('E_SCOPE_MISSING',{p.code for p in problems});self.assertFalse(any(x['delta_type']=='removed' for x in changes))
    def test_out_of_scope_not_discontinued(self):
        self.new['scope']['company_ids']=['abb'];changes,p=compare_final(self.old,self.new,self.run)
        self.assertTrue(any(c['change_cause']=='scope_change' for c in changes));self.assertFalse(any(c['market_change']=='yes' for c in changes))
    def test_unknown_old_not_new(self):
        self.old['cells'][0]['final_status']=None;row=compare_final(self.old,self.new,self.run)[0][0];self.assertNotEqual('new',row['delta_type'])
    def test_old_source_found_now(self):
        self.old['cells'][0].update(final_status='no_info',products=[],approved_candidate_ids=[],approved_profiles=[],historical_state='not_applicable');row=compare_final(self.old,self.new,self.run)[0][0]
        self.assertEqual('baseline_correction',row['change_cause']);self.assertEqual('no',row['market_change'])
    def test_retrieval_language_order_not_delta(self):
        self.new['sources'][0]['retrieved_at']='2026-10-18';self.new['language']='en'
        self.assertEqual('unchanged',compare_final(self.old,self.new,self.run)[0][0]['delta_type'])
    def test_new_url_source_change(self):
        self.new['sources'][0]['url']='https://example.invalid/new';row=compare_final(self.old,self.new,self.run)[0][0]
        self.assertEqual('source_change',row['change_cause']);self.assertEqual('no',row['market_change'])
    def test_explicit_discontinuation(self):
        self.new['cells'][0]['final_status']='not_available';self.new['cells'][0]['products'][0].update(claim_status='not_available',historical_state='open',historical_claim=None,historical_evidence_ids=[],event_evidence_ids=['e1'],negative_scope='category',approved_profiles=[])
        self.new['evidence'][0].update(temporal_basis='dated_event',event_type='discontinuation',event_date='2026-10-01',supports_fields=['status','event_date'])
        self.assertEqual('removed',compare_final(self.old,self.new,self.run)[0][0]['delta_type'])
    def test_partial_time_interval(self):self.assertNotEqual('new',self.event('2026')['delta_type'])

