#!/usr/bin/env python3
# PowerInsight fixes for devices without capacity_full (e.g. Pixel / Tensor):
#  1. Remember sysfs paths that don't exist and stop re-reading them every poll
#     (was logging "Failed to read .../capacity_full" twice every ~14 s).
#  2. Only fall back to capacity_full when charge_full_design is unavailable.
#  3. Label shared system UIDs properly instead of a random package
#     (UID 1000 showed as "Fused Location", "Settings Storage", "Dynamic System Updates").
import sys

P = 'frameworks/base/services/core/java/com/android/server/powerinsight/PowerInsightService.java'
TAG = 'penguin: powerinsight-fixes'
s = open(P).read()
if TAG in s:
    print('already patched:', P); sys.exit(0)

def sub(old, new, count=1):
    global s
    n = s.count(old)
    if n < count:
        print(f'ERROR expected {count} match(es), found {n}:', old.splitlines()[0][:80]); sys.exit(1)
    s = s.replace(old, new)

sub('import java.util.List;\n',
    'import java.util.List;\nimport java.util.Set;\nimport java.util.concurrent.ConcurrentHashMap;\n'
    'import java.io.FileNotFoundException;\nimport android.os.Process;\nimport android.os.UserHandle;\n')

sub('    private int readIntFromFile(String path) {\n        if (path == null) return 0;\n',
    '    // ' + TAG + '\n'
    '    private final Set<String> mMissingPaths = ConcurrentHashMap.newKeySet();\n\n'
    '    private int readIntFromFile(String path) {\n        if (path == null || mMissingPaths.contains(path)) return 0;\n')
sub('        } catch (Exception e) {\n            if (DEBUG) Slog.w(TAG, "Failed to read " + path + ": " + e.getMessage());\n            return 0;\n',
    '        } catch (FileNotFoundException e) {\n'
    '            mMissingPaths.add(path);\n'
    '            if (DEBUG) Slog.i(TAG, "Not present, skipping from now on: " + path);\n'
    '            return 0;\n'
    '        } catch (Exception e) {\n            if (DEBUG) Slog.w(TAG, "Failed to read " + path + ": " + e.getMessage());\n            return 0;\n')

sub('        int capacityFull = readIntFromFile(mBatteryBasePath + "/capacity_full");\n'
    '        if (capacityFull == 0) capacityFull = readIntFromFile("/sys/class/power_supply/bms/capacity_full");\n\n'
    '        // Handle both mAh and uAh',
    '        int capacityFull = 0;\n'
    '        if (chargeDesign <= 0) {\n'
    '            capacityFull = readIntFromFile(mBatteryBasePath + "/capacity_full");\n'
    '            if (capacityFull == 0) capacityFull = readIntFromFile("/sys/class/power_supply/bms/capacity_full");\n'
    '        }\n\n'
    '        // Handle both mAh and uAh')

sub('                try {\n                    ApplicationInfo info = pm.getApplicationInfo(packageName, 0);\n'
    '                    CharSequence label = pm.getApplicationLabel(info);\n'
    '                    app.appLabel = label != null ? label.toString() : packageName;\n'
    '                } catch (Exception ignored) {\n                    app.appLabel = packageName;\n                }\n',
    '                String sysLabel = systemUidLabel(uid);\n'
    '                if (sysLabel != null) {\n'
    '                    app.appLabel = sysLabel;\n'
    '                } else try {\n                    ApplicationInfo info = pm.getApplicationInfo(packageName, 0);\n'
    '                    CharSequence label = pm.getApplicationLabel(info);\n'
    '                    app.appLabel = label != null ? label.toString() : packageName;\n'
    '                } catch (Exception ignored) {\n                    app.appLabel = packageName;\n                }\n')
sub('    private int getTotalCapacityMah() {\n',
    '    // ' + TAG + ': shared system UIDs map to many packages; name them by role\n'
    '    private static String systemUidLabel(int uid) {\n'
    '        int appId = UserHandle.getAppId(uid);\n'
    '        if (appId >= Process.FIRST_APPLICATION_UID) return null;\n'
    '        switch (appId) {\n'
    '            case Process.ROOT_UID: return "Kernel & root services";\n'
    '            case Process.SYSTEM_UID: return "Android System";\n'
    '            case Process.PHONE_UID: return "Phone & mobile network";\n'
    '            case Process.BLUETOOTH_UID: return "Bluetooth";\n'
    '            case Process.NFC_UID: return "NFC";\n'
    '            case Process.AUDIOSERVER_UID: return "Audio server";\n'
    '            case Process.MEDIA_UID: return "Media server";\n'
    '            case Process.NETWORK_STACK_UID: return "Network stack";\n'
    '            default: return "System services";\n'
    '        }\n'
    '    }\n\n'
    '    private int getTotalCapacityMah() {\n')

open(P, 'w').write(s)
print('patched:', P)
