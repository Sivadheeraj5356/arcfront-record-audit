"""Independent synthetic decision-record audit, not an Arcfront integration.
Run: python audit.py, or python audit.py --test
Checks record structure only. Never certifies a decision or domain outcome.
"""
import json
import sys
import unittest


def audit(turns, outcome):
    errors = []
    seen = set()
    previous = None
    for i, turn in enumerate(turns):
        key = turn.get('id')
        if not key or key in seen:
            errors.append('missing_or_duplicate_turn_id')
        seen.add(key)
        if turn.get('parent') != previous:
            errors.append('broken_revision_chain')
        if not turn.get('evidence'):
            errors.append('missing_evidence_reference')
        if not str(turn.get('decision', '')).strip():
            errors.append('missing_decision')
        previous = key
    if not turns:
        errors.append('empty_record')
    if outcome.get('turn') != previous or not turns:
        errors.append('outcome_not_linked_to_final_turn')
    if outcome.get('status') != 'observed':
        errors.append('outcome_not_observed')
    if not outcome.get('evidence'):
        errors.append('missing_outcome_evidence')
    return {'structural_status': 'review' if errors else 'checks_pass',
            'errors': sorted(set(errors)),
            'semantic_validity': 'not_evaluated'}


TURNS = [
    {'id': 'r1', 'parent': None, 'decision': 'Retry import', 'evidence': ['log-1']},
    {'id': 'r2', 'parent': 'r1', 'decision': 'Fix schema, then retry', 'evidence': ['log-2']},
]
OUTCOME = {'turn': 'r2', 'status': 'observed', 'evidence': ['run-3']}


class Tests(unittest.TestCase):
    def check_error(self, code, turns=None, outcome=None):
        self.assertIn(code, audit(TURNS if turns is None else turns,
                                OUTCOME if outcome is None else outcome)['errors'])

    def test_valid(self):
        self.assertEqual(audit(TURNS, OUTCOME)['errors'], [])

    def test_empty(self):
        self.check_error('empty_record', [])

    def test_duplicate(self):
        self.check_error('missing_or_duplicate_turn_id', [TURNS[0], TURNS[0]])

    def test_broken_parent(self):
        self.check_error('broken_revision_chain', [dict(TURNS[0], parent='unknown')])

    def test_missing_decision(self):
        self.check_error('missing_decision', [dict(TURNS[0], decision='')])

    def test_missing_evidence(self):
        self.check_error('missing_evidence_reference', [dict(TURNS[0], evidence=[])])

    def test_stale_outcome(self):
        self.check_error('outcome_not_linked_to_final_turn', outcome=dict(OUTCOME, turn='r1'))

    def test_predicted_outcome(self):
        self.check_error('outcome_not_observed', outcome=dict(OUTCOME, status='predicted'))

    def test_missing_outcome_evidence(self):
        self.check_error('missing_outcome_evidence', outcome=dict(OUTCOME, evidence=[]))

    def test_semantics_not_certified(self):
        self.assertEqual(audit(TURNS, OUTCOME)['semantic_validity'], 'not_evaluated')


if __name__ == '__main__':
    if '--test' in sys.argv:
        unittest.main(argv=['audit.py'], verbosity=2)
    else:
        print(json.dumps({'valid': audit(TURNS, OUTCOME),
                          'stale_outcome': audit(TURNS, dict(OUTCOME, turn='r1'))}, indent=2))
