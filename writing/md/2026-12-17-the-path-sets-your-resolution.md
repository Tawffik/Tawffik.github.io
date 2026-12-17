# The smallest difference your test can see belongs to the path, not the rig

*Published December 17, 2026 · Labels: Method, Network*

A timing test on loopback resolves twenty milliseconds to a hundredth of a millisecond. The same test, unchanged, pointed at the same target through a path with eighty milliseconds of jitter, cannot resolve twenty milliseconds at all. Nothing about the code changed. The answer changed because the path changed, and the only way to know which answer you are looking at is to measure the path before you trust a small effect.

## The artifact

`labs/timing-canary/jitter_proxy.py` is a forwarding proxy that adds a uniform random delay between zero and a number of milliseconds you choose, before passing each request upstream. Standard library only, loopback only:

    python3 jitter_proxy.py --listen 8742 --upstream 8731 --jitter-ms 80

With `--jitter-ms 0` it is a pass-through control. If the rig's verdicts differ between the pass-through and the jittered path, the difference is the path and nothing else. That control is what makes the rest of this readable: it rules out the proxy itself as the cause.

## The measurement

One target, one rig, one planted delay of 20ms, three paths, 30 samples each side. The verdicts come from the rig described in the earlier post: PROVEN when the interval around the median difference excludes zero, NOT-PROVEN when it does not, NOT-MEASURED when the run could not be trusted.

| Path | Verdict at 20ms planted | Median difference | 95% interval | Interval width |
|---|---|---|---|---|
| Loopback | PROVEN | 20.10ms | 20.07 to 20.12 | 0.05ms |
| Proxy, jitter 0ms | PROVEN | 20.13ms | 20.09 to 20.18 | 0.09ms |
| Proxy, jitter 0 to 80ms | NOT-PROVEN | 16.60ms | -2.84 to 32.97 | 35.8ms |

Read the last row twice. The delay was really there. The target really did answer 20ms later. The rig, which is the same rig that resolved 20ms to within 0.05ms on loopback, looked at the same effect through a jittered path and said it could not tell.

That is not a false positive, and it is worth being precise about why. On the jittered path I also ran the negative control: 20 runs with nothing planted, and all 20 came back NOT-PROVEN. Then 5 runs with 200ms planted, and all 5 came back PROVEN. So the rig was not lying in either direction. It was reporting honestly that the effect I gave it was below what that path could resolve.

The width of the interval is the resolution, and it is not a property of the code. It went from 0.05ms to 35.8ms, a factor of about 700, because I put 80ms of jitter in the way.

## Where the estimate goes wrong as well as the verdict

Raise the planted delay on the same jittered path to 50ms and the verdict comes back PROVEN, with a median difference of 65.61ms and an interval of 40.99 to 83.13. The truth is 50ms. The point estimate is 31% high. The interval covers the truth, which is the whole reason to report the interval and not the number next to it.

Two failure modes, then, and they need different fixes. Below the resolution the test says NOT-PROVEN and you might mistake that for absence. Just above it the test says PROVEN and hands you a point estimate that is a draw from a wide distribution, and if you quote that number as a measurement you are quoting noise with a decimal point on it.

## The rule

Before you quote a small effect from any timing test, spend one extra run on a control that plants a delay the size of the effect you are looking for, on the path you will actually test:

1. **Plant the effect size you care about, on the real path.** Not a big one. If you are hunting a 20ms difference, plant 20ms. A 200ms control proves the rig works, not that it can see your case.
2. **Read the verdict and the interval width.** NOT-PROVEN at your effect size means the path cannot resolve it: the honest output is "this test cannot tell", and the fix is more samples, a quieter path, or a different signal entirely. PROVEN means you can proceed, and the width tells you how much of your number is real.
3. **Report the interval and n with every timing claim.** On a noisy path the point estimate can be a third off. The interval is what survived the path.

The test for whether you got this right: if your write-up would read the same on loopback as on the path you actually measured, you have not reported the path. State the interval width, state n, and state that you planted a control of the same size as the effect.

## What this does not prove

It does not say a jittered path makes a real vulnerability disappear. A large enough effect survives a lot of noise: 200ms planted came back PROVEN on the jittered path five times out of five. It says that the boundary between "I measured a difference" and "I measured my own network" is set by the path, and it is cheap to find where that boundary is before you quote a number across it.
