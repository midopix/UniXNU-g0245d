# -*- coding: utf-8 -*-
# v1163: per-step error recorder for ubc_cs_blob_add on the F_ADDFILESIGS_RETURN
# path (EPERM root cause). g0245d_csb[16]:
#  [0] cs_blob_init_validated err   [1] reconstitute(1st) err
#  [2] register_code_signature_monitor err  [3] mac_vnode_check_signature err
#  [4] cs_flags after mac hook      [5] signer_type after mac hook
#  [6] verify_code_signature_monitor err  [7] reconstitute_2nd err
#  [8] setup_multilevel_hashing err [9] validate_auxiliary_signed_blobs err
#  [10] accelerate_entitlement_queries err
#  [12] flags arg  [13] platform arg  [14] blob size arg
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
UB = T + "/bsd/kern/ubc_subr.c"

a = open(ARM, "r", encoding="utf-8").read()
if "g0245d_csb" not in a:
    old = "int g0245d_vnprobe[8];"
    assert a.count(old) == 1, ("arm decl", a.count(old))
    a = a.replace(old, old + "\nint g0245d_csb[16];")
    open(ARM, "w", encoding="utf-8").write(a)
    print("ARM: g0245d_csb declared")
else:
    print("ARM: g0245d_csb present")

u = open(UB, "r", encoding="utf-8").read()
if "g0245d_csb[0]" in u:
    print("UB: already patched (v1163), skip")
else:
    def rep(s, old, new, tag, n=1):
        c = s.count(old)
        assert c == n, (tag, c)
        return s.replace(old, new)

    # [0] cs_blob_init_validated + arg capture
    old0 = ("\terror = cs_blob_init_validated(addr, size, &tmp_blob, &cd);\n"
            "\tif (error != 0) {\n"
            "\t\tprintf(\"unable to create a validated cs_blob object: %d\\n\", error);\n")
    new0 = ("\terror = cs_blob_init_validated(addr, size, &tmp_blob, &cd);\n"
            "\t{ extern int g0245d_csb[16]; g0245d_csb[0] = error;\n"
            "\t  g0245d_csb[12] = flags; g0245d_csb[13] = (int)platform; g0245d_csb[14] = (int)size; }\n"
            "\tif (error != 0) {\n"
            "\t\tprintf(\"unable to create a validated cs_blob object: %d\\n\", error);\n")
    u = rep(u, old0, new0, "csb0")

    # [1] reconstitute 1st stage
    old1 = ("\t/* Perform 1st stage reconstitution */\n"
            "\terror = reconstitute_code_signature(&tmp_blob);\n"
            "\tif (error != 0) {\n"
            "\t\tgoto out;\n"
            "\t}\n")
    new1 = ("\t/* Perform 1st stage reconstitution */\n"
            "\terror = reconstitute_code_signature(&tmp_blob);\n"
            "\t{ extern int g0245d_csb[16]; g0245d_csb[1] = error; }\n"
            "\tif (error != 0) {\n"
            "\t\tgoto out;\n"
            "\t}\n")
    u = rep(u, old1, new1, "csb1")

    # [2] register_code_signature_monitor
    old2 = ("\terror = register_code_signature_monitor(\n"
            "\t\tvp,\n"
            "\t\t&tmp_blob,\n"
            "\t\t(vm_offset_t)tmp_blob.csb_cd - (vm_offset_t)tmp_blob.csb_mem_kaddr);\n")
    new2 = old2 + "\t{ extern int g0245d_csb[16]; g0245d_csb[2] = error; }\n"
    u = rep(u, old2, new2, "csb2")

    # [3][4][5] mac_vnode_check_signature
    old3 = ("\terror = mac_vnode_check_signature(\n"
            "\t\tvp,\n"
            "\t\t&tmp_blob,\n"
            "\t\timgp,\n"
            "\t\t&cs_flags,\n"
            "\t\t&signer_type,\n"
            "\t\tflags,\n"
            "\t\tplatform);\n")
    new3 = (old3 + "\t{ extern int g0245d_csb[16]; g0245d_csb[3] = error;\n"
            "\t  g0245d_csb[4] = (int)cs_flags; g0245d_csb[5] = (int)signer_type; }\n")
    u = rep(u, old3, new3, "csb3")

    # [6] verify_code_signature_monitor
    old6 = "\terror = verify_code_signature_monitor(&tmp_blob);\n"
    u = rep(u, old6, old6 + "\t{ extern int g0245d_csb[16]; g0245d_csb[6] = error; }\n", "csb6")

    # [7] 2nd stage reconstitute
    old7 = "\terror = reconstitute_code_signature_2nd_stage(&tmp_blob);\n"
    u = rep(u, old7, old7 + "\t{ extern int g0245d_csb[16]; g0245d_csb[7] = error; }\n", "csb7")

    # [8] multilevel hashing
    old8 = "\terror = setup_multilevel_hashing(&tmp_blob);\n"
    u = rep(u, old8, old8 + "\t{ extern int g0245d_csb[16]; g0245d_csb[8] = error; }\n", "csb8")

    # [9] auxiliary signed blobs
    old9 = "\terror = validate_auxiliary_signed_blobs(&tmp_blob);\n"
    u = rep(u, old9, old9 + "\t{ extern int g0245d_csb[16]; g0245d_csb[9] = error; }\n", "csb9")

    # [10] accelerate entitlements
    old10 = "\terror = accelerate_entitlement_queries(&tmp_blob);\n"
    u = rep(u, old10, old10 + "\t{ extern int g0245d_csb[16]; g0245d_csb[10] = error; }\n", "csb10")

    open(UB, "w", encoding="utf-8").write(u)
    print("UB: applied v1163 csb probes")

# ---- kern_descrip.c: force-ok bypass for PID1 F_ADDFILESIGS_RETURN ----
KD = T + "/bsd/kern/kern_descrip.c"
k = open(KD, "r", encoding="utf-8").read()
if "g0245d_csb[11]" in k:
    print("KD: already patched (v1163), skip")
else:
    olda = ("\t\t\t{ extern int g0245d_sig[8]; g0245d_sig[4] = error;\n"
            "\t\t\t  g0245d_sig[7] = 4; }\n"
            "\n"
            "\t\t\t/* ubc_blob_add() has consumed \"kernel_blob_addr\" if it is zeroed */\n"
            "\t\t\tif (error) {\n")
    assert k.count(olda) == 1, ("kda", k.count(olda))
    newa = ("\t\t\t{ extern int g0245d_sig[8]; g0245d_sig[4] = error;\n"
            "\t\t\t  g0245d_sig[7] = 4; }\n"
            "\n"
            "\t\t\t/* v1163 force-ok bypass: log & continue for PID1 F_ADDFILESIGS_RETURN */\n"
            "\t\t\tif (error != 0 && cmd == F_ADDFILESIGS_RETURN && p->p_pid == 1) {\n"
            "\t\t\t\textern int g0245d_csb[16];\n"
            "\t\t\t\tg0245d_csb[11] = error;\n"
            "\t\t\t\tif (kernel_blob_addr) {\n"
            "\t\t\t\t\tubc_cs_blob_deallocate(kernel_blob_addr, kernel_blob_size);\n"
            "\t\t\t\t}\n"
            "\t\t\t\terror = 0;\n"
            "\t\t\t\tblob = NULL;\n"
            "\t\t\t}\n"
            "\t\t\t/* ubc_blob_add() has consumed \"kernel_blob_addr\" if it is zeroed */\n"
            "\t\t\tif (error) {\n")
    k = k.replace(olda, newa)

    oldb = ("\t\t\toff_t end_offset = 0;\n"
            "\t\t\tif (blob) {\n"
            "\t\t\t\tend_offset = blob->csb_end_offset;\n"
            "\t\t\t}\n")
    nb = k.count(oldb)
    assert nb == 1, ("kdb", nb)
    newb = ("\t\t\toff_t end_offset = 0;\n"
            "\t\t\tif (blob) {\n"
            "\t\t\t\tend_offset = blob->csb_end_offset;\n"
            "\t\t\t}\n"
            "\t\t\t{ extern int g0245d_csb[16];\n"
            "\t\t\t  if (blob == NULL && g0245d_csb[11] != 0 &&\n"
            "\t\t\t      cmd == F_ADDFILESIGS_RETURN) {\n"
            "\t\t\t\tend_offset = 0x7ffff000LL; /* v1163: pretend whole file covered */\n"
            "\t\t\t  }\n"
            "\t\t\t}\n")
    k = k.replace(oldb, newb)
    open(KD, "w", encoding="utf-8").write(k)
    print("KD: applied v1163 force-ok bypass")
print("PATCH1163 DONE")
