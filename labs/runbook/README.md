# runbook

`score.py` scores a pentest run from the artifacts other labs produced, not
from memory. Each gate names what it rules out, and a gate whose input is
missing scores FAIL: an unmeasured gate is not evidence.

    python3 score.py --bench bench-results.json \
                     --timing-calibrate timing-calibrate.json \
                     --timing-run timing-run.json \
                     --apk-original original-pass.json --apk-twin twin-pass.json

Inputs come from the other labs in this repository:

- `--bench` from the evidence bench (`python3 bench.py` writes `results.json`),
- `--timing-calibrate` and `--timing-run` from `labs/timing-canary/rig.py`
  (`calibrate` and `time` modes),
- `--apk-original` and `--apk-twin` from `labs/apk-static-pass/static_pass.py`
  run on an APK and on the same APK rebuilt with one flag flipped.

## The recorded run

`scorecard.txt`: SCORE 10 of 10 gates, exit 0.
Bench 6 of 6 flagged vulnerable, 6 of 6 clean fixed, 12 of 12 verdicts with a
passing control, mutation check passed, 6 of 6 findings stating their limit.
Timing: 0 false positives in 20 negative-control runs, 5 of 5 planted runs
proven, interval width 0.07ms against a 20.10ms effect. APK: exported moved by
1 with a set difference of one name, component total 49 to 49.

## The falsifiers

A scorecard that cannot fail is a rubber stamp, so run these two before you
quote the score:

- `falsifier-duplicate-twin.txt`: the original APK passed as its own twin.
  Expect A1 to FAIL, 9 of 10, exit 1.
- `falsifier-withheld-inputs.txt`: only the bench file supplied. Expect the
  five unmeasured gates to FAIL, 5 of 10, exit 1.
