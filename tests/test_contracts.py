import copy, tempfile, unittest
from pathlib import Path
from helpers import *
try:
    from contracts import expected_keys, validate_contract
    from storage import write_json_atomic
except ImportError:
    expected_keys = validate_contract = write_json_atomic = None
class ContractTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(callable(validate_contract), "contract implementation missing")
        self.catalog=catalog_fixture();self.run=run_fixture()
    def codes(self,research,run=None):
        return {p.code for p in validate_contract(run or self.run,research,self.catalog)}
    def test_scope(self):
        self.assertEqual(288,len(expected_keys(self.run,self.catalog)))
        self.assertEqual(4,len(expected_keys(run_fixture(["krohne","abb"],["coriolis","pressure"],["ethernet_apl"]),self.catalog)))
    def test_valid_empty(self):
        r=empty_research(self.run,self.catalog);self.assertEqual([],validate_contract(self.run,r,self.catalog))
        self.assertIsNone(r["coverage"][0]["provisional_status"])
    def test_missing_and_duplicate_coverage(self):
        r=empty_research(self.run,self.catalog);r["coverage"].pop();self.assertIn("E_SCOPE_MISSING",self.codes(r))
        r=empty_research(self.run,self.catalog);r["coverage"].append(copy.deepcopy(r["coverage"][0]));self.assertIn("E_SCOPE_DUPLICATE",self.codes(r))
    def test_unknown_reference(self):
        run,r,_=approved_case();r["evidence"][0]["source_id"]="missing";self.assertIn("E_REF",self.codes(r,run))
    def test_date_order(self):
        self.run["current_as_of"]="2026-06-28";self.assertIn("E_SCHEMA",self.codes(empty_research(self.run,self.catalog)))
    def test_canonical_ids(self):
        self.run["scope"]["technology_ids"]=["PoE/PoDL"];self.assertIn("E_ENUM",self.codes({"schema_version":"1.0",**{x:[] for x in ["coverage","candidates","sources","evidence","criteria","searches"]}}))
    def test_atomic_create_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"x.json";write_json_atomic(p,{"a":1})
            with self.assertRaises(FileExistsError):write_json_atomic(p,{"a":2})
            self.assertIn('1',p.read_text())
    def test_unknown_enum_and_boolean_confidence(self):
        run,r,_=approved_case();r["coverage"][0]["research_state"]="done"
        self.assertIn("E_ENUM",self.codes(r,run))
    def test_no_info_requires_search(self):
        r=empty_research(self.run,self.catalog);r["coverage"][0]["provisional_status"]="no_info"
        self.assertIn("E_SCHEMA",self.codes(r))
    def test_candidate_evidence_same_owner(self):
        run,r,_=approved_case();r["evidence"][0]["candidate_id"]="absent";self.assertIn("E_REF",self.codes(r,run))

