# -*- coding: utf-8 -*-
# v1155: (a) open ring 12->20 entries and also record fcntl(92/406),
#        pread(153/414), mmap(197) issued by PID1 (entry-only, no string copyin);
#        (b) probes in kern_descrip.c F_ADDSIGS/F_ADDFILESIGS* case:
#        sig[0]=count sig[1]=cmd sig[2]=fs_blob_size sig[3]=blob_hit
#        sig[4]=ubc_cs_blob_add error sig[5]=copyout error sig[6]=end_offset>>12
#        sig[7]=stage (1 enter,2 copyin,3 blob_get,4 add,5 endoff)
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
SC = T + "/bsd/dev/arm/systemcalls.c"
KD = T + "/bsd/kern/kern_descrip.c"

# ---- arm_init.c: widen ring, add sig array
s = open(ARM, "r", encoding="utf-8").read()
s = s.replace("unsigned int g0245d_op_code[12];", "unsigned int g0245d_op_code[20];")
s = s.replace("unsigned int g0245d_op_dir[12];", "unsigned int g0245d_op_dir[20];")
s = s.replace("char g0245d_op_path[12][64];", "char g0245d_op_path[20][64];")
if "g0245d_sig" not in s:
    anc = "int g0245d_sr[8]; /* v1154: shared-region syscall probe */"
    assert s.count(anc) == 1
    s = s.replace(anc, anc + "\nint g0245d_sig[8]; /* v1155: F_ADDFILESIGS probe */")
open(ARM, "w", encoding="utf-8").write(s)
print("arm ok")

# ---- systemcalls.c: widen ring refs + new codes
c = open(SC, "r", encoding="utf-8").read()
c = c.replace("\textern unsigned int g0245d_op_code[12];\n\textern unsigned int g0245d_op_dir[12];\n\textern char g0245d_op_path[12][64];",
              "\textern unsigned int g0245d_op_code[20];\n\textern unsigned int g0245d_op_dir[20];\n\textern char g0245d_op_path[20][64];")
c = c.replace("\tunsigned int idx = g0245d_op_n % 12u;", "\tunsigned int idx = g0245d_op_n % 20u;")
old = "\tupath = isat ? (user_addr_t)a1 : (user_addr_t)a0;\n\tg0245d_op_code[idx] = code;\n\tg0245d_op_dir[idx] = isat ? (unsigned int)a0 : 0xffffffffu;\n\tg0245d_op_path[idx][0] = 0;\n\tif (upath != 0) {"
new = ("\tint haspath = (code == 5u || code == 277u || code == 398u || code == 463u || code == 464u);\n"
       "\tupath = isat ? (user_addr_t)a1 : (user_addr_t)a0;\n"
       "\tif (!haspath) upath = 0;\n"
       "\tg0245d_op_code[idx] = code;\n"
       "\tg0245d_op_dir[idx] = isat ? (unsigned int)a0 : 0xffffffffu;\n"
       "\tg0245d_op_path[idx][0] = 0;\n"
       "\tif (upath != 0) {")
assert c.count(old) == 1, ("sc old", c.count(old))
c = c.replace(old, new)
oldh = ("\tif (proc->p_pid <= 1 && (code == 5u || code == 277u || code == 398u ||\n"
        "\t    code == 463u || code == 464u)) {")
newh = ("\tif (proc->p_pid <= 1 && (code == 5u || code == 277u || code == 398u ||\n"
        "\t    code == 463u || code == 464u || code == 92u || code == 406u ||\n"
        "\t    code == 153u || code == 414u || code == 197u)) {")
assert c.count(oldh) == 1, ("sc oldh", c.count(oldh))
c = c.replace(oldh, newh)
open(SC, "w", encoding="utf-8").write(c)
print("sc ok")

# ---- kern_descrip.c probes
k = open(KD, "r", encoding="utf-8").read()
if "g0245d_sig" not in k:
    a1 = "\tcase F_ADDFILESIGS_INFO:\n\t{\n\t\tstruct cs_blob *blob = NULL;"
    assert k.count(a1) == 1, ("k1", k.count(a1))
    k = k.replace(a1, a1 + "\n\t\t{ extern int g0245d_sig[8]; g0245d_sig[0]++;\n\t\t  g0245d_sig[1] = (int)cmd; g0245d_sig[7] = 1; }")
    a2 = "\t\tif (IS_64BIT_PROCESS(p)) {\n\t\t\terror = copyin(argp, &fs, sizeof_fs);"
    assert k.count(a2) == 1, ("k2", k.count(a2))
    k = k.replace(a2, a2 + "\n\t\t\t{ extern int g0245d_sig[8]; g0245d_sig[2] = (int)fs.fs_blob_size;\n\t\t\t  g0245d_sig[7] = 2; }")
    a3 = "\t\tblob = ubc_cs_blob_get(vp, CPU_TYPE_ANY, CPU_SUBTYPE_ANY, fs.fs_file_start);"
    assert k.count(a3) == 1, ("k3", k.count(a3))
    k = k.replace(a3, a3 + "\n\t\t{ extern int g0245d_sig[8]; g0245d_sig[3] = (blob != NULL);\n\t\t  g0245d_sig[7] = 3; }")
    a4 = "\t\t\t    NULL,\n\t\t\t    blob_add_flags,\n\t\t\t    &blob);"
    assert k.count(a4) == 1, ("k4", k.count(a4))
    k = k.replace(a4, a4 + "\n\t\t\t{ extern int g0245d_sig[8]; g0245d_sig[4] = error;\n\t\t\t  g0245d_sig[7] = 4; }")
    a5 = "\t\t\terror = copyout(&end_offset, argp, sizeof(end_offset));"
    assert k.count(a5) == 1, ("k5", k.count(a5))
    k = k.replace(a5, a5 + "\n\t\t\t{ extern int g0245d_sig[8]; g0245d_sig[5] = error;\n\t\t\t  g0245d_sig[6] = (int)(end_offset >> 12); g0245d_sig[7] = 5; }")
    open(KD, "w", encoding="utf-8").write(k)
    print("kd ok")
print("PATCH1155 DONE")
