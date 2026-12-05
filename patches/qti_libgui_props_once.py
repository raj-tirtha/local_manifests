import sys
fixes=[('frameworks/native/libs/gui/QtiExtension/QtiSurfaceExtension.cpp','vendor.display.enable_optimal_refresh_rate','sQtiOrr'),
       ('frameworks/native/libs/gui/Surface.cpp','vendor.gpp.create_frc_extension','sQtiFrc')]
for p,prop,v in fixes:
    s=open(p).read()
    if 'penguin-tensor: prop-once '+prop in s: print('already patched:',p); continue
    old='property_get("%s", value, "0");'%prop
    if s.count(old)!=1: print('ERROR anchor:',p,prop); sys.exit(1)
    new=('{ /* penguin-tensor: prop-once %s */ static char %sVal[PROPERTY_VALUE_MAX]; '
         'static bool %sInit = [](){ property_get("%s", %sVal, "0"); return true; }(); (void)%sInit; '
         'memcpy(value, %sVal, PROPERTY_VALUE_MAX); }')%(prop,v,v,prop,v,v,v)
    s=s.replace(old,new); open(p,'w').write(s); print('patched:',p)
