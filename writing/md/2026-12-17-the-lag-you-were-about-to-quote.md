# The lag you were about to quote moved by an order of magnitude in a year

*Published December 17, 2026 · Labels: Method, Threat intelligence*

There is a number people quote when they argue about patching windows: how long after a vulnerability is published does it show up on a list of exploited ones. It sounds like a constant of nature. It is not, and measuring it takes one file, one API and about a minute.

## The measurement

Two public sources, no keys and no target:

- the CISA Known Exploited Vulnerabilities catalog, one JSON file, where every entry carries a date added;
- the CVE.org record API, where every CVE carries a publication date.

For a sample of thirty additions, the lag is the difference between the two dates in days. Run it on two windows a year apart and the answer changes shape.

| window | median lag | added within 7 days | within 30 days | within 90 days |
|---|---|---|---|---|
| additions 2026-12-09 to 2026-12-16 | 175.5 days | 6/30 | 11/30 | 13/30 |
| additions 2025-10-24 to 2025-12-16 | 13 days | 14/30 | 17/30 | 24/30 |

Same feed, same method, one year apart. In the earlier window, nearly half the additions arrived within a week of publication. In the recent one, a fifth did, and the median addition was a CVE published five months earlier.

## What that does to a patching window

If you size a seven-day patching window on "the feed adds them within a week", you are quoting the 2025 distribution. In the 2026 sample that window caught 20% of additions instead of 47%.

The honest version of the claim is a distribution with a date on it: in the week of 9 December 2026, 6 of 30 additions were to CVEs published in the previous seven days, and the median lag was 175 days. That statement is checkable, and it tells a reader something a single number cannot, which is that the answer depends on which week you ask about.

## The anomaly worth knowing before you trust the join

Three of the thirty control-window entries have a negative lag: the catalog added them before the CVE was published. That is not time travel. It is two records disagreeing about when a thing happened, usually because a CVE is reserved and published late, or because a publication date was revised after the fact.

Any measurement that joins two public datasets on a date will hit this. If your analysis assumes lag is always positive, those rows either vanish silently in a filter or produce a nonsense average. Print the count of negative lags next to the median, always.

## The procedure

1. **Take the two dates from two sources, not one.** A feed that reports both its own dates is measuring itself.
2. **Sample a window you name.** "The week of 9 December 2026" is a window. "Recently" is not.
3. **Run a second window a year back** and compare. If the two distributions differ by an order of magnitude, you have found the thing worth writing down, and you have also found that your first number was not a constant.
4. **Count the negatives and the failures.** Rows that fail to join are not missing at random; they are usually the oldest or the newest records.
5. **Quote the distribution, not the median alone.** "6 of 30 within seven days, median 175" is a claim someone can re-run. "Around six months" is a mood.

## Why this belongs in a threat-intelligence post

The value of a feed is not that it exists, it is how stale it is relative to the thing you are deciding. That is measurable, cheap, and almost never measured. A team that knows its feed's lag distribution can say what a seven-day window actually buys, and a team that quotes a number from a conference slide cannot.

The script is at [labs/kev-lag/measure.py](https://github.com/Tawffik/Tawffik.github.io/blob/main/labs/kev-lag/measure.py), with the recorded result next to it in `result.json`. It fetches the catalog once, samples thirty additions per window, and sleeps between API calls. Total cost: one file download and sixty small requests.
