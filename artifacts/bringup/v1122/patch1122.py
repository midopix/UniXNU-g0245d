# -*- coding: utf-8 -*-
# v1122: v1121 facts - trust cache bypass worked (tc_bypass=4), exec of launchd
# went on to exec_copyout_strings(), where bcopyout() to 0x16f0edeb8 (unix
# stack top 0x16f0ee000 - 0x148) took an L1 translation fault 4x, vm_fault
# never resolved it, copyout returned EFAULT, exec failed after the point of
# no return -> SIGKILL of initproc -> panic "unexpected SIGKILL of %s".
# This build only ADDS PROBES (no control flow change):
#   * sleh.c   : in-window copy of far/map/result/fault_type
#   * vm_fault.c: result of vm_map_lookup_and_lock_object + entry prot/object
#                 + map min/max + vaddr
#   * pmap.c   : pmap_expand out-of-range check (v vs pmap min/max), and the
#                 min/max recorded by pmap_create_options
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
SLEH = T + "/osfmk/arm64/sleh.c"
VMF = T + "/osfmk/vm/vm_fault.c"
PMAP = T + "/osfmk/arm/pmap/pmap.c"
import io

def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

arm = rd(ARM)
if "g0245d_vff_l" not in arm:
    old = "unsigned int  g0245d_tc_bypass;    /* query_trust_cache early-outs (v1121) */\n"
    assert arm.count(old) == 1
    add = (
        "/* g0245d v1122: vm_fault / pmap_expand diagnostics */\n"
        "unsigned int  g0245d_vff_l, g0245d_vff_h;   /* sleh: fault_addr lo/hi */\n"
        "unsigned int  g0245d_vfm;                   /* sleh: map used (lo32) */\n"
        "unsigned int  g0245d_vfr2;                  /* sleh: vm_fault result */\n"
        "unsigned int  g0245d_vft2;                  /* sleh: fault_type */\n"
        "unsigned int  g0245d_lu_n, g0245d_lu_kr, g0245d_lu_prot, g0245d_lu_obj,\n"
        "              g0245d_lu_off, g0245d_lu_minl, g0245d_lu_minh,\n"
        "              g0245d_lu_maxl, g0245d_lu_maxh, g0245d_lu_val, g0245d_lu_vah;\n"
        "unsigned int  g0245d_px_n, g0245d_px_oor, g0245d_px_vl, g0245d_px_vh,\n"
        "              g0245d_px_minl, g0245d_px_minh, g0245d_px_maxl, g0245d_px_maxh;\n"
        "unsigned int  g0245d_pm_n, g0245d_pm_minl, g0245d_pm_minh,\n"
        "              g0245d_pm_maxl, g0245d_pm_maxh;\n"
    )
    arm = arm.replace(old, old + add, 1)
    wr(ARM, arm); print("arm ok")
else:
    print("arm skip")

s = rd(SLEH)
if "g0245d_vff_l" not in s:
    old = ("\t\tif (result == KERN_SUCCESS) {\n"
           "\t\t\treturn;\n"
           "\t\t}\n"
           "\n"
           "\t\t/*\n"
           "\t\t *  If we have a recover handler, invoke it now.\n"
           "\t\t */\n"
           "\t\tif (recover) {\n")
    assert s.count(old) == 1, s.count(old)
    add = ("\t\t{ extern unsigned int g0245d_vff_l, g0245d_vff_h, g0245d_vfm,\n"
           "\t\t      g0245d_vfr2, g0245d_vft2;\n"
           "\t\t  g0245d_vff_l = (unsigned int)((unsigned long long)fault_addr & 0xffffffffULL);\n"
           "\t\t  g0245d_vff_h = (unsigned int)((unsigned long long)fault_addr >> 32);\n"
           "\t\t  g0245d_vfm = (unsigned int)((unsigned long)map & 0xffffffffUL);\n"
           "\t\t  g0245d_vfr2 = (unsigned int)(result & 0xffff);\n"
           "\t\t  g0245d_vft2 = (unsigned int)fault_type; }\n")
    s = s.replace(old, add + old, 1)
    wr(SLEH, s); print("sleh ok")
else:
    print("sleh skip")

f = rd(VMF)
if "g0245d_lu_n" not in f:
    old = ("\t    &real_map,\n"
           "\t    &object_is_contended);\n"
           "\n"
           "\tif (kr != KERN_SUCCESS) {\n")
    assert f.count(old) == 1, f.count(old)
    add = ("\t{ extern unsigned int g0245d_lu_n, g0245d_lu_kr, g0245d_lu_prot,\n"
           "\t      g0245d_lu_obj, g0245d_lu_off, g0245d_lu_minl, g0245d_lu_minh,\n"
           "\t      g0245d_lu_maxl, g0245d_lu_maxh, g0245d_lu_val, g0245d_lu_vah;\n"
           "\t  g0245d_lu_n++;\n"
           "\t  g0245d_lu_kr = (unsigned int)(kr & 0xffff);\n"
           "\t  g0245d_lu_prot = (unsigned int)prot;\n"
           "\t  g0245d_lu_obj = (unsigned int)((unsigned long)object & 0xffffffffUL);\n"
           "\t  g0245d_lu_off = (unsigned int)(offset & 0xffffffffUL);\n"
           "\t  g0245d_lu_minl = (unsigned int)(map->min_offset & 0xffffffffUL);\n"
           "\t  g0245d_lu_minh = (unsigned int)(map->min_offset >> 32);\n"
           "\t  g0245d_lu_maxl = (unsigned int)(map->max_offset & 0xffffffffUL);\n"
           "\t  g0245d_lu_maxh = (unsigned int)(map->max_offset >> 32);\n"
           "\t  g0245d_lu_val = (unsigned int)(vaddr & 0xffffffffUL);\n"
           "\t  g0245d_lu_vah = (unsigned int)(vaddr >> 32); }\n")
    f = f.replace(old, add + old, 1)
    wr(VMF, f); print("vmf ok")
else:
    print("vmf skip")

p = rd(PMAP)
if "g0245d_px_oor" not in p:
    old = ("\tif (__improbable((v < pmap->min) || (v >= pmap->max))) {\n"
           "\t\treturn KERN_INVALID_ADDRESS;\n"
           "\t}\n"
           "\tpmap_paddr_t    pa;\n")
    assert p.count(old) == 1, p.count(old)
    add = ("\t{ extern unsigned int g0245d_px_n, g0245d_px_oor, g0245d_px_vl,\n"
           "\t      g0245d_px_vh, g0245d_px_minl, g0245d_px_minh,\n"
           "\t      g0245d_px_maxl, g0245d_px_maxh;\n"
           "\t  g0245d_px_n++;\n"
           "\t  g0245d_px_vl = (unsigned int)(v & 0xffffffffUL);\n"
           "\t  g0245d_px_vh = (unsigned int)(v >> 32);\n"
           "\t  g0245d_px_minl = (unsigned int)(pmap->min & 0xffffffffUL);\n"
           "\t  g0245d_px_minh = (unsigned int)(pmap->min >> 32);\n"
           "\t  g0245d_px_maxl = (unsigned int)(pmap->max & 0xffffffffUL);\n"
           "\t  g0245d_px_maxh = (unsigned int)(pmap->max >> 32);\n"
           "\t  if ((v < pmap->min) || (v >= pmap->max)) {\n"
           "\t\tg0245d_px_oor++;\n"
           "\t  } }\n")
    p = p.replace(old, add + old, 1)
    wr(PMAP, p); print("pmap expand ok")
else:
    print("pmap expand skip")

if "g0245d_pm_n" not in p:
    old = "\tp->max = pmap_user_va_size(p);\n"
    assert p.count(old) == 1, p.count(old)
    add = ("\t{ extern unsigned int g0245d_pm_n, g0245d_pm_minl, g0245d_pm_minh,\n"
           "\t      g0245d_pm_maxl, g0245d_pm_maxh;\n"
           "\t  g0245d_pm_n++;\n"
           "\t  g0245d_pm_minl = (unsigned int)(p->min & 0xffffffffUL);\n"
           "\t  g0245d_pm_minh = (unsigned int)(p->min >> 32);\n"
           "\t  g0245d_pm_maxl = (unsigned int)(p->max & 0xffffffffUL);\n"
           "\t  g0245d_pm_maxh = (unsigned int)(p->max >> 32); }\n")
    p = p.replace(old, old + add, 1)
    wr(PMAP, p); print("pmap create ok")
else:
    print("pmap create skip")

print("PATCH1122 DONE")
