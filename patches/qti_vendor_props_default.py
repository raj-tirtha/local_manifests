import re,sys
jobs=[
 ('frameworks/base/core/java/android/view/DisplayCutout.java', r'SystemProperties\.getInt\(\s*"vendor\.display\.disable_rounded_corner"\s*,\s*0\s*\)', '0 /* penguin-tensor: vendor prop */'),
 ('frameworks/base/packages/SystemUI/src/com/android/systemui/ScreenDecorations.java', r'SystemProperties\.getInt\(\s*"vendor\.display\.disable_rounded_corner"\s*,\s*0\s*\)', '0 /* penguin-tensor: vendor prop */'),
 ('frameworks/base/packages/SystemUI/src/com/android/systemui/assist/ui/DisplayUtils.java', r'SystemProperties\.getInt\(\s*"vendor\.display\.disable_rounded_corner"\s*,\s*([^()]+?)\s*\)', r'\1 /* penguin-tensor: vendor prop */'),
 ('frameworks/base/core/java/android/hardware/Camera.java', r'SystemProperties\.get\(\s*"vendor\.camera\.aux\.package(?:exclude)?list"\s*,\s*([^()]+?)\s*\)', r'\1 /* penguin-tensor: vendor prop */'),
 ('frameworks/av/services/audiopolicy/managerdefault/AudioPolicyManager.cpp', r'property_get_bool\(\s*"vendor\.audio\.afe\.proxy\.enabled"\s*,\s*true\s*/\*\s*default_value\s*\*/\s*\)', 'true /* penguin-tensor: vendor prop */'),
]
for p,pat,rep in jobs:
    s=open(p).read()
    if 'penguin-tensor: vendor prop' in s: print('already patched:',p); continue
    s2,n=re.subn(pat,rep,s)
    if n==0: print('ERROR no match:',p); sys.exit(1)
    open(p,'w').write(s2); print(f'patched ({n}x):',p)
