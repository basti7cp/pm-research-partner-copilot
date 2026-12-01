"""FIX-01 regression fixtures; entirely synthetic, not market evidence."""
import copy
import unittest
from helpers import approved_case, catalog_fixture
from contracts import validate_contract
from helpers import derive_fixture_final as derive_final
from build_excel import build_report_sheets, _stand
from compare_matrices import compare_final


class Fix01CategoryPlanningTests(unittest.TestCase):
    def setUp(self):
        self.catalog = catalog_fixture()

    def plan(self, principle='pressure', technology='ethernet_apl'):
        run, research, review = approved_case(technology)
        run.update(rule_version='1.1')
        run['scope']['principle_ids'] = [principle]
        key = 'krohne|' + principle + '|' + technology
        scope = 'SYNTHETIC category plan: ' + principle + ' / ' + technology
        research['coverage'][0].update(coverage_id=key, principle_id=principle,
                                       provisional_status='planned')
        research['searches'][0]['coverage_ids'] = [key]
        research['candidates'][0].update(coverage_id=key, scope_kind='category',
            product_scope=scope, product_scope_id='synthetic-category-' + principle + '-' + technology,
            provisional_status='planned', integration='unknown', mode=None, communication_profiles=[])
        research['sources'][0].update(source_type='official_roadmap', url='https://example.invalid/roadmap.pdf')
        research['evidence'][0].update(claim_scope=scope, supports_fields=['status'],
            paraphrase='SYNTHETIC explicit category roadmap, no model', relationship='anchor')
        decision = review['decisions'][0]
        decision.update(final_status='planned', approved_scope=scope, approved_profiles=[])
        decision['historical_checks'] = {'baseline_supported': True,
            'historical_scope_matches': True, 'historical_evidence_ids': ['e1'],
            'reason': 'Synthetic exact category plan at baseline'}
        decision['checks'].update(product_identified=None, explicit_official_plan=True, plan_scope_matches=True)
        return run, research, review

    def final(self, case):
        return derive_final(*case, self.catalog)

    def assert_blocked(self, case):
        final, _ = self.final(case)
        self.assertIsNone(final['cells'][0]['final_status'])
        self.assertFalse(final['coverage_complete'])
        self.assertEqual('partial', final['content_release'])

    def test_category_pressure(self):
        case = self.plan('pressure')
        before = copy.deepcopy(case)
        final, problems = self.final(case)
        self.assertEqual([], problems)
        self.assertEqual('planned', final['cells'][0]['final_status'])
        self.assertTrue(final['coverage_complete'])
        self.assertEqual(case, before)
        self.assertEqual('category', final['cells'][0]['products'][0]['scope_kind'])
        self.assertEqual('supported', final['cells'][0]['products'][0]['historical_state'])
        self.assertEqual(['e1'], final['cells'][0]['products'][0]['historical_evidence_ids'])
        self.assertEqual([], final['cells'][0]['approved_profiles'])

    def test_category_temperature(self):
        case = self.plan('temperature')
        case[2]['decisions'][0]['checks']['product_identified'] = False
        self.assertEqual('planned', self.final(case)[0]['cells'][0]['final_status'])

    def test_category_poe_and_podl(self):
        for tech in ('poe', 'podl'):
            with self.subTest(tech=tech):
                self.assertEqual('planned', self.final(self.plan(technology=tech))[0]['cells'][0]['final_status'])

    def test_product_planning_retains_product_check(self):
        run, research, review = approved_case()
        d = review['decisions'][0]
        d.update(final_status='planned', approved_profiles=[])
        d['checks'].update(explicit_official_plan=True, plan_scope_matches=True)
        research['candidates'][0]['scope_kind'] = 'product'
        self.assertEqual('planned', self.final((run, research, review))[0]['cells'][0]['final_status'])
        d['checks']['product_identified'] = False
        self.assert_blocked((run, research, review))

    def test_category_cannot_approve_other_status(self):
        for status in ('available', 'not_available'):
            with self.subTest(status=status):
                case = self.plan()
                d = case[2]['decisions'][0]
                d.update(final_status=status)
                d['checks'].update(product_identified=True, explicit_official_negative=True,
                                   entire_category_scope_covered=True)
                self.assert_blocked(case)

    def test_available_requires_product_identification(self):
        case = approved_case()
        case[2]['decisions'][0]['checks']['product_identified'] = None
        self.assert_blocked(case)

    def test_required_plan_and_common_checks(self):
        for check in ('explicit_official_plan', 'plan_scope_matches', 'principle_identified',
                      'source_scope_matches', 'source_authenticity_checked',
                      'technology_or_function_explicit', 'pdf_requirement_met', 'negative_test_passed'):
            with self.subTest(check=check):
                case = self.plan()
                case[2]['decisions'][0]['checks'][check] = False
                self.assert_blocked(case)

    def test_not_official_or_not_retrieved(self):
        for field, value in (('source_type', 'third_party'), ('access_state', 'inaccessible')):
            with self.subTest(field=field):
                case = self.plan()
                case[1]['sources'][0][field] = value
                self.assert_blocked(case)

    def test_pdf_required(self):
        case = self.plan()
        case[1]['evidence'][0]['pdf_visual_check'] = 'not_applicable'
        self.assert_blocked(case)

    def test_status_anchor_required(self):
        for field, value in (('relationship', 'support'), ('supports_fields', ['product_scope'])):
            with self.subTest(field=field):
                case = self.plan()
                case[1]['evidence'][0][field] = value
                self.assert_blocked(case)

    def test_confidence_required(self):
        case = self.plan()
        case[2]['decisions'][0]['confidence'] = 94
        self.assert_blocked(case)

    def test_scope_and_product_check_not_fabricated(self):
        for field, value in (('approved_scope', 'SYNTHETIC unrelated category'),
                             ('approved_profiles', ['PROFINET'])):
            with self.subTest(field=field):
                case = self.plan()
                case[2]['decisions'][0][field] = value
                self.assert_blocked(case)
        for value in (True, 'missing'):
            case = self.plan()
            checks = case[2]['decisions'][0]['checks']
            if value == 'missing': del checks['product_identified']
            else: checks['product_identified'] = value
            self.assert_blocked(case)

    def test_category_cannot_assert_product_details(self):
        for field, value in (('integration', 'built_in'), ('communication_profiles', ['PROFINET']),
                             ('mode', 'test'), ('provisional_status', 'available')):
            with self.subTest(field=field):
                case = self.plan()
                case[1]['candidates'][0][field] = value
                self.assertIn('E_SCHEMA', {p.code for p in validate_contract(case[0], case[1], self.catalog)})

    def test_invalid_scope_kind(self):
        for invalid in ('unknown', None, []):
            case = self.plan()
            case[1]['candidates'][0]['scope_kind'] = invalid
            self.assertIn('E_ENUM', {p.code for p in validate_contract(case[0], case[1], self.catalog)})

    def test_legacy_missing_field_unchanged(self):
        case = approved_case()
        old, _ = self.final(case)
        case[1]['candidates'][0]['scope_kind'] = 'product'
        new, _ = self.final(case)
        self.assertEqual(old['cells'], new['cells'])
        self.assertEqual('available', new['cells'][0]['final_status'])

    def test_old_rule_version_cannot_use_category(self):
        case = self.plan()
        case[0]['rule_version'] = '1.0'
        self.assertIn('E_SCHEMA', {p.code for p in validate_contract(case[0], case[1], self.catalog)})

    def test_verification_cannot_use_category(self):
        case = self.plan(technology='verification')
        self.assertIn('E_SCHEMA', {p.code for p in validate_contract(case[0], case[1], self.catalog)})
        case = approved_case('verification')
        case[2]['decisions'][0]['checks']['product_identified'] = None
        self.assert_blocked(case)

    def test_export_and_delta_distinguish_category_scope(self):
        case = self.plan()
        final, _ = self.final(case)
        cell = final['cells'][0]
        self.assertIn('Kategorieplanung:', _stand(cell, self.catalog, False))
        self.assertIn('Category plan:', _stand(cell, self.catalog, True))
        sheets = build_report_sheets(case[0], final, [], self.catalog)
        self.assertEqual(('in Planung', 'in Planung'), sheets[0]['rows'][4][1])
        old = copy.deepcopy(final)
        del old['cells'][0]['products'][0]['scope_kind']
        changes, _ = compare_final(old, final, case[0])
        self.assertNotEqual('unchanged', changes[0]['delta_type'])

    def test_category_product_criteria_forbidden(self):
        case = self.plan()
        case[1]['criteria'] = [{'criterion_id':'synthetic-criterion','candidate_id':'c1',
            'key':'license_model','value':'SYNTHETIC','evidence_ids':['e1']}]
        self.assertIn('E_SCHEMA', {p.code for p in validate_contract(case[0], case[1], self.catalog)})

    def test_unresolved_contradiction_blocks_plan(self):
        case = self.plan()
        contra = copy.deepcopy(case[1]['evidence'][0])
        contra.update(evidence_id='contra', relationship='contradicts')
        case[1]['evidence'].append(contra)
        case[1]['candidates'][0]['evidence_ids'].append('contra')
        self.assert_blocked(case)
