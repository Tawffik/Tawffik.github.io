# The scope funnel: what a recon pass skipped is the number that proves it stayed in bounds

*Published December 17, 2026 · Labels: Recon, Method*

Every recon pass produces two numbers: how many hosts you looked at, and how many you were allowed to look at. Most people report the first and leave the second implicit, which is exactly backwards. The second is the one that proves the pass stayed inside the rules, and it is the one a program will ask for if anyone ever questions a request.

This is the funnel we print at the end of a pass, the rule it enforces, and the arithmetic check that catches the case where a host was fetched and quietly forgotten.

## The rule

A recon pass is not finished until it can say, for every host it fetched, which bucket it went into: in scope and read, not listed in scope, out of scope, or queued. A host that does not appear in a bucket was fetched and then dropped, and a dropped host is one nobody can account for.

That is the whole rule, and it is cheap: the pass already knows why it skipped a host, it just has to write it down.

## What it looks like

One pass over eight programmes, finished at 16:06:16Z. Programme names are replaced with letters here: the shape of the funnel is the point, and the names are not ours to publish.

| programme | hosts | read | not listed in scope | out of scope |
|---|---|---|---|---|
| P1 | 69 | 9 | 59 | 0 |
| P2 | 64 | 3 | 59 | 1 |
| P3 | 545 | 1 | 544 | 0 |
| P4 | 888 | 0 | 886 | 1 |
| P5 | 310 | 2 | 308 | 0 |
| P6 | 89 | 85 | 4 | 0 |
| P7 | 179 | 0 | 179 | 0 |
| P8 | 175 | 6 | 168 | 0 |
| **total** | **2,319** | **106** | **2,207** | **2** |

Two things jump out of that table and both are the reason to print it.

**The yield is wildly uneven, and the big number is not the good one.** P3 contributed 545 hosts and one readable target; P4 contributed 888 and none. P6 contributed 89 hosts and 85 readable targets. If you rank programmes by hosts found, you work in the wrong order.

**The skipped hosts dominate.** 2,207 of 2,319 hosts were fetched and then correctly excluded, because they are not listed in that programme's scope. That is 95% of the pass doing nothing but proving what is out of bounds, which is what a scope check is for.

## The arithmetic check

Add the buckets and compare them to the hosts fetched. On this pass they come to 2,315 against 2,319 fetched, so four hosts are unaccounted for, and that is the useful part: the check is what makes you go and find out why. On this pass the four cannot be identified from the record, because the funnel prints totals and not the host list, and that is a defect in the record rather than a mystery: the check told us four hosts were unaccounted for and then left us nothing to trace them with. The next pass prints the names.

A funnel that always adds up is a funnel nobody is checking. Print the totals, compare them every time, and print the host list for whichever bucket does not reconcile.

## Why the record is hash-chained

Each pass writes a record with its own hash, the previous record's hash, and the finish time. 318 of them exist, in one chain. The point is not cryptography: it is that a record you cannot quietly edit is a record you can cite later. When a question comes up about what was read on a given night, the answer is a record with a timestamp and a chain, not a memory of a session.

## The procedure, in the order it is done

1. **Fetch the scope lists first**, and treat them as the only source of truth for what is in bounds. Not a search engine, not a certificate transparency log, not a hunch.
2. **Fetch hosts**, and for every host record the programme it came from and the verdict the scope check gave it.
3. **Print the funnel**, one row per programme: hosts, read, not listed, out of scope.
4. **Add the buckets and compare to the fetch count.** If they differ, find the difference before doing anything else. The difference is either a duplicate or a host that escaped the check.
5. **Hash the record** with the previous record's hash and the finish time, so the pass is citable.
6. **Read only what is in the read bucket.** The other buckets are not a to-do list with a delay on it.

## Where it goes wrong

- **Counting only what you read.** Then the pass looks efficient and there is no evidence it skipped anything.
- **Letting a wildcard do the work.** A `*.example.com` scope does not mean every subdomain is in bounds if the programme excludes some. Print the wildcard count next to the exact count, as the table does.
- **Treating "not listed in scope" as "probably fine".** It is the opposite: it is the bucket that says you would have been out of bounds.
- **Not dating the record.** A funnel without a timestamp is a claim about a moment nobody can identify.

The numbers above are from one recorded pass in the [zero-track-harness-public](https://github.com/Tawffik/zero-track-harness-public) repository, one of 318 chained records.
