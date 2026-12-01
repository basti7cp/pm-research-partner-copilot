"""Adversarial review-gate checks; synthetic fixtures, never market evidence."""
import copy
import unittest
from helpers import approved_case,catalog_fixture
from helpers import derive_fixture_final as derive_final

class Step7ReviewGateTests(unittest.TestCase):
    def setUp(self):
        self.run,self.research,self.reviews=approved_case()
        self.catalog=catalog_fixture()
        evidence=copy.deepcopy(self.research['evidence'][0])
        evidence.update(evidence_id='criterion-evidence',supports_fields=['license_model'])
        self.research['evidence'].append(evidence)
        self.research['candidates'][0]['evidence_ids'].append(evidence['evidence_id'])
        self.research['criteria']=[{'criterion_id':'license','candidate_id':'c1','key':'license_model',
            'value':'SYNTHETIC LICENSE','evidence_ids':[evidence['evidence_id']]}]
        decision=copy.deepcopy(self.reviews['decisions'][0])
        decision.update(decision_id='review-license',target_type='criterion',target_id='license',
            final_status=None,evidence_ids=[evidence['evidence_id']],checks={'criterion_value_supported':True})
        self.reviews['decisions'].append(decision)

    def result(self):
        return derive_final(self.run,self.research,self.reviews,self.catalog)

    def test_criterion_pdf_url_cannot_skip_visual_check(self):
        self.research['sources'][0]['url']='https://example.invalid/manual.pdf'
        self.research['evidence'][1]['pdf_visual_check']='not_applicable'
        final,_=self.result()
        self.assertIsNone(final['criteria'][0]['value'])
        self.assertEqual('partial',final['content_release'])

    def test_criterion_explicit_pdf_requirement_cannot_skip_visual_check(self):
        self.research['evidence'][1].update(pdf_required=True,pdf_visual_check='not_applicable')
        self.assertIsNone(self.result()[0]['criteria'][0]['value'])

    def test_criterion_unresolved_contradiction_blocks_value(self):
        contra=copy.deepcopy(self.research['evidence'][1])
        contra.update(evidence_id='license-contradiction',relationship='contradicts')
        self.research['evidence'].append(contra)
        self.research['candidates'][0]['evidence_ids'].append(contra['evidence_id'])
        self.assertIsNone(self.result()[0]['criteria'][0]['value'])

    def test_criterion_contradiction_is_not_supporting_evidence(self):
        self.research['evidence'][1]['relationship']='contradicts'
        self.reviews['decisions'][1]['resolved_contradiction_ids']=['criterion-evidence']
        self.assertIsNone(self.result()[0]['criteria'][0]['value'])

    def test_profile_contradiction_is_not_supporting_evidence(self):
        self.research['evidence'][0]['supports_fields']=['status']
        self.research['evidence'][1].update(relationship='contradicts',supports_fields=['communication_profiles'])
        self.reviews['decisions'][0].update(evidence_ids=['e1','criterion-evidence'],resolved_contradiction_ids=['criterion-evidence'])
        final,_=self.result()
        self.assertEqual('available',final['cells'][0]['final_status'])
        self.assertEqual([],final['cells'][0]['approved_profiles'])

    def test_supported_criterion_still_approves(self):
        self.assertEqual('SYNTHETIC LICENSE',self.result()[0]['criteria'][0]['value'])

    def test_criterion_pdf_with_visual_check_still_approves(self):
        self.research['sources'][0]['url']='https://example.invalid/manual.pdf'
        self.assertEqual('SYNTHETIC LICENSE',self.result()[0]['criteria'][0]['value'])

    def test_explicitly_resolved_criterion_contradiction_can_approve(self):
        contra=copy.deepcopy(self.research['evidence'][1])
        contra.update(evidence_id='license-contradiction',relationship='contradicts')
        self.research['evidence'].append(contra)
        self.research['candidates'][0]['evidence_ids'].append(contra['evidence_id'])
        self.reviews['decisions'][1].update(evidence_ids=['criterion-evidence','license-contradiction'],
            resolved_contradiction_ids=['license-contradiction'],reason='Synthetic dated scope difference resolved explicitly.')
        self.assertEqual('SYNTHETIC LICENSE',self.result()[0]['criteria'][0]['value'])

    def test_other_criterion_contradiction_does_not_change_license_value(self):
        contra=copy.deepcopy(self.research['evidence'][1])
        contra.update(evidence_id='duration-contradiction',relationship='contradicts',supports_fields=['duration'])
        self.research['evidence'].append(contra)
        self.research['candidates'][0]['evidence_ids'].append(contra['evidence_id'])
        self.assertEqual('SYNTHETIC LICENSE',self.result()[0]['criteria'][0]['value'])
