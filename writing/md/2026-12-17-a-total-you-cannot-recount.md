# A total you cannot recount is not a total

*Published December 17, 2026 · Labels: Method, Reporting*

Four files described the same night's work and gave four different request totals: 267, 272, 38, 30, and one file that said "about 100". Every one of them was written by someone who had been there, and none of them was a lie. That is the normal condition of a project's numbers, and it is fixable with one rule.

## The rule

The number of record is the one you can recompute from rows. Every other figure is a scoped quote, and it has to say what it covers.

"272 requests" with 272 rows behind it is a number. "267 requests" with no rows is a memory of a number, and the two are not the same kind of thing even when they are close.

## How four totals happen

Each figure was true of something:

- The file that said 267 had a per-row itemisation that added up to 272. The summary had been typed once and the rows kept growing.
- The file that said 38 was counting the first two sections only, so it was scoped rather than wrong.
- The file that said 30 predated a later arm that added 116 requests.
- The file that said "about 100" covered one four-minute block of the night.

None of those is a mistake you can catch by reading the file it lives in. You catch it by putting the four side by side and asking which one can be rebuilt.

## The procedure

1. **Keep the rows.** One line per request group, with the count in the row. This is the only artefact that survives contact with a long night.
2. **Compute the total from the rows**, and print the row count next to it, so a reader can see the total is a sum and not a memory.
3. **When a summary disagrees, do not average and do not pick the middle.** Either recount from the rows, or label the summary with its scope: "38 requests, first two sections".
4. **Publish one number of record** and say which file holds it. Every other figure gets its scope attached or gets deleted.
5. **Recount the number of record at the end**, not at the start, because the rows keep growing until you stop.

## The tell

A headline number with no rows behind it, in a document that has rows elsewhere.

That is the whole test, and it takes about a minute: open the file with the itemisation, add it up, and compare it to the number in the summary. If they differ, the summary is now a scoped quote whether or not anyone has scoped it yet.

## Why it matters more than it looks

Request counts are how a reader judges whether a negative result is worth anything. "We tested the endpoint and it held" is worth a lot less than "sixteen requests, here are the two that would have shown otherwise". When the totals disagree, the whole evidence base reads as approximate, and approximate evidence gets discounted even when the individual rows are perfect.

The same failure shows up in every count a project keeps: how many hosts were read, how many endpoints were covered, how many findings were closed. Our own scope funnel had it last week: the buckets came to four short of the fetch count, and the record could not name the four because it printed totals and not the list. Same rule, same fix.

## Test it on your own last report

Take the headline number from the last report you wrote and try to recompute it from the rows, in under two minutes, without opening a chat log. If you cannot, the number is a claim about your memory, and the next person who checks it will find a different one.

The four figures and the resolution above are from the estate's request accounting row for the 2026-12-08 pass, in [zero-track-harness-public](https://github.com/Tawffik/zero-track-harness-public), where the per-row itemisation is the number of record.
