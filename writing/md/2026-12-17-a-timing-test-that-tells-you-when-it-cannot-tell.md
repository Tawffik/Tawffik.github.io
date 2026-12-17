# A timing test that tells you when it cannot tell

*Published December 17, 2026 · Labels: Method, Tools*

Timing findings are the easiest kind to invent and the hardest kind to defend. A request comes back 200ms slower under one condition than another, a story forms around it, and the story is usually wrong: the 200ms was a cache miss, a garbage collection, a load balancer with a cold connection, or the second request warming something the first one touched.

The way out is not a better story. It is a number the rig produces about itself before it measures the target: its false-positive rate at the sample size you are about to use.

## The rule

A timing result is reportable when the rig can state its own false-positive rate for that target and that sample size. You get the number from a negative control: the same test, against the same endpoint, with nothing planted.

If the negative control ever comes back "there is a delay", the rig is measuring noise and nothing you run afterwards means anything.

That is the whole rule, and it costs one extra pass.

## The tool

[timing-canary](https://tawffik.github.io/labs/timing-canary/) is the rig we use, about 300 lines of standard library Python with a planted local target. Two modes:

- **time** sends an interleaved baseline and sample, then bootstraps a confidence interval for the difference in medians. Interleaved matters: measuring all the baseline first and all the sample second measures the machine's mood, not the endpoint.
- **race** sends the same state-changing request N times concurrently and compares against a serial control of the same N. The signal is a state outcome, not a faster response: how many times the coupon redeemed, and what the balance did.

Both return one of three verdicts, and the third one is the point of the tool.

## Three verdicts, not two

- **PROVEN**: the confidence interval excludes zero, so the two worlds are separated.
- **NOT-PROVEN**: the interval sits inside the effect size you said you cared about, so the data rule out an effect that large. That is a real result.
- **NOT-MEASURED**: the interval is wider than the effect size, so the sample cannot tell the two worlds apart.

Most timing reports have two outcomes and call the third one "inconclusive" before moving on. Inconclusive is a state nobody revisits. NOT-MEASURED is a measurement of the rig, and it tells you exactly what to change: more samples, a quieter target, or a smaller claim.

## The numbers from a recorded run

On a loopback target, at n=30 per arm, a planted 200ms delay came back PROVEN with a median difference of 200.08ms and a 95% interval of 200.05 to 200.14.

The calibration pass is the one that licenses that result. Twenty runs of the same test with nothing planted produced zero PROVEN verdicts, a false-positive rate of 0.0, and five runs with the delay planted produced five PROVEN verdicts. The recorded output is in `run.json` next to the tool.

The race mode on the same target:

- vulnerable build, n=8: one success serially, eight concurrently, balance -700 on a 100-unit coupon. PROVEN.
- fixed build, n=8: one success serially, one concurrently, balance 0. NOT-PROVEN.

The fixed build is the control for the vulnerable one. A race rig that only ever runs against the vulnerable build has not shown that it can fail.

## What the numbers rule out, and what they do not

They rule out, at n=20 on that target, a false positive at 200ms: zero in twenty runs. They do not rule out a false positive at 20ms, because the sample was never sized for it, and the honest way to find out is to run `calibrate --ms 20` and watch the false-positive count.

They also say nothing about a live target. A loopback baseline has a median of under a millisecond; a real one has jitter from the network, the edge, the application and the neighbours. That is exactly why calibrate is the first command and not the last: run it against the live endpoint, with nothing planted, and if the false-positive rate is not zero, your n is too small or your statistic is too fragile for that target.

## The procedure, in the order it is done

1. **Calibrate on the live endpoint.** Nothing planted, n as large as your request budget allows, and pace it. A 429 stops the run and teaches you nothing.
2. **Read the false-positive count.** Zero is the only number that licenses a later PROVEN. Anything else, raise n or change the statistic before you test anything.
3. **Test the thing you care about**, with the same n and the same interleaving.
4. **Report the interval, not the delta.** "200ms slower" is a story; "200.05 to 200.14ms, at n=30, with a 0.0 false-positive rate on this target" is a measurement.
5. **When the verdict is NOT-MEASURED, say so and stop.** A second run with a bigger n after seeing the answer is how a false positive gets published.

## Where it goes wrong in practice

- **Timing a cached response.** A CDN answers in 5ms and you conclude the origin is fast. Check `Age` and `X-Cache` first, and repeat the request to see whether the second one is the same.
- **Not pacing.** Concurrency is the fastest way to be rate limited, and being rate limited looks exactly like a delay if you are only measuring time.
- **Using the mean.** One 3-second outlier moves a mean by 100ms and a median by nothing. Medians and intervals, or you are measuring your own noise.
- **Choosing n after the result.** The sample size is part of the claim. Pick it in the calibration pass and keep it.

The tool, the planted target, the tests and the recorded run are at [tawffik.github.io/labs/timing-canary](https://tawffik.github.io/labs/timing-canary/). It runs offline, so you can calibrate your own rig against a known answer before you point it at anything real.
