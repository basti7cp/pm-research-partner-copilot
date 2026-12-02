"""Regression checks found during final author self-review."""
import copy,tempfile,unittest
from pathlib import Path
from helpers import *
from contracts import validate_contract
from helpers import derive_fixture_final as derive_final
from build_excel import build_report_sheets
from xlsx_writer import write_xlsx
from compare_matrices import compare_final
class FinalReviewTests(unittest.TestCase):
    def setUp(self):self.run,self.r,self.v=approved_case();self.cat=catalog_fixture()
    def test_protocols_must_be_explicitly_approved(self):
        self.r['candidates'][0]['communication_profiles'].append('Modbus TCP')
        f,p=derive_final(self.run,self.r,self.v,self.cat)
        self.assertNotIn('Modbus TCP',f['cells'][0]['approved_profiles'])
    def test_criterion_requires_own_field_evidence(self):
        self.r['criteria']=[{'criterion_id':'k1','candidate_id':'c1','key':'license_model','value':'FREE','unit':None,'evidence_ids':['e1'],'provisional_confidence':99}]
        self.v['decisions'].append({**self.v['decisions'][0],'decision_id':'d2','target_type':'criterion','target_id':'k1','confidence':99})
        f,p=derive_final(self.run,self.r,self.v,self.cat);self.assertIsNone(f['criteria'][0]['value']);self.assertNotEqual('approved',f['content_release'])
    def test_unresolved_contradiction_blocks_candidate(self):
        e=copy.deepcopy(self.r['evidence'][0]);e.update(evidence_id='contra',relationship='contradicts')
        self.r['evidence'].append(e);self.r['candidates'][0]['evidence_ids'].append('contra')
        f,p=derive_final(self.run,self.r,self.v,self.cat);self.assertIsNone(f['cells'][0]['final_status'])
    def test_malformed_references_report_not_crash(self):
        self.r['coverage'][0]['candidate_ids']=17
        self.assertTrue(validate_contract(self.run,self.r,self.cat))
    def test_title_wraps_and_has_height(self):
        self.run['run_id']='long-identifier-'*10
        f,_=derive_final(self.run,self.r,self.v,self.cat)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'x.xlsx';write_xlsx(p,build_report_sheets(self.run,f,[],self.cat))
            import openpyxl
            w=openpyxl.load_workbook(p);self.assertTrue(w.worksheets[0]['A1'].alignment.wrap_text);self.assertGreater(w.worksheets[0].row_dimensions[1].height,30)
    def test_english_display(self):
        self.run['language']='en';f,_=derive_final(self.run,self.r,self.v,self.cat)
        sheets=build_report_sheets(self.run,f,[],self.cat)
        source=next(s for s in sheets if s['name']=='Sources');self.assertIn('Evidence ID',str(source['rows'][0]))
    def test_delta_color(self):
        f,_=derive_final(self.run,self.r,self.v,self.cat)
        changes=[{'coverage_id':f['cells'][0]['coverage_id'],'delta_type':'new','change_cause':'market_event','market_change':'yes'}]
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'x.xlsx';write_xlsx(p,build_report_sheets(self.run,f,changes,self.cat))
            import openpyxl
            w=openpyxl.load_workbook(p);s=w['Delta- und Change-Log'];col=[c.value for c in s[1]].index('Delta')+1;self.assertEqual('FF5B9BD5',s.cell(2,col).fill.fgColor.rgb)
    def test_unreviewed_event_not_market_new(self):
        f,_=derive_final(self.run,self.r,self.v,self.cat);old=copy.deepcopy(f);old['cells'][0]['final_status']='planned';old['cells'][0]['products'][0].update(claim_status='planned',historical_state='supported',historical_evidence_ids=['e1']);f['cells'][0]['historical_state']='open'
        e=copy.deepcopy(f['evidence'][0]);e.update(evidence_id='unreviewed-event',temporal_basis='dated_event',event_type='availability_start',event_date='2026-10-01');f['evidence'].append(e)
        self.assertNotEqual('new',compare_final(old,f,self.run)[0][0]['delta_type'])
    def test_multiple_modes_with_unknown_solution_sort_stable(self):
        f,_=derive_final(self.run,self.r,self.v,self.cat);old=copy.deepcopy(f)
        p=copy.deepcopy(f['cells'][0]['products'][0]);p['solution_name']='Named solution';f['cells'][0]['products'].append(p)
        self.assertTrue(compare_final(old,f,self.run)[0])
    def test_unknown_review_target_reports_error(self):
        self.v['decisions'][0]['target_id']='missing'
        f,p=derive_final(self.run,self.r,self.v,self.cat);self.assertIn('E_REVIEW_TARGET',{x.code for x in p})
    def test_both_unreviewed_remain_visible_as_unclear(self):
        f,_=derive_final(self.run,self.r,self.v,self.cat)
        f['cells'][0].update(final_status=None,complete=False)
        changes,problems=compare_final(copy.deepcopy(f),f,self.run)
        self.assertEqual('unclear',changes[0]['delta_type'])
        self.assertEqual('unknown',changes[0]['market_change'])
        self.assertIn('W_DELTA_UNCLEAR',{p.code for p in problems})

