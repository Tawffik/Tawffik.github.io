#!/usr/bin/env python3
"""Build labs/run.json from a captured bench stdout.

The plate on /labs/ renders from this capture. Nothing in it is typed by hand:
re-run the bench, drop the new stdout in reports/bench-run/run.txt, rebuild.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "reports/bench-run/run.txt"
META = ROOT / "reports/bench-run/meta.json"
OUT = ROOT / "labs/run.json"

CASE = re.compile(r"^(ZT-\d\d-[A-Z]+)\s+(.+?)\s+(VULNERABLE|SECURE|INCONCLUSIVE)\s+(VULNERABLE|SECURE|INCONCLUSIVE)\s*$")
MUT = re.compile(r"^mutation: reopen (\w+)\s+flagged \[(.*?)\]\s+expected \[(.*?)\]\s*$")
SELF = re.compile(r"^self-check .*:\s*(PASS|FAIL)\s*$")

def main() -> int:
    lines = [l.rstrip("\n") for l in RUN.read_text().splitlines() if l.strip()]
    rows, mutations, self_check = [], [], None
    for line in lines:
        m = CASE.match(line)
        if m:
            rows.append({"id": m.group(1), "label": m.group(2).strip(),
                         "vulnerable": m.group(3), "fixed": m.group(4)})
            continue
        m = MUT.match(line)
        if m:
            flagged = [x.strip().strip("'") for x in m.group(2).split(",") if x.strip()]
            expected = [x.strip().strip("'") for x in m.group(3).split(",") if x.strip()]
            mutations.append({"guard": m.group(1), "flagged": flagged,
                              "expected": expected, "match": flagged == expected})
            continue
        m = SELF.match(line)
        if m:
            self_check = m.group(1)
    meta = json.loads(META.read_text())
    passed = bool(self_check == "PASS" and rows and all(m["match"] for m in mutations)
                  and all(r["vulnerable"] == "VULNERABLE" and r["fixed"] == "SECURE" for r in rows))
    payload = {"meta": meta, "cases": rows, "mutations": mutations,
               "self_check": self_check, "state": "confirmed" if passed else "failed"}
    OUT.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n")
    print(f"cases={len(rows)} mutations={len(mutations)} self_check={self_check} state={payload['state']} -> {OUT.relative_to(ROOT)}")
    return 0 if passed else 1

if __name__ == "__main__":
    sys.exit(main())
