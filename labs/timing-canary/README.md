# timing-canary

A timing and race rig whose first output is what it cannot tell you.

A timing result is worth reporting when the rig can state its false-positive
rate at the sample size you used. This rig gets that number from a negative
control: the same test against the same endpoint with nothing planted. If the
negative control comes back PROVEN, the rig is measuring noise and nothing you
run afterwards means anything.

## Run it

```bash
python3 target.py &                    # vulnerable build on 127.0.0.1:8731
python3 rig.py calibrate --runs 20 --n 20 --ms 200
python3 rig.py time --ms 200 --n 30
python3 rig.py race --n 8
kill %1
python3 target.py --port 8732 --safe & # the fixed twin
python3 rig.py race --base http://127.0.0.1:8732 --n 8 --safe
```

Tests, no network needed: `python3 -m unittest discover -s tests`

## Verdicts

- `PROVEN` the two worlds are separated at the effect size you asked about.
- `NOT-PROVEN` the data rule out an effect that large. This is a result.
- `NOT-MEASURED` the sample cannot separate them. This is also a result, and
  it is the one most timing reports skip.

## What it does not do

- It does not pace itself against a live target. A 429 stops you, and a burst
  of requests to a real service is how an account gets flagged. Calibrate on a
  local target, then keep n small and the interval long on a live one.
- It does not decide that a delay is exploitable. It tells you the delay is
  there and how confident the measurement is; what it means is your call.

## jitter_proxy.py: calibrate on a path that is not loopback

`jitter_proxy.py` forwards requests to the target and sleeps a uniform random
0 to N milliseconds before each one, so the rig can be pointed at a path with
the noise of a real network without any root or `tc`:

    python3 jitter_proxy.py --listen 8742 --upstream 8731 --jitter-ms 80

`--jitter-ms 0` is a pass-through control: same proxy, no added latency.

Same target, same 20ms planted delay, 30 samples a side:

| path | verdict | median difference | 95% interval | width |
|---|---|---|---|---|
| loopback | PROVEN | 20.10ms | 20.07 to 20.12 | 0.05ms |
| proxy, jitter 0 | PROVEN | 20.13ms | 20.09 to 20.18 | 0.09ms |
| proxy, jitter 0-80 | NOT-PROVEN | 16.60ms | -2.84 to 32.97 | 35.8ms |

On the jittered path the negative control was still clean (0 of 20 runs
PROVEN with nothing planted) and the power check still passed (5 of 5 at
200ms planted). The rig was not lying: 20ms was below what that path could
resolve. At 50ms planted the jittered path returned PROVEN with a median
difference of 65.61ms and an interval of 40.99 to 83.13, a point estimate
31% above the truth.

The interval width is the resolution, and it belongs to the path. Plant a
delay the size of the effect you care about on the path you will actually
test before quoting a small number from it.
