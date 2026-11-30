#!/bin/bash
# penguin-tensor: fetch Pixel Camera from the official cheetah factory image
# (privileged system app, e.g. for Wi-Fi QR connect). Same APK for cheetah and panther.
set -euo pipefail
DIR=vendor/google/camera
APK=$DIR/GoogleCamera.apk
URL="https://dl.google.com/dl/android/aosp/cheetah-cp3a.261005.002.a1-factory-5b5b06ad.zip"
SHA="56a3c939f4c0ba94bd7c171f9d417ee74c3ab59fefe9cd25c488df25b8a764e4"

mkdir -p "$DIR"
if [ -f "$APK" ] && echo "$SHA  $APK" | sha256sum -c --status; then
  echo "googlecamera: already present"
else
  TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
  echo "googlecamera: downloading factory image..."
  wget -q -O "$TMP/factory.zip" "$URL"
  unzip -q -o "$TMP/factory.zip" -d "$TMP"
  unzip -q -o "$(ls "$TMP"/*/image-*.zip | head -1)" product.img -d "$TMP"
  if file "$TMP/product.img" | grep -q sparse; then
    simg2img "$TMP/product.img" "$TMP/product.raw" && mv "$TMP/product.raw" "$TMP/product.img"
  fi
  "$(command -v debugfs || echo /usr/sbin/debugfs)" \
    -R "dump /priv-app/GoogleCamera/GoogleCamera.apk $APK.tmp" "$TMP/product.img" >/dev/null 2>&1
  if ! echo "$SHA  $APK.tmp" | sha256sum -c --status; then
    echo "googlecamera: ERROR checksum mismatch, not adding Pixel Camera"; rm -f "$APK.tmp"; exit 1
  fi
  mv "$APK.tmp" "$APK"
  echo "googlecamera: fetched"
fi

cat > "$DIR/Android.bp" <<'BP'
android_app_import {
    name: "GoogleCamera",
    owner: "google",
    apk: "GoogleCamera.apk",
    presigned: true,
    preprocessed: true,
    privileged: true,
    product_specific: true,
    enforce_uses_libs: false,
    dex_preopt: {
        enabled: false,
    },
}
BP
echo "patched: $DIR (GoogleCamera)"
