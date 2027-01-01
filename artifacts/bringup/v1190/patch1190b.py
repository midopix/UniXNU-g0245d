VMF = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/vm/vm_fault.c"
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
s = open(VMF).read()
A = ("unsigned long long g0245d_cowf[128][6];   /* v1190 COW decision ring */\n"
     "unsigned int g0245d_cowf_n;               /* v1190 */\n")
assert s.count(A) == 1, s.count(A)
s = s.replace(A, "", 1)
open(VMF, "w").write(s)

a = open(ARM).read()
B = "unsigned long long g0245d_d0[16], g0245d_d1[8];   /* v1189 page reads */\n"
assert a.count(B) == 1
a = a.replace(B, B + "unsigned long long g0245d_cowf[128][6];   /* v1190 COW ring */\nunsigned int g0245d_cowf_n;               /* v1190 */\n", 1)
open(ARM, "w").write(a)
print("v1190b moved cowf defs to arm_init.c")
