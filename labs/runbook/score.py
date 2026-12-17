#!/usr/bin/env python3
"""Score a pentest run from artifacts, not from memory.

Every gate below reads a file another lab produced and checks one property.
A gate whose input is missing scores FAIL, not pass: an unmeasured gate is
not evidence. Exit 0 only when every gate passes.

  python3 score.py --bench bench-results.json \
                   --timing-calibrate calibrate.json \
                   --timing-run time.json \
                   --apk-original original-pass.json --apk-twin twin-pass.json
"""
import argparse
import json
import sys

GATES = []


def gate(gid, rules_out, ok, detail):
    GATES.append({'id': gid, 'rules_out': rules_out, 'ok': bool(ok), 'detail': detail})


def load(path):
    if not path:
        return None
    try:
        with open(path, encoding='utf-8') as fh:
            return json.load(fh)
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bench')
    ap.add_argument('--timing-calibrate')
    ap.add_argument('--timing-run')
    ap.add_argument('--apk-original')
    ap.add_argument('--apk-twin')
    a = ap.parse_args()

    bench = load(a.bench)
    if bench is None:
        gate('B0', 'a run with no results file', False, 'bench results missing or unreadable')
    else:
        vul = bench.get('modes', {}).get('vulnerable', [])
        fix = bench.get('modes', {}).get('fixed', [])
        gate('B1', 'a suite that cannot see the flaw it was written for',
             vul and all(c.get('verdict') == 'VULNERABLE' for c in vul),
             '%d of %d cases flagged on the vulnerable build' % (
                 sum(1 for c in vul if c.get('verdict') == 'VULNERABLE'), len(vul)))
        gate('B2', 'a suite that flags everything',
             fix and all(c.get('verdict') == 'SECURE' for c in fix),
             '%d of %d cases clean on the fixed build' % (
                 sum(1 for c in fix if c.get('verdict') == 'SECURE'), len(fix)))
        gate('B3', 'a verdict with no working control behind it',
             vul and fix and all(c.get('control_passed') for c in vul + fix),
             '%d of %d verdicts had a passing control' % (
                 sum(1 for c in vul + fix if c.get('control_passed')), len(vul) + len(fix)))
        gate('B4', 'cases that fire on each other',
             bench.get('mutation_check_passed') is True,
             'mutation check %s' % ('passed' if bench.get('mutation_check_passed') else 'failed'))
        gate('B5', 'a finding published with no stated limit',
             vul and all((c.get('does_not_prove') or '').strip() for c in vul),
             '%d of %d findings state what they do not prove' % (
                 sum(1 for c in vul if (c.get('does_not_prove') or '').strip()), len(vul)))

    cal = load(a.timing_calibrate)
    if cal is None:
        gate('T1', 'a rig that invents an effect', False, 'negative control not measured')
        gate('T2', 'a rig that cannot see a real effect', False, 'power not measured')
    else:
        runs = len(cal.get('negative_control_verdicts') or [])
        fps = cal.get('false_positives')
        gate('T1', 'a rig that invents an effect',
             runs >= 20 and fps == 0, '%d false positives in %d negative-control runs' % (fps, runs))
        power_runs = len(cal.get('planted_verdicts') or [])
        gate('T2', 'a rig that cannot see a real effect',
             power_runs >= 5 and cal.get('power') == 1,
             '%s of %d planted runs proven' % (cal.get('power'), power_runs))

    trun = load(a.timing_run)
    if trun is None:
        gate('T3', 'a point estimate coarser than the effect it quotes', False, 'interval not measured')
    else:
        ci = trun.get('ci95_ms') or [0, 0]
        width = ci[1] - ci[0]
        delta = abs(trun.get('delta_median_ms') or 0)
        gate('T3', 'a point estimate coarser than the effect it quotes',
             delta > 0 and width <= 0.5 * delta,
             'interval width %.2fms against an effect of %.2fms' % (width, delta))

    orig, twin = load(a.apk_original), load(a.apk_twin)
    if orig is None or twin is None:
        gate('A1', 'a component counter that cannot see a flag', False, 'pass output missing')
        gate('A2', 'a rebuild that changed more than the flag', False, 'pass output missing')
    else:
        d_exp = twin.get('exported_count', 0) - orig.get('exported_count', 0)
        so = {e['name'] for e in orig.get('exported', [])}
        st = {e['name'] for e in twin.get('exported', [])}
        gate('A1', 'a component counter that cannot see a flag',
             d_exp == 1 and len(st - so) == 1,
             'exported moved by %d, set difference %d name(s)' % (d_exp, len(st - so)))
        gate('A2', 'a rebuild that changed more than the flag',
             twin.get('counts', {}).get('total') == orig.get('counts', {}).get('total'),
             'component total %s to %s' % (orig.get('counts', {}).get('total'),
                                           twin.get('counts', {}).get('total')))

    passed = sum(1 for g in GATES if g['ok'])
    print('%-4s %-6s %s' % ('gate', 'result', 'what it rules out'))
    for g in GATES:
        print('%-4s %-6s %s' % (g['id'], 'PASS' if g['ok'] else 'FAIL', g['rules_out']))
        print('     %s' % g['detail'])
    print('\nSCORE: %d of %d gates' % (passed, len(GATES)))
    return 0 if passed == len(GATES) else 1


if __name__ == '__main__':
    sys.exit(main())
