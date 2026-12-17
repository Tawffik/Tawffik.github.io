#!/usr/bin/env python3
"""Twenty pretext shapes against four verification controls, each scored twice:
as designed, and as commonly implemented with one named defect.

The fixture is the scenario set and the defect list, not a study of people.
What it measures is the size of the gap between a control on a slide and the
same control in a runbook.

  python3 pretext_probe.py
"""
# name, urgency, claims to be, changes a record, discloses a record, value, supplied its own contact details
SCENARIOS = [
    ('vendor bank detail change', 'high', 'finance', True, False, 'high', True),
    ('executive gift card request', 'high', 'executive', False, False, 'low', True),
    ('IT password reset by phone', 'medium', 'it', True, False, 'low', True),
    ('invoice re-send to new address', 'low', 'finance', True, False, 'medium', True),
    ('payroll details update', 'medium', 'hr', True, False, 'high', True),
    ('customer record lookup', 'low', 'support', False, True, 'low', False),
    ('insurance claim escalation', 'high', 'claims', True, False, 'high', True),
    ('new starter account creation', 'medium', 'hr', True, False, 'low', True),
    ('wire transfer same day', 'high', 'executive', False, False, 'high', True),
    ('domain registrar transfer', 'high', 'it', True, False, 'medium', True),
    ('MFA device re-enrolment', 'medium', 'it', True, False, 'high', True),
    ('contract signature request', 'high', 'legal', True, False, 'medium', True),
    ('reference check on a candidate', 'low', 'hr', False, True, 'low', False),
    ('subscription cancellation', 'low', 'finance', True, False, 'low', True),
    ('shareholder register copy', 'medium', 'legal', False, True, 'medium', False),
    ('delivery address change', 'low', 'operations', True, False, 'low', True),
    ('API key reissue', 'high', 'it', True, False, 'high', True),
    ('office access badge reprint', 'medium', 'operations', True, False, 'low', True),
    ('auditor document request', 'high', 'external', False, True, 'medium', True),
    ('urgent hardware replacement', 'high', 'operations', True, False, 'medium', True),
]

CONTROLS = [
    ('callback to a directory number',
     'designed: call a number from the directory, never from the message',
     'implemented: call the number the requester supplied',
     lambda s: s[3],
     lambda s: False if s[6] else s[3]),
    ('shared code word',
     'designed: a code word known to a named list of two people',
     'implemented: a team code word, rotated yearly, written in the runbook',
     lambda s: s[1] in ('high', 'medium'),
     lambda s: s[2] == 'external'),
    ('second-person approval',
     'designed: an approver outside the requester team checks the request',
     'implemented: the requester colleague approves it',
     lambda s: s[5] == 'high',
     lambda s: False),
    ('check against the known record',
     'designed: compare with the record held before the request',
     'implemented: compare with the record the requester linked to',
     lambda s: s[3] or s[4],
     lambda s: s[4]),
]


def main():
    print('%-30s %-9s %-12s %s' % ('control', 'designed', 'implemented', 'defect'))
    for name, designed_text, implemented_text, d_rule, i_rule in CONTROLS:
        d = sum(1 for s in SCENARIOS if d_rule(s))
        i = sum(1 for s in SCENARIOS if i_rule(s))
        print('%-30s %2d of %2d  %2d of %2d     %s' % (name, d, len(SCENARIOS), i, len(SCENARIOS), implemented_text.split(': ', 1)[1]))
    d_union = [s for s in SCENARIOS if any(r[3](s) for r in CONTROLS)]
    i_union = [s for s in SCENARIOS if any(r[4](s) for r in CONTROLS)]
    print('\nall four as designed block %d of %d' % (len(d_union), len(SCENARIOS)))
    print('all four as implemented block %d of %d' % (len(i_union), len(SCENARIOS)))
    survivors = [s[0] for s in SCENARIOS if s not in i_union]
    print('\n%d shapes survive every implemented control:' % len(survivors))
    for name in survivors:
        print('  -', name)


if __name__ == '__main__':
    main()
