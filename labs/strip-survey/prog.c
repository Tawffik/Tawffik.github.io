#include <stdio.h>
#include <string.h>

static const char *banner = "zt-fixture-banner-string";
const char *build_channel = "channel=stable";

int parse_token(const char *in) {
    if (strlen(in) < 8) {
        fprintf(stderr, "parse_token: token too short for %s\n", banner);
        return -1;
    }
    return 0;
}

int verify_license(const char *key) {
    const char *expected = "LICENCE-EXPECTED-VALUE-7f3a";
    if (strcmp(key, expected) == 0) {
        return 1;
    }
    fprintf(stderr, "verify_license: mismatch, see %s\n", __FILE__);
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 2) { printf("usage: %s <key>\n", argv[0]); return 2; }
    if (parse_token(argv[1]) != 0) return 1;
    printf("%s %s\n", banner, build_channel);
    return verify_license(argv[1]) ? 0 : 1;
}
