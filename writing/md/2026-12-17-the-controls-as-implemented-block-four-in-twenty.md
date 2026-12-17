# The controls as implemented blocked four shapes in twenty

*Published December 17, 2026 · Labels: Method, Social engineering*

A control written on a slide and the same control written in a runbook are two different controls, and the difference is one sentence each. Verification by callback blocks fourteen of twenty pretext shapes as designed. As implemented, with the callback going to the number the requester supplied, it blocks none of them, and the runbook still says the control exists.

## The artifact

`labs/pretext-controls/pretext_probe.py` holds twenty request shapes (a vendor bank detail change, an executive gift card request, an MFA re-enrolment, and seventeen more), four verification controls, and one named defect per control. Each control is scored twice: as designed, and as implemented with its defect.

    python3 pretext_probe.py

## The measurement

| control | as designed | as implemented | the defect |
|---|---|---|---|
| callback to a directory number | 14 of 20 | **0 of 20** | call the number the requester supplied |
| shared code word | 15 of 20 | 1 of 20 | a team code word, rotated yearly, written in the runbook |
| second-person approval | 6 of 20 | 0 of 20 | the requester's colleague approves it |
| check against the known record | 18 of 20 | 4 of 20 | compare with the record the requester linked to |

All four as designed block 20 of 20. All four as implemented block 4 of 20. Sixteen shapes survive every control, including the bank detail change, the payroll update and the API key reissue.

Every defect in that table is a sentence a runbook would happily contain, and none of them is a mistake by the person who wrote it. "Call the number in the message" is what a helpful operator does. "Use the team code word" is what a scripted process does. "Get your colleague to approve" is what a busy team does. The control is not wrong; the implementation is the control, and nobody scored it.

## The rule

Score the control as it will be performed:

1. **Write the implementation sentence next to the design sentence.** If the two differ, the implementation is what you have.
2. **Find the defect that defeats it, in one clause.** Every control has one, and it is usually about where the reference value comes from: the number, the record, the approver.
3. **Count the shapes that survive all controls, not the coverage of each.** Coverage per control adds up to a number that looks like safety; the union of what gets through is the number that matters.
4. **Name the survivors.** Sixteen shapes here, and each one is a sentence someone can act on: the bank detail change survives because the callback went to the attacker's number, and that is a specific thing to change.

The decision point is step 2. The defect is almost always in the provenance of a reference value, and provenance is exactly what a design document does not specify.

## What this does not prove

It does not measure people. The twenty shapes and the four defects are mine, written to be representative rather than sampled, and a real organisation's mix would differ in both directions. It says nothing about how often a given defect appears in practice, which would need incident data. What it does show is the size of the gap on a fixture that anybody can read, argue with, and replace with their own.
