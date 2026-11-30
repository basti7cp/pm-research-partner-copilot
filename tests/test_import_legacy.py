import copy,csv,hashlib,tempfile,unittest
from pathlib import Path
from helpers import *
try:
    from import_legacy import import_legacy_csv,import_baseline01_xlsx
except ImportError:
    import_legacy_csv=import_baseline01_xlsx=None
class ImportTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(callable(import_legacy_csv),'legacy importer missing')
        self.run=run_fixture();self.catalog=catalog_fixture()
    def imp(self,row):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'x.csv'
            with p.open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(row));w.writeheader();w.writerow(row)
            before=p.read_bytes();result=import_legacy_csv(p,self.run,self.catalog);self.assertEqual(before,p.read_bytes());return result
    def test_podl_not_both(self):
        r,report=self.imp({'company':'JUMO','measurement_principle':'Druck','technology':'PoE / PoDL','status':'PoDL','product':'DELOS S02'})
        self.assertEqual(1,len(r['candidates']));self.assertTrue(r['candidates'][0]['coverage_id'].endswith('|podl'))
    def test_combined_no_info_unreviewed(self):
        r,report=self.imp({'company':'JUMO','measurement_principle':'Druck','technology':'PoE / PoDL','status':'keine Infos'})
        self.assertEqual([],r['candidates']);self.assertTrue(all(x['provisional_status'] is None for x in r['coverage']))
        self.assertEqual(1,len(report['rows']))
    def test_profile_preserved(self):
        text='PROFINET / Modbus TCP over Ethernet-APL'
        r,_=self.imp({'company':'ABB','measurement_principle':'Coriolis','technology':'Ethernet-APL','status':'verfügbar','product':'CoriolisMaster','communication_profile':text})
        self.assertIn(text,r['candidates'][0]['communication_profiles']);self.assertTrue(r['candidates'][0]['open_gaps'])
    def test_german_date_note(self):
        text='2022/2026 Produktunterlagen; Abruf 29.06.2026'
        r,report=self.imp({'company':'ABB','measurement_principle':'Coriolis','technology':'Ethernet-APL','status':'verfügbar','product':'Family A; Family B','publication_date':text,'source':'test','link':'https://example.invalid'})
        self.assertIsNone(r['sources'][0]['publication_date']);self.assertEqual(text,r['sources'][0]['date_note']);self.assertEqual(1,len(r['candidates']))
    def test_mapping_failure_visible(self):
        r,report=self.imp({'company':'ABB','measurement_principle':'unknown','technology':'Ethernet-APL'})
        self.assertEqual('unmapped',report['rows'][0]['mapping_state']);self.assertEqual([],r['candidates'])
    def test_original_baseline(self):
        p=Path('data/baselines/original/ausgangsmatrix-01.xlsx');before=hashlib.sha256(p.read_bytes()).hexdigest()
        r,report=import_baseline01_xlsx(p,self.run,self.catalog)
        self.assertEqual(288,len(r['coverage']));self.assertEqual(192,len(report['rows']))
        self.assertEqual(before,hashlib.sha256(p.read_bytes()).hexdigest());self.assertEqual('2026-06-29',self.run['baseline_as_of'])
        self.assertFalse(any(c['research_state']=='searched' for c in r['coverage']))
        from contracts import validate_contract
        self.assertEqual([],validate_contract(self.run,r,self.catalog))
