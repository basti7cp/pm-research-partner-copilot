import copy,tempfile,unittest
from pathlib import Path
from helpers import *
from helpers import derive_fixture_final as derive_final
from xlsx_writer import write_xlsx
try:
    from build_excel import build_report_sheets
except ImportError:build_report_sheets=None
class ExcelTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(callable(build_report_sheets),'structured Excel builder missing')
        self.run,r,v=approved_case();self.f,_=derive_final(self.run,r,v,catalog_fixture());self.catalog=catalog_fixture()
    def sheets(self):return build_report_sheets(self.run,self.f,[],self.catalog)
    def load(self,sheets):
        import openpyxl
        td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);p=Path(td.name)/'report.xlsx'
        write_xlsx(p,sheets);return openpyxl.load_workbook(p),p
    def test_apl_text_and_color_separate(self):
        w,p=self.load(self.sheets());self.assertEqual('PROFINET',w['Ethernet-APL Matrix']['B5'].value)
        self.assertEqual('FF70AD47',w['Ethernet-APL Matrix']['B5'].fill.fgColor.rgb)
    def test_poe_podl_both_not_overwritten(self):
        self.run['scope']['technology_ids']=['poe','podl'];c=copy.deepcopy(self.f['cells'][0])
        self.f['cells']=[{**c,'technology_id':t,'coverage_id':'krohne|coriolis|'+t} for t in ['poe','podl']]
        w,p=self.load(self.sheets());self.assertEqual('PoE + PoDL',w['PoE-PoDL Matrix']['B5'].value)
    def test_unreviewed_draft_visible(self):
        self.f['coverage_complete']=False;self.f['content_release']='partial';self.f['cells'][0].update(final_status=None,complete=False,work_state='review_open')
        w,p=self.load(self.sheets());self.assertIn('ENTWURF',w.worksheets[0]['A1'].value);self.assertEqual('Review offen',w.worksheets[0]['B5'].value)
    def test_sheet_names_valid(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):write_xlsx(Path(td)/'bad.xlsx',[{'name':'PoE / PoDL','rows':[],'widths':[]}])
    def test_independent_open(self):
        w,p=self.load(self.sheets());self.assertIn('Prüfstand',w.sheetnames)
    def test_filters_freeze_and_source_ids(self):
        w,p=self.load(self.sheets());s=w['Quellenverzeichnis'];self.assertEqual('D2',s.freeze_panes);self.assertTrue(s.auto_filter.ref)
        self.assertIn('e1',str(list(s.values)));self.assertIn('c1',str(list(s.values)))
    def test_xml_chars(self):
        self.f['sources'][0]['title']='ä & <title>';w,p=self.load(self.sheets());self.assertIn('ä & <title>',str(list(w['Quellenverzeichnis'].values)))
        sheets=self.sheets();sheets[0]['rows'].append(['illegal\x01'])
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaisesRegex(ValueError,'E_XML_CHAR'):write_xlsx(Path(td)/'bad.xlsx',sheets)
    def test_empty_change_log_excludes_unchanged(self):
        sheets=build_report_sheets(self.run,self.f,[{'delta_type':'unchanged'}],self.catalog)
        w,p=self.load(sheets);self.assertNotIn('unchanged',str(list(w['Delta- und Change-Log'].values)))

