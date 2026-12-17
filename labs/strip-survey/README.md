# strip-survey

Build one small C program twice, strip one of them, and count what survives.

    ./survey.sh

## The recorded run

    == prog-debug
       symbols:   38        functions: 6      strings: 159     size: 19240 bytes
    == prog-stripped
       symbols:    0        functions: 0      strings:  51     size: 14488 bytes

    fixture strings present:
       yes  zt-fixture-banner-string    (both)
       yes  LICENCE-EXPECTED-VALUE-7f3a (both)
       no   parse_token                 (debug only)
       no   verify_license              (debug only)
       yes  channel=stable              (both)
       yes  prog.c                      (both)

Stripping removed every symbol and every function name, and removed none of the
strings. The expected licence value is still in the stripped binary as a plain
string, and so is the source file name, which the compiler baked in for the
error path that prints `__FILE__`.
