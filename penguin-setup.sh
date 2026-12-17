#!/bin/bash
# Run from the Penguin OS source root after syncing, before building cheetah or panther.
set -e
for dev in cheetah panther; do
  mkdir -p vendor/aospa/products/$dev
  cat > vendor/aospa/products/$dev/beans.xml <<'XML'
<?xml version='1.0' encoding='utf-8'?>
<!-- Dependencies are provided by .repo/local_manifests/cheetah.xml -->
<manifest>
</manifest>
XML
done
# Hide Qualcomm-only repos from Soong (Pixel 7/7 Pro are Tensor)
for d in vendor/qcom/common \
         vendor/qcom/opensource/data-ipa-cfg-mgr \
         vendor/qcom/opensource/data-ipa-cfg-mgr-legacy \
         vendor/qcom/opensource/dataservices \
         vendor/qcom/opensource/recovery-ext \
         vendor/qcom/opensource/thermal-hal \
         vendor/qcom/opensource/libvmmem \
         hardware/qcom/bootctrl \
         hardware/google/pixel/touch; do
  [ -d "$d" ] && touch "$d/.find-ignore"
done
rm -rf out/.module_paths
echo "Penguin OS cheetah setup done."

# Tensor: stop QTI-only framework lookups from retrying forever
python3 "$(dirname "$0")/patches/qti_noretry.py"
python3 "$(dirname "$0")/patches/qti_a2dp_offload.py"
# python3 "$(dirname "$0")/patches/qti_vendor_props_default.py"
python3 "$(dirname "$0")/patches/qti_libgui_props_once.py"
python3 "$(dirname "$0")/patches/qti_libgui_perfservice_once.py"
python3 "$(dirname "$0")/patches/qti_servicetracker_noop.py"
python3 "$(dirname "$0")/patches/powerinsight_fixes.py"
bash "$(dirname "$0")/patches/googlecamera.sh" || echo "WARNING: Pixel Camera not added"

# AOSPA's recovery minui DRM backend is Qualcomm SDE-only; on Tensor (Exynos DRM) recovery hangs at the logo.
# Use LineageOS's generic DRM backend instead.
M=bootable/recovery/minui; R="$(dirname "$0")/patches/recovery-minui"
if ! cmp -s "$R/graphics_drm.cpp" "$M/graphics_drm.cpp" || ! cmp -s "$R/graphics_drm.h" "$M/graphics_drm.h"; then
  cp "$R/graphics_drm.cpp" "$R/graphics_drm.h" "$M/" && echo "patched: bootable/recovery/minui (generic DRM)"
else
  echo "already patched: bootable/recovery/minui"
fi
