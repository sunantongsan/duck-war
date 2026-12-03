#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build
if [[ ! -f build/sajja-debug.jks ]]; then
  keytool -genkeypair -keystore build/sajja-debug.jks -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 3650 -storepass android -keypass android -dname "CN=Sajja Development"
fi
"${GRADLE_BIN:-gradle}" assembleDebug
cp build/outputs/apk/debug/*-debug.apk build/Sajja-0.4.2.apk
