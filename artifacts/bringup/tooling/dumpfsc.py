import struct
win = open("vals-v1201-win.bin","rb").read()
syms = {}
for line in open("nm1201.txt"):
    p = line.split()
    if len(p) >= 3 and p[2].startswith("_g0245d"):
        syms[p[2][1:]] = int(p[0], 16) & 0xffffffff
WINVA = 0x07b08600
def off(s):
    return syms[s] - WINVA
fb = off("g0245d_fsc"); fpb = off("g0245d_fscp"); fnn = off("g0245d_fsc_n")
print("fsc off=%d fscp off=%d fsc_n off=%d (win=%d)" % (fb, fpb, fnn, len(win)))
if 0 <= fnn < len(win)-4:
    print("fsc_n(raw)=", struct.unpack_from("<I", win, fnn)[0])
cnt = 0
for i in range(32):
    c0, c1, c2 = struct.unpack_from("<3Q", win, fb+24*i)
    pp = win[fpb+40*i:fpb+40*i+39].split(b"\0")[0] if fpb+40*i+39 <= len(win) else b"<oob>"
    if c0 or c1 or c2:
        cnt += 1
        print("  slot%02d sc=%d err=%d pid=%d path=%s" % (i, c0, c1, c2, pp.decode("latin1")[:64]))
print("nonzero slots:", cnt)
