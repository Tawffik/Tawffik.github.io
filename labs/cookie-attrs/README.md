# cookie-attrs

Seven Set-Cookie variants, four questions per variant, verdicts computed from
the cookie rules rather than guessed.

    python3 cookie_probe.py

## The recorded run

    variant                    stored   cross-site   sibling      sent to /admin
    no attribute               yes      no           no           yes
    SameSite=None, no Secure   DROPPED  -            -            -
    SameSite=None, Secure      yes      YES          no           yes
    SameSite=Lax               yes      no           no           yes
    SameSite=Strict            yes      no           no           yes
    Domain=.example.test       yes      no           YES          yes
    Path=/admin                yes      no           no           yes

Two cells carry the piece. A cookie with no SameSite attribute is treated as Lax
by current browsers, so it is not sent cross-site, which reads like a pass and
is a default rather than a decision. And `SameSite=None` without `Secure` is
dropped at storage time: the cookie never exists, so a test that asks "is it
sent cross-site" answers no for a cookie that was never there.
