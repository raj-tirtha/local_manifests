import sys,re
base='frameworks/native/libs/gui/QtiExtension/'
helper='''
// penguin-tensor: perfservice-once (look up vendor.perfservice once per process)
static sp<IBinder> qtiPerfServiceOnce() {
    static sp<IBinder> s = defaultServiceManager()->checkService(String16("vendor.perfservice"));
    return s;
}
'''
for f in ['QtiSurfaceExtension.cpp','QtiFenceMonitorExtension.cpp']:
    p=base+f; s=open(p).read()
    if 'penguin-tensor: perfservice-once' in s: print('already patched:',p); continue
    old='sPerfService = sm->checkService(String16("vendor.perfservice"));'
    if s.count(old)!=1: print('ERROR anchor:',p); sys.exit(1)
    m=re.search(r'namespace android(?:::libguiextension)? \{\n', s)
    if not m: print('ERROR namespace:',p); sys.exit(1)
    s=s[:m.end()]+helper+s[m.end():]
    s=s.replace(old,'sPerfService = qtiPerfServiceOnce();')
    open(p,'w').write(s); print('patched:',p)
