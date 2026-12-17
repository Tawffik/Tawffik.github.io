#!/bin/sh
# Build the planted-flaw APK and its fixed twin with the Android command-line tools.
# No root, no IDE, no Gradle. JAVA_HOME and ANDROID_HOME must be set.
set -e
: "${JAVA_HOME:?set JAVA_HOME to a JDK 17}"
: "${ANDROID_HOME:?set ANDROID_HOME to the SDK root}"
BT="$ANDROID_HOME/build-tools/34.0.0"
PLATFORM="$ANDROID_HOME/platforms/android-34/android.jar"
OUT=out
rm -rf "$OUT"; mkdir -p "$OUT/classes" "$OUT/dex"

"$JAVA_HOME/bin/javac" -source 17 -target 17 -classpath "$PLATFORM" -d "$OUT/classes" src/*.java
"$JAVA_HOME/bin/java" -cp "$BT/lib/d8.jar" com.android.tools.r8.D8 \
    --min-api 24 --output "$OUT/dex" "$OUT"/classes/io/zt/fixture/*.class

build_one() {
    manifest="$1"; apk="$2"
    "$BT/aapt2" link -o "$OUT/$apk-unsigned.apk" -I "$PLATFORM" \
        --manifest "$manifest" --min-sdk-version 24 --target-sdk-version 34
    ( cd "$OUT/dex" && zip -q "../$apk-unsigned.apk" classes.dex )
    "$BT/zipalign" -f 4 "$OUT/$apk-unsigned.apk" "$OUT/$apk-aligned.apk"
    "$BT/apksigner" sign --ks "$OUT/fixture.jks" --ks-pass pass:fixturepass \
        --key-pass pass:fixturepass --out "$OUT/$apk.apk" "$OUT/$apk-aligned.apk"
    "$BT/apksigner" verify --print-certs "$OUT/$apk.apk" | head -2
}

if [ ! -f "$OUT/fixture.jks" ]; then
    "$JAVA_HOME/bin/keytool" -genkeypair -keystore "$OUT/fixture.jks" -storepass fixturepass \
        -keypass fixturepass -alias fixture -keyalg RSA -keysize 2048 -validity 3650 \
        -dname "CN=Zero Track Fixture" >/dev/null 2>&1
fi

build_one AndroidManifest.vulnerable.xml fixture-vulnerable
build_one AndroidManifest.fixed.xml fixture-fixed
ls -l "$OUT"/fixture-*.apk
