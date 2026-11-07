import copy
import json
import unittest

from budget_policy_oracle import evidence, reconcile
from test_evidence_reconciliation import fixtures, scenario


class ReconciliationContractTests(unittest.TestCase):
    def test_conflicting_kind_has_no_selected_representative(self):
        spec = next(s for s in fixtures()['cases'] if s['name'] == 'conflicting_patch_support_forward')
        case, catalog = scenario(spec)
        identities = [case['budget_id'], *case['facts']]
        forward = reconcile(case, catalog, identities)
        reverse = reconcile(case, catalog, list(reversed(identities)))
        self.assertEqual(forward, reverse)
        self.assertEqual(json.dumps(forward, sort_keys=False), json.dumps(reverse, sort_keys=False))
        self.assertEqual(forward[1], ['patch'])
        self.assertNotIn('patch', forward[0])

    def test_equivalent_metadata_does_not_select_precedence(self):
        spec = next(s for s in fixtures()['cases'] if s['name'] == 'equivalent_metadata_is_not_conflict')
        case, catalog = scenario(spec)
        actual, conflicts = reconcile(case, catalog, case['facts'])
        self.assertEqual(conflicts, [])
        self.assertEqual(actual['patch'], {'kind': 'patch', 'source_sha256': catalog['impact']['sources']['core.py']['sha256'], 'patch_supported': True, 'diff_reviewed': True})
        self.assertNotIn('observed_at', actual['patch'])

    def test_noncanonical_record_fails_closed(self):
        case, catalog = scenario(fixtures()['cases'][0])
        catalog['records']['patch']['unexpected'] = float('nan')
        self.assertIsNone(evidence(case, catalog, 'patch'))
        case, catalog = scenario(fixtures()['cases'][0])
        catalog['record_hashes'] = None
        self.assertIsNone(evidence(case, catalog, 'patch'))

    def test_reconciliation_does_not_modify_records(self):
        spec = next(s for s in fixtures()['cases'] if s['name'] == 'conflicting_source_sufficiency_forward')
        case, catalog = scenario(spec)
        before = copy.deepcopy((case, catalog))
        _, conflicts = reconcile(case, catalog, case['facts'])
        self.assertEqual(conflicts, ['location'])
        self.assertEqual((case, catalog), before)
