import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from helpers import *
from storage import write_json_atomic,read_json,sha256_file
ROOT=Path(__file__).resolve().parents[1]
class PipelineV2Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.base=Path(self.tmp.name);self.rd=self.base/'run';self.rd.mkdir()
        self.catalog=self.base/'catalog.json';write_json_atomic(self.catalog,catalog_fixture())
        self.original=self.base/'original.csv';self.original.write_text('company,measurement_principle,technology,status,product\nKROHNE,Coriolis,Ethernet-APL,verfügbar,Synthetic\n')
        self.run=run_fixture(['krohne','abb'],['coriolis','pressure'],['ethernet_apl','poe','podl'])
        self.run['baseline_sha256']=sha256_file(self.original);self.run['catalog_ref']={'path':str(self.catalog),'sha256':sha256_file(self.catalog)}
        write_json_atomic(self.rd/'run.json',self.run)
        self.registry=self.base/'baselines.json';write_json_atomic(self.registry,{'schema_version':'1.0','baselines':[{
          'baseline_id':self.run['baseline_id'],'route_id':'ethernet','as_of':'2026-06-29','original_path':str(self.original),
          'original_sha256':self.run['baseline_sha256'],'normalized_path':None,'approval_state':'legacy_unreviewed'}]})
    def cmd(self,op,*extra,expected=0):
        p=subprocess.run([sys.executable,str(ROOT/'scripts/run_pipeline.py'),op,'--technical-test','--run-dir',str(self.rd),'--catalog',str(self.catalog),'--baselines',str(self.registry),*extra],capture_output=True,text=True)
        self.assertEqual(expected,p.returncode,p.stdout+p.stderr);return p
    def test_import_has_no_side_effect(self):
        p=subprocess.run([sys.executable,'-c',"import sys;sys.path.insert(0,'scripts');import run_pipeline;print('IMPORTED')"],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(0,p.returncode,p.stdout+p.stderr);self.assertEqual('IMPORTED',p.stdout.strip())
    def test_partial_round_and_hash_protection(self):
        self.cmd('init');self.cmd('init')
        self.assertEqual(12,len(read_json(self.rd/'research.json')['coverage']))
        self.cmd('freeze','--round','round-001');self.cmd('build','--round','round-001',expected=2)
        self.cmd('build','--round','round-001','--allow-partial')
        m=read_json(self.rd/'output/round-001/manifest.json');self.assertIsNone(m['review_hash'])
        self.cmd('build','--round','round-001','--allow-partial',expected=1)
        p=self.rd/'snapshots/round-001.json';p.write_text(p.read_text()+' ')
        self.cmd('validate','--round','round-001',expected=1)
    def test_original_hash_mismatch(self):
        self.original.write_text('changed');self.cmd('init',expected=1)
    def test_import_preserves_original_and_work(self):
        self.cmd('init');before=self.original.read_bytes()
        self.cmd('import-legacy','--input',str(self.original),'--format','csv')
        self.assertEqual(before,self.original.read_bytes());self.assertEqual(1,len(read_json(self.rd/'research.json')['candidates']))
        self.cmd('import-legacy','--input',str(self.original),'--format','csv',expected=1)
    def test_completed_synthetic_round(self):
        self.cmd('init');r=read_json(self.rd/'research.json');_,one,v=approved_case()
        r.update({k:copy.deepcopy(one[k]) for k in ['candidates','sources','evidence']})
        rows=[];searches=[]
        for i,c in enumerate(r['coverage']):
            q='q'+str(i+1);c.update(research_state='searched',review_state='completed',search_ids=[q])
            searches.append({'search_id':q,'coverage_ids':[c['coverage_id']],'query':'synthetic test','executed_at':'2026-10-19','outcome':'no_sufficient_evidence','result_source_ids':[]})
            if c['coverage_id']=='krohne|coriolis|ethernet_apl':
                c['candidate_ids']=['c1'];r['candidates'][0]['search_ids']=[q];d=copy.deepcopy(v['decisions'][0])
            else:d={**copy.deepcopy(v['decisions'][0]),'target_type':'coverage','target_id':c['coverage_id'],'final_status':'no_info','evidence_ids':[]}
            d['decision_id']='d'+str(i+1);rows.append(d)
        r['searches']=searches;write_json_atomic(self.rd/'research.json',r,overwrite=True)
        self.cmd('freeze','--round','round-002');receipt=read_json(self.rd/'snapshots/round-002.receipt.json')
        v.update(snapshot_ref='round-002.json',snapshot_sha256=receipt['research_sha256'],decisions=rows)
        from helpers import synthetic_review_with_assessments
        write_json_atomic(self.rd/'reviews/round-002.json',synthetic_review_with_assessments(read_json(self.rd/'run.json'),r,v))
        self.cmd('build','--round','round-002')
        f=read_json(self.rd/'output/round-002/final.json');self.assertEqual('approved',f['content_release']);self.assertTrue(f['coverage_complete'])
        import openpyxl
        w=openpyxl.load_workbook(self.rd/'output/round-002/market_intelligence.xlsx');self.assertEqual('PROFINET',w['Ethernet-APL Matrix']['B5'].value)
    def test_catalog_drift(self):
        self.cmd('init');self.catalog.write_text(self.catalog.read_text()+' ');self.cmd('freeze','--round','round-001',expected=1)
    def test_run_immutable_since_init(self):
        self.cmd('init');self.run['current_as_of']='2026-10-18';write_json_atomic(self.rd/'run.json',self.run,overwrite=True)
        self.cmd('freeze','--round','round-001',expected=1)

