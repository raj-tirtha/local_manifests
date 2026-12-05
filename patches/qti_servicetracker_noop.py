import sys
p='frameworks/base/services/core/java/com/android/server/wm/ActivityTaskSupervisor.java'
s=open(p).read()
if 'penguin-tensor: servicetracker-noop' in s: print('already patched'); sys.exit(0)
old='    public IServicetracker getServicetrackerInstance() {\n'
if s.count(old)!=1: print('ERROR: anchor not found'); sys.exit(1)
s=s.replace(old, old+'        if (true) return null; // penguin-tensor: servicetracker-noop (no QTI servicetracker on Pixel)\n')
open(p,'w').write(s); print('patched:',p)
