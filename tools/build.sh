#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${ANDROID_JAR:=${ANDROID_HOME:-}/platforms/android-35/android.jar}"
: "${BUILD_TOOLS:=${ANDROID_HOME:-}/build-tools/35.0.0}"
DEST=build
mkdir -p "$DEST"/{classes,dex}
src=app/src/main
asset_dir="$DEST/assets"
mkdir -p "$asset_dir"
cp -R "$src/assets/." "$asset_dir/"
python3 tools/prepare_library.py "$asset_dir/archive" ${SAJJA_CANON:+"--canon"} ${SAJJA_CANON:+"$SAJJA_CANON"}
"$BUILD_TOOLS/aapt2" compile --dir "$src/res" -o "$DEST/res.zip"
"$BUILD_TOOLS/aapt2" link -o "$DEST/base.apk" -I "$ANDROID_JAR" --manifest "$src/AndroidManifest.xml" -A "$asset_dir" -R "$DEST/res.zip" --auto-add-overlay -0 m4a
if [[ -n "${ECJ_JAR:-}" ]]; then
  java -jar "$ECJ_JAR" -8 -nowarn -encoding UTF-8 -classpath "$ANDROID_JAR" -d "$DEST/classes" "$src/java/th/sajja/stories/ReaderActivity.java"
else
  javac --release 8 -encoding UTF-8 -classpath "$ANDROID_JAR" -d "$DEST/classes" "$src/java/th/sajja/stories/ReaderActivity.java"
fi
mapfile -t classes < <(find "$DEST/classes" -name '*.class')
"$BUILD_TOOLS/d8" --lib "$ANDROID_JAR" --min-api 26 --output "$DEST/dex" "${classes[@]}"
cp "$DEST/base.apk" "$DEST/unsigned.apk"
(cd "$DEST/dex" && zip -q ../unsigned.apk classes.dex)
"$BUILD_TOOLS/zipalign" -f 4 "$DEST/unsigned.apk" "$DEST/aligned.apk"
: "${DEBUG_KEYSTORE:=$DEST/sajja-debug.jks}"
if [[ ! -f "$DEBUG_KEYSTORE" ]]; then
  keytool -genkeypair -keystore "$DEBUG_KEYSTORE" -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 3650 -storepass android -keypass android -dname "CN=Sajja Development" >/dev/null
fi
"$BUILD_TOOLS/apksigner" sign --ks "$DEBUG_KEYSTORE" --ks-key-alias androiddebugkey --ks-pass pass:android --out "$DEST/Sajja-0.2.0.apk" "$DEST/aligned.apk"
"$BUILD_TOOLS/apksigner" verify "$DEST/Sajja-0.2.0.apk"
