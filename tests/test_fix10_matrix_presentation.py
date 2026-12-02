import copy
import itertools
import json
import tempfile
import unittest
from pathlib import Path
from helpers import approved_case, catalog_fixture, run_fixture, empty_research, derive_fixture_final
from build_excel import (build_report_sheets, build_review_rows, build_matrix_legend,
                         render_apl_cell, render_power_cell, REVIEW_HEADERS, REVIEW_HEADERS_EN)
from xlsx_writer import write_xlsx

class Fix10MatrixPresentation(unittest.TestCase):
    def setUp(self):
        self.cat=catalog_fixture()
        self.run,r,v=approved_case()
        self.final,_=derive_fixture_final(self.run,r,v,self.cat)
        self.c=self.final["cells"][0]

    def render(self,c=None,en=False):
        return render_apl_cell(self.c if c is None else c,self.cat,en)

    def state(self,status,complete=True,profiles=()):
        c=copy.deepcopy(self.c)
        c.update(final_status=status,complete=complete,approved_profiles=list(profiles),
                 work_state="completed" if complete else "searching")
        return c

    def review(self,final=None,en=False):
        return dict(zip(REVIEW_HEADERS_EN if en else REVIEW_HEADERS,
                        build_review_rows(self.final if final is None else final,self.cat,en)[0]))

    def sheets(self):
        return build_report_sheets(self.run,self.final,[],self.cat)

    def test_existing_profile_text(self):
        self.assertEqual(("PROFINET","verfügbar"),self.render())

    def test_multiple_profiles_sorted_unique(self):
        self.assertEqual(("Modbus TCP / PROFINET","verfügbar"),self.render(self.state("available",profiles=["PROFINET","Modbus TCP","PROFINET"])))

    def test_available_without_profile(self):
        self.assertEqual(("Ethernet-APL","verfügbar"),self.render(self.state("available")))

    def test_only_freigegebene_profiles(self):
        self.final["candidates"][0]["communication_profiles"].append("UNRELEASED")
        self.assertNotIn("UNRELEASED",str(self.review()))
        self.assertEqual(("PROFINET","verfügbar"),self.render())

    def test_no_apl_from_unreleased_profile(self):
        c=self.state(None,False,["PROFINET"])
        self.assertEqual(("In Recherche","normal"),self.render(c))

    def test_status_labels_and_styles(self):
        for status,label in (("planned","in Planung"),("no_info","keine Infos"),("not_available","nicht vorhanden")):
            with self.subTest(status=status):self.assertEqual((label,label),self.render(self.state(status)))

    def test_incomplete_negative_not_final(self):
        for status in ("no_info","not_available"):
            with self.subTest(status=status):self.assertEqual(("In Recherche","normal"),self.render(self.state(status,False)))

    def test_partial_available_and_planned(self):
        self.assertEqual(("PROFINET · In Recherche","verfügbar"),self.render(self.state("available",False,["PROFINET"])))
        self.assertEqual(("in Planung · In Recherche","in Planung"),self.render(self.state("planned",False)))

    def test_review_separate_values(self):
        r=self.review()
        self.assertEqual(("KROHNE","Coriolis","Ethernet-APL","verfügbar","PROFINET"),
            tuple(r[k] for k in ("Unternehmen","Messprinzip","Technologie","Fachstatus","Freigegebene Kommunikationsprofile")))
        self.assertEqual(17,len(r))

    def test_review_open_empty_status(self):
        self.c.update(final_status=None,complete=False,work_state="blocked",products=[],approved_candidate_ids=[],approved_profiles=[])
        r=self.review()
        self.assertEqual("",r["Fachstatus"]);self.assertEqual("",r["Freigegebene Kommunikationsprofile"])
        self.assertEqual("Blockiert",r["Bearbeitungsstand"])

    def test_review_partial_positive(self):
        self.c.update(complete=False,work_state="searching")
        r=self.review()
        self.assertEqual("verfügbar",r["Fachstatus"]);self.assertEqual("In Recherche",r["Bearbeitungsstand"])

    def test_profile_mapping_evidence_specific(self):
        p=self.review()["Produktbezogene Profilzuordnung"][0]
        self.assertEqual("c1",p["candidate_id"]);self.assertEqual(["PROFINET"],p["approved_profiles"])
        self.assertEqual({"PROFINET":["e1"]},p["profile_evidence_ids"])
        self.assertEqual(["e1"],self.review()["Evidenz-IDs"])

    def test_multiple_products_no_union_inheritance(self):
        p=copy.deepcopy(self.c["products"][0])
        p.update(candidate_id="c2",product_scope="Synthetic B",product_scope_id="b",approved_profiles=["Modbus TCP"],evidence_ids=["e2"])
        self.c["products"].append(p);self.c["approved_candidate_ids"].append("c2")
        self.c["approved_profiles"]=["Modbus TCP","PROFINET"]
        self.final["evidence_review"].append({"target_type":"candidate","target_id":"c2","target_released":True,
            "usage":"decisive","effective_fields":["communication_profiles"],"effective_profiles":["Modbus TCP"],"evidence_id":"e2"})
        r=self.review();m=r["Produktbezogene Profilzuordnung"]
        self.assertEqual(["PROFINET"],m[0]["approved_profiles"]);self.assertEqual(["Modbus TCP"],m[1]["approved_profiles"])
        self.assertEqual({"Modbus TCP":["e2"]},m[1]["profile_evidence_ids"])
        self.assertEqual(["e1","e2"],r["Evidenz-IDs"])

    def test_context_history_unreleased_not_profile_evidence(self):
        base={"target_id":"c1","target_type":"candidate","target_released":True,"usage":"decisive",
            "effective_fields":["communication_profiles"],"effective_profiles":["PROFINET"]}
        for eid,change in (("context",{"usage":"context"}),("historic",{"target_type":"historical_candidate"}),
                           ("unreleased",{"target_released":False}),("status",{"effective_fields":["status"]}),
                           ("wrong",{"target_id":"different"}),("not-product",{})):
            self.final["evidence_review"].append(dict(base,evidence_id=eid) | change)
            if eid!="not-product":self.c["products"][0]["evidence_ids"].append(eid)
        self.assertEqual({"PROFINET":["e1"]},self.review()["Produktbezogene Profilzuordnung"][0]["profile_evidence_ids"])

    def test_missing_audit_does_not_invent_profile_link(self):
        self.final["evidence_review"]=[]
        self.assertEqual({"PROFINET":[]},self.review()["Produktbezogene Profilzuordnung"][0]["profile_evidence_ids"])

    def test_legacy_candidate_id_preserved(self):
        self.c["products"]=[];self.c["approved_candidate_ids"]=["legacy-c"]
        self.assertEqual([{"candidate_id":"legacy-c"}],self.review()["Produktbezogene Profilzuordnung"])

    def test_category_plan_and_mode_preserved(self):
        p=self.c["products"][0];p.update(scope_kind="category",claim_status="planned",mode="test",approved_profiles=[])
        self.c.update(final_status="planned",approved_profiles=[])
        r=self.review();m=r["Produktbezogene Profilzuordnung"][0]
        self.assertTrue(r["Freigegebene Produkte / Lösungen"].startswith("Kategorieplanung: "))
        self.assertEqual(("category","planned","test",[]),(m["scope_kind"],m["claim_status"],m["mode"],m["approved_profiles"]))

    def test_power_all_complete_status_combinations(self):
        for a,b in itertools.product(("available","planned","no_info","not_available"),repeat=2):
            with self.subTest(poe=a,podl=b):
                expected=("PoE + PoDL" if a==b=="available" else "PoE" if a=="available" else "PoDL" if b=="available"
                          else "in Planung" if "planned" in (a,b) else "nicht vorhanden" if a==b=="not_available" else "keine Infos")
                self.assertEqual((expected,expected),render_power_cell([self.state(a),self.state(b)],["poe","podl"],self.cat,False))

    def test_power_independent_review_rows(self):
        self.final["cells"]=[]
        for tech,status in (("poe","available"),("podl","planned")):
            c=self.state(status);c.update(technology_id=tech,coverage_id="krohne|coriolis|"+tech,products=[],approved_candidate_ids=[])
            self.final["cells"].append(c)
        r=build_review_rows(self.final,self.cat,False)
        self.assertEqual([["PoE","verfügbar"],["PoDL","in Planung"]],[x[3:5] for x in r])

    def test_power_partial_and_single_scope(self):
        self.assertEqual(("PoE\nPoDL: In Recherche","PoE"),render_power_cell([self.state("available"),self.state(None,False)],["poe","podl"],self.cat,False))
        self.assertEqual(("PoDL","PoDL"),render_power_cell([self.state("available")],["podl"],self.cat,False))

    def test_reverse_power_scope_order_keeps_canonical_style(self):
        self.assertEqual(("PoE + PoDL","PoE + PoDL"),render_power_cell([self.state("available"),self.state("available")],["podl","poe"],self.cat,False))

    def test_legends_separate_and_localised(self):
        for en in (False,True):
            apl=build_matrix_legend(["ethernet_apl"],en);power=build_matrix_legend(["poe","podl"],en)
            self.assertNotIn("PoE",str(apl));self.assertNotIn("PoDL",str(apl))
            self.assertIn(("PoE + PoDL","PoE + PoDL"),[r[0] for r in power])
            self.assertIn(("available" if en else "verfügbar","verfügbar"),[r[0] for r in apl])
            self.assertNotIn("PoDL",str(build_matrix_legend(["poe"],en)))

    def test_language_preserves_raw_product_names(self):
        self.c["products"][0]["product_scope"]="Druck"
        self.run["language"]="en"
        r=self.review(en=True)
        self.assertEqual("available",r["Content status"]);self.assertEqual("Druck",r["Approved products / solutions"])
        self.assertEqual("Druck",r["Product-specific profile mapping"][0]["product_scope"])
        s=next(s for s in self.sheets() if s["name"]=="Review status")
        self.assertEqual("Druck",s["rows"][1][6])

    def test_history_preserved(self):
        h={"coverage_id":self.c["coverage_id"],"candidate_id":"old","product_scope":"Historic product","as_of":"2026-06-29",
           "historical_state":"open","work_state":"not_started","gap_reason":"historic gap"}
        self.final["historical_claims"]=[h,dict(h,candidate_id="old2",historical_state="supported",status="planned",evidence_ids=["eh"])]
        r=self.review()
        self.assertIn("historic gap",r["Historisch offene Kandidaten"]);self.assertIn("eh",r["Historisch belegte Kandidaten"])

    def test_full_scope_288_rows_six_sheets_and_no_mutation(self):
        self.run=run_fixture()
        cells=[]
        for cov in empty_research(self.run,self.cat)["coverage"]:
            cells.append({**cov,"final_status":None,"complete":False,"work_state":"not_started",
                          "products":[],"approved_candidate_ids":[],"approved_profiles":[],"historical_state":"open"})
        self.final.update(cells=cells,content_release="partial",coverage_complete=False,historical_claims=[])
        before=copy.deepcopy(self.final);sheets=self.sheets()
        self.assertEqual(6,len(sheets))
        s=next(s for s in sheets if s["name"]=="Prüfstand")
        self.assertEqual(289,len(s["rows"]));self.assertEqual(288,len({r[0] for r in s["rows"][1:]}))
        self.assertEqual("A1:Q289",s["auto_filter"])
        self.assertEqual(before,self.final)

    def test_real_xlsx_review_and_matrix_consistency(self):
        import openpyxl
        for en in (False,True):
            self.run["language"]="en" if en else "de"
            before=copy.deepcopy(self.final)
            with tempfile.TemporaryDirectory() as td:
                path=Path(td)/"test.xlsx";write_xlsx(path,self.sheets())
                w=openpyxl.load_workbook(path)
                try:
                    a=w["Ethernet-APL Matrix"]["B5"]
                    self.assertEqual("PROFINET",a.value);self.assertEqual("FF70AD47",a.fill.fgColor.rgb)
                    s=w["Review status" if en else "Prüfstand"]
                    rows=list(s.values);r=dict(zip(rows[0],rows[1]))
                    self.assertEqual("available" if en else "verfügbar",r["Content status" if en else "Fachstatus"])
                    self.assertEqual("PROFINET",r["Approved communication profiles" if en else "Freigegebene Kommunikationsprofile"])
                    m=json.loads(r["Product-specific profile mapping" if en else "Produktbezogene Profilzuordnung"])
                    self.assertEqual({"PROFINET":["e1"]},m[0]["profile_evidence_ids"])
                    self.assertEqual("A1:Q2",s.auto_filter.ref);self.assertEqual("C2",s.freeze_panes)
                finally:w.close()
            self.assertEqual(before,self.final)

    def test_part_scope_does_not_add_sheet_or_rows(self):
        self.assertEqual(5,len(self.sheets()))
        self.assertNotIn("PoE-PoDL Matrix",[s["name"] for s in self.sheets()])
        self.assertEqual(1,len(build_review_rows(self.final,self.cat,False)))
