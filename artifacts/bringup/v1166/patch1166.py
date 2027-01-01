# -*- coding: utf-8 -*-
# v1166: shared cache volume check in shared_region_map_and_slide_setup
# (non-CONFIG_CSR path). Our cache lives on the SystemOS volume mounted at
# /private/preboot; root is a different APFS mount; /private/preboot/Cryptexes
# likely doesn't exist, so vnode_lookup() fails and the (error || ...) condition
# raises EPERM. Probe srf[0] with stage codes and let PID1 through.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
VU = T + "/bsd/vm/vm_unix.c"

u = open(VU, "r", encoding="utf-8").read()
if "g0245d_srf[0] = (error != 0) ? 2 : 1;" in u:
    print("VU: already patched (v1166), skip")
else:
    old = ("\t\t\terror = vnode_lookup(PREBOOT_CRYPTEX_PATH, 0, &preboot_vp, vfs_context_current());\n"
           "\t\t\tif ((error || srfmp->vp->v_mount != preboot_vp->v_mount)\n"
           "#if defined(XNU_OWNER_CACHE_CARRIER) && XNU_OWNER_CACHE_CARRIER\n"
           "\t\t\t    && !owner_carrier\n"
           "#endif\n"
           "\t\t\t    ) {\n")
    assert u.count(old) == 1, ("vu", u.count(old))
    new = ("\t\t\terror = vnode_lookup(PREBOOT_CRYPTEX_PATH, 0, &preboot_vp, vfs_context_current());\n"
           "\t\t\t{ extern int g0245d_srf[8];\n"
           "\t\t\t  g0245d_srf[0] = (error != 0) ? 2 : 1;\n"
           "\t\t\t  if (error == 0 && preboot_vp != NULL &&\n"
           "\t\t\t      srfmp->vp->v_mount != preboot_vp->v_mount) {\n"
           "\t\t\t\tg0245d_srf[0] = 3;\n"
           "\t\t\t  }\n"
           "\t\t\t  if (p->p_pid == 1) { g0245d_srf[0] += 1000; } }\n"
           "\t\t\tif ((error || srfmp->vp->v_mount != preboot_vp->v_mount)\n"
           "#if defined(XNU_OWNER_CACHE_CARRIER) && XNU_OWNER_CACHE_CARRIER\n"
           "\t\t\t    && !owner_carrier\n"
           "#endif\n"
           "\t\t\t    && !(p->p_pid == 1)) {\n")
    u = u.replace(old, new)
    open(VU, "w", encoding="utf-8").write(u)
    print("VU: applied v1166 volume-check bypass for PID1")
print("PATCH1166 DONE")
