# A score you cannot fail is not a score

*Published December 17, 2026 · Labels: Method, Pentest*

Every pentest ends with a report that reads as if the work went well. The finding is written up, the evidence is attached, and nothing in the document can come back and say the run was broken. That is the defect: a report has no gates in it. A runbook with a score does, and the score only means something if you have watched it fall.

## The artifact

`labs/runbook/score.py` reads the artifacts the other labs in this repository produce and applies ten gates. Each gate names what it rules out rather than what it proves, and a gate whose input file is missing scores FAIL. An unmeasured gate is not a pass.

    python3 score.py --bench bench-results.json \
                     --timing-calibrate timing-calibrate.json \
                     --timing-run timing-run.json \
                     --apk-original original-pass.json --apk-twin twin-pass.json

The gates, and the sentence each one is there to stop:

| gate | rules out |
|---|---|
| B1 | a suite that cannot see the flaw it was written for |
| B2 | a suite that flags everything |
| B3 | a verdict with no working control behind it |
| B4 | cases that fire on each other |
| B5 | a finding published with no stated limit |
| T1 | a rig that invents an effect |
| T2 | a rig that cannot see a real effect |
| T3 | a point estimate coarser than the effect it quotes |
| A1 | a component counter that cannot see a flag |
| A2 | a rebuild that changed more than the flag |

## The measured run

Ten of ten gates, exit 0, from four artifacts that already existed: the evidence bench's six authorization cases, the timing rig's calibration and one interval run, and the static pass on an APK and its twin.

- six of six cases flagged on the vulnerable build, six of six clean on the fixed build, twelve of twelve verdicts carrying a passing control, mutation check passed, six of six findings stating what they do not prove;
- zero false positives in twenty negative-control runs, five of five planted runs proven, interval width 0.07ms against an effect of 20.10ms;
- exported components moved by exactly one with a set difference of exactly one name, component total 49 to 49.

## The falsifiers, which are the point

A scorer that always returns ten of ten is worse than no scorer, because it launders a bad run. So the runbook has two checks you run against the scorer itself.

**Duplicate the twin.** Pass the original APK where the twin belongs. A1 fails on "exported moved by 0, set difference 0 name(s)", the score drops to 9 of 10, and the exit code is 1.

**Withhold the inputs.** Pass only the bench file. The five gates that need timing and APK artifacts fail on "not measured", the score drops to 5 of 10, and the exit code is 1.

If either of those comes back at 10 of 10, the scorer is reading something other than the artifacts and no number from the run is worth quoting.

## The rule

Score the run before you write the finding:

1. **Collect the artifacts first.** A gate that needs a file you did not keep is a gate you cannot pass, and you should not be able to talk your way past it in the report.
2. **Run the scorer and read the detail line of every failure.** There are two kinds and they have different fixes: the detail shows the property is false (fix the work), or it shows the input was missing (fix the pipeline). The scorer deliberately prints both the same way, because a missing input is a failed gate.
3. **Run both falsifiers even when the score is clean.** Duplicate one input, withhold the others, and confirm the score falls by the right number of gates. A clean score you never tried to break is a claim about the scorer, not about the run.
4. **Publish the score with the falsifier result.** "10 of 10, and duplicating the twin drops it to 9" is a sentence a reader can check. "All checks passed" is not.

The decision point people skip is step 3. It costs two commands and it is the only evidence that the ten gates are attached to anything.

## What this does not prove

It does not prove the target was secure or insecure, and it does not replace judgement about which checks a given job needs. Ten gates tuned to these four labs score a run of these four labs. What it does prove is narrower and still worth having: on this run, each of the ten properties was measured rather than assumed, and the scorer was shown to fail when an input was wrong or absent.
