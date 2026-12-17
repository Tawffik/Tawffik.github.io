# signed-url

A URL signature that covers the path and expiry, and a handler that serves the
object named by a query parameter.

    python3 sign_probe.py

## The recorded run

    request                          code  verifier said                              body served
    honest request                   200   signature valid for /download/report.pdf   public report
    same signature, file parameter   200   signature valid for /download/report.pdf   confidential canary
    tampered path                    403   bad signature                              -
    expired                          403   expired                                    -

    1 of 4 requests served the confidential object

The signature is correct in the row that leaks. It was issued for
`/download/report.pdf`, the verifier confirms exactly that, and the handler then
serves the name in `file`. Rows three and four are the control: the verifier
does reject a tampered path and an expired signature, so the check is working on
the two properties it was built for.
