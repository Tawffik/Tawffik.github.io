# path-allowlist

A deny rule that tests the raw request path against a prefix, and a router that
normalises before routing. Every variant below is the same resource to the
router and a different string to the deny rule.

    python3 path_probe.py

## The recorded run

    request path           gate       router         verdict
    /admin                 DENY       admin-handler  blocked
    /ADMIN                 DENY       admin-handler  blocked
    /Admin                 DENY       admin-handler  blocked
    /admin/                DENY       admin-handler  blocked
    /admin//               DENY       admin-handler  blocked
    //admin                ALLOW      admin-handler  BYPASS
    /%61dmin               ALLOW      admin-handler  BYPASS
    /a%64min               ALLOW      admin-handler  BYPASS
    /admin%2f              DENY       admin-handler  blocked
    /./admin               ALLOW      admin-handler  BYPASS
    /public/../admin       ALLOW      admin-handler  BYPASS
    /admin;.css            DENY       public-handler blocked
    /admin%00.css          DENY       public-handler blocked
    /public/%2e%2e/admin   ALLOW      admin-handler  BYPASS
    /%2e/admin             ALLOW      admin-handler  BYPASS

    15 variants: gate allowed 7, router served the admin handler for 13, bypass 7

The five obvious forms are denied, which is the control: the deny rule works
for the strings it was written against. The seven bypasses are all forms the
gate never saw, because the router decodes and collapses them before routing.

The router is my own, and its normalisation is stated in the file. A real stack
normalises differently; the method is the variant table, not these particular
seven.
