# pretext-controls

Twenty pretext shapes against four verification controls, each scored twice: as
designed, and as commonly implemented with one named defect.

    python3 pretext_probe.py

## The recorded run

    control                        designed  implemented  defect
    callback to a directory number 14 of 20   0 of 20     call the number the requester supplied
    shared code word               15 of 20   1 of 20     a team code word, rotated yearly, written in the runbook
    second-person approval          6 of 20   0 of 20     the requester colleague approves it
    check against the known record 18 of 20   4 of 20     compare with the record the requester linked to

    all four as designed block 20 of 20
    all four as implemented block 4 of 20

    16 shapes survive every implemented control

The fixture is the scenario set and the defect list, not a study of people. What
it measures is the gap between a control on a slide and the same control in a
runbook, and the size of that gap on this fixture is 16 of 20 shapes.
