# fail-closed

Two builds of one policy evaluator. The rule table is identical; the only
difference is what the evaluator answers when no rule matches.

    python3 policy.py

## The recorded run

    200 requests, 4 classes of 50, same rule table, one line different

    == vulnerable (default ALLOW)
      explicit-allow   expected met  50   not met   0
      explicit-deny    expected met  50   not met   0
      no-rule          expected met   0   not met  50
      malformed-rule   expected met   0   not met  50

    == fixed (default DENY)
      explicit-allow   expected met  50   not met   0
      explicit-deny    expected met  50   not met   0
      no-rule          expected met  50   not met   0
      malformed-rule   expected met  50   not met   0

100 of the 200 requests change verdict, and they are exactly the two classes
where the rule table has nothing to say. The two classes with a matching rule
are 50 of 50 correct in both builds, which is the control: the fix did not
touch rule matching, only the default.

`malformed-rule` covers a rule that is present but whose effect is neither
allow nor deny, which falls through to the same default as an absent rule.
