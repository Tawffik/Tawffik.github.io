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
