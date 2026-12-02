"""FIX-12: independent structural readback; not a visual print renderer."""
import copy
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from helpers import approved_case, catalog_fixture, derive_fixture_final, run_fixture, empty_research
from build_excel import build_report_sheets
from excel_layout import (apply_layout, layout_findings, row_heights, estimated_lines,
                          cell_units, BRAND_BLUE, BRAND_GREY, BRAND_TINT, MAX_CELL_UNITS)
from xlsx_writer import write_xlsx, STYLE, styles_xml

class Fix12Tests(unittest.TestCase):
    def setUp(self):
        self.cat=catalog_fixture();self.run,r,v=approved_case()
        self.final,_=derive_fixture_final(self.run,r,v,self.cat)

    def sheets(self):
        return build_report_sheets(self.run,self.final,[],self.cat)

    def load(self,sheets=None):
        import openpyxl
        td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup)
        p=Path(td.name)/"test.xlsx"
        write_xlsx(p,self.sheets() if sheets is None else sheets)
        w=openpyxl.load_workbook(p);self.addCleanup(w.close)
        return w,p

    def full(self):
        self.run=run_fixture()
        self.final["cells"]=[{**c,"final_status":None,"complete":False,"work_state":"not_started",
            "products":[],"approved_candidate_ids":[],"approved_profiles":[],"historical_state":"open"} for c in empty_research(self.run,self.cat)["coverage"]]
        self.final.update(content_release="partial",coverage_complete=False,historical_claims=[],historical_tasks=[])

    def test_partial_matrix_A4(self):
        w,_=self.load();s=w["Ethernet-APL Matrix"]
        self.assertEqual(9,s.page_setup.paperSize)
        self.assertEqual("landscape",s.page_setup.orientation)

    def test_full_scope_A3_and_six_sheets(self):
        self.full();w,_=self.load()
        self.assertEqual(6,len(w.sheetnames))
        for name in ("Ethernet-APL Matrix","PoE-PoDL Matrix"):
            self.assertEqual(8,w[name].page_setup.paperSize)

    def test_fit_width_unlimited_height(self):
        w,_=self.load();s=w["Ethernet-APL Matrix"]
        self.assertTrue(s.sheet_properties.pageSetUpPr.fitToPage)
        self.assertEqual((1,0),(s.page_setup.fitToWidth,s.page_setup.fitToHeight))

    def test_detail_scale_not_fit(self):
        w,_=self.load()
        for name in ("Quellenverzeichnis","Delta- und Change-Log","Prüfstand"):
            s=w[name];self.assertEqual(8,s.page_setup.paperSize)
            self.assertEqual(100,s.page_setup.scale);self.assertFalse(s.sheet_properties.pageSetUpPr.fitToPage)
            self.assertEqual("landscape",s.page_setup.orientation)

    def test_every_print_area_includes_last_cell(self):
        self.full();w,_=self.load()
        from openpyxl.utils import get_column_letter
        for s in w.worksheets:
            self.assertTrue(str(s.print_area).endswith("$"+get_column_letter(s.max_column)+"$"+str(s.max_row)))

    def test_matrix_legends_not_filtered_but_printed(self):
        self.full();w,_=self.load()
        for name in ("Ethernet-APL Matrix","PoE-PoDL Matrix"):
            s=w[name];self.assertEqual("A4:I16",s.auto_filter.ref)
            self.assertGreater(s.max_row,16);self.assertIn("$I$"+str(s.max_row),str(s.print_area))

    def test_small_matrix_filter(self):
        w,_=self.load();self.assertEqual("A4:B5",w["Ethernet-APL Matrix"].auto_filter.ref)

    def test_empty_change_log_print_area_and_filter(self):
        w,_=self.load();s=w["Delta- und Change-Log"]
        self.assertEqual("A1:X1",s.auto_filter.ref);self.assertTrue(str(s.print_area).endswith("$X$1"))

    def test_repeat_rows_and_columns(self):
        w,_=self.load()
        expected={"Ethernet-APL Matrix":("$1:$4","$A:$A"),
                  "Quellenverzeichnis":("$1:$1","$A:$C"),"Delta- und Change-Log":("$1:$1","$A:$D"),
                  "Prüfstand":("$1:$1","$A:$B"),"Management Summary":("$1:$2",None)}
        for name,(rows,cols) in expected.items():
            self.assertEqual((rows,cols),(w[name].print_title_rows,w[name].print_title_cols))

    def test_freeze_panes_and_filters(self):
        w,_=self.load()
        self.assertEqual(["B5","D2","C2","A3","C2"],[s.freeze_panes for s in w.worksheets])
        sources=w["Quellenverzeichnis"];self.assertEqual(f"A1:AO{sources.max_row}",sources.auto_filter.ref)
        self.assertEqual("A1:Q2",w["Prüfstand"].auto_filter.ref)
        self.assertIsNone(w["Management Summary"].auto_filter.ref)

    def test_summary_section_breaks_advisory(self):
        sheet=next(s for s in self.sheets() if s["name"]=="Management Summary")
        self.assertEqual(6,len(sheet["section_rows"]))
        w,_=self.load();s=w["Management Summary"]
        self.assertEqual([r-1 for r in sheet["section_rows"][2:]],[b.id for b in s.row_breaks.brk])
        self.assertEqual(9,s.page_setup.paperSize)
        self.assertTrue(s.sheet_properties.pageSetUpPr.fitToPage)

    def test_approved_footer_keeps_export_checks_separate(self):
        w,_=self.load()
        for s in w.worksheets:
            self.assertIn("FACHLICH FREIGEGEBEN",s.oddFooter.left.text)
            self.assertIn("Exportprüfung separat",s.oddFooter.left.text)
            self.assertIn(self.run["run_id"],s.oddFooter.center.text)
            self.assertIn("&P",s.oddFooter.right.text)
            self.assertIn("&N",s.oddFooter.right.text)
            self.assertIn(self.run["current_as_of"],s.oddHeader.right.text)

    def test_draft_on_every_sheet(self):
        self.final["content_release"]="partial";w,_=self.load()
        self.assertTrue(all("ENTWURF" in s.oddFooter.left.text for s in w.worksheets))

    def test_english_layout(self):
        self.run["language"]="en";self.final["content_release"]="partial";w,_=self.load()
        self.assertIn("Sources",w.sheetnames);self.assertIn("Change log",w.sheetnames);self.assertIn("Review status",w.sheetnames)
        self.assertEqual("D2",w["Sources"].freeze_panes)
        self.assertTrue(all("DRAFT" in s.oddFooter.left.text and "As of:" in s.oddHeader.right.text for s in w.worksheets))

    def test_header_ampersand_is_literal_xml(self):
        self.run["run_id"]="fixture&A &P"
        w,p=self.load()
        with ZipFile(p) as z:
            xml=ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        ns={"m":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        footer=xml.find("m:headerFooter/m:oddFooter",ns).text
        self.assertIn("fixture&&A &&P",footer)

    def test_long_run_reference_is_bounded(self):
        self.run["run_id"]="long-run-"*40
        s=self.sheets()[0];footer=s["print_layout"]["footer"]
        self.assertLessEqual(len(footer),255);self.assertIn("…#",footer)
        self.assertIn(self.run["run_id"],s["rows"][0][0][0])

    def test_long_word_wrap_and_explicit_newlines(self):
        self.assertGreater(estimated_lines("https://example.invalid/"+"x"*200,25),1)
        self.assertGreaterEqual(estimated_lines("first\nsecond\nthird",30),3)

    def test_merged_title_height(self):
        rows=[[("A title "*30,"title")]]
        self.assertGreater(row_heights(rows,[20,20])[0],row_heights(rows,[20,20],["A1:B1"])[0])

    def test_layout_warning_address_and_no_truncation(self):
        value="https://example.invalid/"+"x"*2000
        sheets=[{"name":"Sources","rows":[["header"],[value]],"widths":[20]}]
        issues=layout_findings(sheets)
        self.assertTrue(any(x["code"]=="W_LAYOUT_OVERFLOW" and x["path"]=="Sources!A2" for x in issues))
        w,_=self.load(sheets);self.assertEqual(value,w["Sources"]["A2"].value)
        self.assertEqual(409,w["Sources"].row_dimensions[2].height)

    def test_cell_limit_rejects_without_creating_file(self):
        s=[{"name":"test","rows":[["a"*(MAX_CELL_UNITS+1)]],"widths":[30]}]
        self.assertIn("E_XLSX_CELL_LIMIT",{x["code"] for x in layout_findings(s)})
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"test.xlsx"
            with self.assertRaisesRegex(ValueError,"E_XLSX_CELL_LIMIT"):write_xlsx(p,s)
            self.assertFalse(p.exists())

    def test_cell_limit_unicode_units(self):
        self.assertEqual(2,cell_units("🙂"))
        s=[{"name":"test","rows":[["🙂"*16384]],"widths":[30]}]
        self.assertIn("E_XLSX_CELL_LIMIT",{x["code"] for x in layout_findings(s)})

    def test_exact_cell_limit_preserved(self):
        value="x"*MAX_CELL_UNITS
        s=[{"name":"test","rows":[[value]],"widths":[70]}]
        self.assertNotIn("E_XLSX_CELL_LIMIT",{x["code"] for x in layout_findings(s)})
        w,_=self.load(s);self.assertEqual(value,w["test"]["A1"].value)

    def test_decorative_brand_colors(self):
        w,_=self.load();s=w["Ethernet-APL Matrix"]
        self.assertEqual("FF"+BRAND_BLUE,s["A1"].fill.fgColor.rgb)
        self.assertEqual("FF"+BRAND_BLUE,s["A4"].fill.fgColor.rgb)
        self.assertEqual("FF"+BRAND_TINT,s["A2"].fill.fgColor.rgb)
        self.assertEqual("FF"+BRAND_GREY,s["A4"].border.bottom.color.rgb)

    def test_all_semantic_fills_unchanged(self):
        expected={"verfügbar":"70AD47","PoE":"70AD47","in Planung":"FFD966","nicht vorhanden":"F8696B",
                  "keine Infos":"BFBFBF","PoDL":"5B9BD5","PoE + PoDL":"00B0F0","Neu":"5B9BD5",
                  "Geändert":"F4B183","Unverändert":"D9E1F2","Entfernt / abgekündigt":"C00000","Unklar":"FFE699"}
        w,_=self.load([{"name":"colors","rows":[[(k,k) for k in expected]],"widths":[24]*len(expected)}])
        self.assertEqual(["FF"+v for v in expected.values()],[c.fill.fgColor.rgb for c in w["colors"][1]])

    def test_apl_profiles_and_numeric_metrics_preserved(self):
        w,_=self.load();self.assertEqual("PROFINET",w["Ethernet-APL Matrix"]["B5"].value)
        self.assertEqual("FF70AD47",w["Ethernet-APL Matrix"]["B5"].fill.fgColor.rgb)
        r=next(r for r in w["Management Summary"].values if r[0]=="Vollständig bearbeitete Positionen")
        self.assertIs(type(r[1]),int);self.assertEqual(1,r[1])

    def test_layout_no_input_mutation(self):
        before=copy.deepcopy((self.run,self.final));self.sheets()
        self.assertEqual(before,(self.run,self.final))
        s={"name":"Quellenverzeichnis","rows":[["x"]],"widths":[20],"freeze_row":1}
        old=copy.deepcopy(s);apply_layout([s],self.run,self.final);self.assertEqual(old,s)

    def test_quoted_sheet_name_defined_name(self):
        w,p=self.load([{"name":"O'Brien","rows":[["x"]],"widths":[20],"freeze_row":1,
            "print_layout":{"paper_size":9,"orientation":"landscape","mode":"fit","fit_to_width":1,"fit_to_height":0,
            "print_area":"$A$1:$A$1","repeat_rows":(1,1),"repeat_cols":None,"row_breaks":[],
            "header":"&Ltest","footer":"&R&P","horizontal_centered":False}}])
        self.assertIn("O''Brien",str(w["O'Brien"].print_area))

    def test_color_print_not_black_and_white(self):
        w,_=self.load()
        self.assertTrue(all(s.page_setup.blackAndWhite is False for s in w.worksheets))
