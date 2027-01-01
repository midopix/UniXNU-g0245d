# -*- coding: utf-8 -*-
# v1088: md0 root cause hunt.  Count every IOBlockStorageDevice virtual call
# the prelinked IOStorageFamily kext makes on our three NativeUfsBlock
# providers (bsdiag[16], window-visible) and stamp the ring, so we can see
# exactly where IOBlockStorageDriver::start (open->handleStart->
# reportRemovability->checkForMedia->reportMediaState->reportBlockSize->
# reportMaxValidBlock->reportWriteProtection->acceptNewMedia) stops.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
DRV = "$HOME/g0245d-local/drivers/NativeUfs8996/NativeUfs8996.cpp"

def patch(path, subs, marker):
    src = open(path, "r", encoding="utf-8").read()
    if marker in src:
        print("SKIP", path)
        return
    for tag, old, new in subs:
        c = src.count(old)
        assert c == 1, "anchor %s count=%d" % (tag, c)
        src = src.replace(old, new)
    open(path, "w", encoding="utf-8").write(src)
    print("patched", path)

patch(ARM, [
    ("bsdiagdef",
     '''char         g0245d_diag[8][80];    /* v1087: rootdiag text slots, 900E-readable */
''',
     '''char         g0245d_diag[8][80];    /* v1087: rootdiag text slots, 900E-readable */
unsigned int g0245d_bsdiag[16];     /* v1088: NativeUfsBlock kext-call counters */
'''),
], "g0245d_bsdiag")

patch(DRV, [
    ("extern",
     '''extern "C" void g0245d_trace_u(const char *label, unsigned int value);
''',
     '''extern "C" void g0245d_trace_u(const char *label, unsigned int value);
extern "C" unsigned int g0245d_bsdiag[16];   /* v1088: kext call counters */
'''),
    ("handleOpen",
     '''    (void)nm;
  }
  bool start(IOService *provider) override;
''',
     '''    (void)nm;
  }
  bool handleOpen(IOService *client, IOOptionBits options, void *arg) override {
    g0245d_bsdiag[0]++;
    if (g0245d_bsdiag[0] <= 8u) { g0245d_trace("v1088 U0 open"); }
    return IOBlockStorageDevice::handleOpen(client, options, arg);
  }
  bool start(IOService *provider) override;
'''),
    ("vendor",
     '''  char *getVendorString() override { return const_cast<char *>("UniXNU"); }
''',
     '''  char *getVendorString() override { g0245d_bsdiag[13]++; return const_cast<char *>("UniXNU"); }
'''),
    ("product",
     '''  char *getProductString() override { return const_cast<char *>(fWindow ? "SHNGROOT APFS window" : "UFS LUN 0 rw"); }
''',
     '''  char *getProductString() override { g0245d_bsdiag[14]++; return const_cast<char *>(fWindow ? "SHNGROOT APFS window" : "UFS LUN 0 rw"); }
'''),
    ("reports",
     '''  IOReturn reportBlockSize(UInt64 *value) override { *value = fWindow ? 512 : 4096; return kIOReturnSuccess; }
  IOReturn reportEjectability(bool *value) override { *value = false; return kIOReturnSuccess; }
  IOReturn reportMaxValidBlock(UInt64 *value) override {
    if (fWindow ? (!fSectors) : (!fBlocks)) { return kIOReturnNotReady; }
    *value = (fWindow ? fSectors : fBlocks) - 1u;
    return kIOReturnSuccess;
  }
  IOReturn reportMediaState(bool *present, bool *changed) override {
    *present = fOnline;
    if (changed) { *changed = false; }
    return kIOReturnSuccess;
  }
  IOReturn reportRemovability(bool *value) override { *value = false; return kIOReturnSuccess; }
  IOReturn reportWriteProtection(bool *value) override { *value = false; return kIOReturnSuccess; }
''',
     '''  IOReturn reportBlockSize(UInt64 *value) override {
    *value = fWindow ? 512 : 4096;
    g0245d_bsdiag[5]++;
    if (g0245d_bsdiag[5] <= 8u) { g0245d_trace("v1088 U5 bsize"); }
    return kIOReturnSuccess;
  }
  IOReturn reportEjectability(bool *value) override {
    *value = false; g0245d_bsdiag[2]++;
    return kIOReturnSuccess;
  }
  IOReturn reportMaxValidBlock(UInt64 *value) override {
    g0245d_bsdiag[6]++;
    if (g0245d_bsdiag[6] <= 8u) { g0245d_trace("v1088 U6 maxblk"); }
    if (fWindow ? (!fSectors) : (!fBlocks)) { g0245d_bsdiag[7] = 1u;
      if (g0245d_bsdiag[6] <= 8u) { g0245d_trace("v1088 U6 maxNR"); }
      return kIOReturnNotReady; }
    *value = (fWindow ? fSectors : fBlocks) - 1u;
    g0245d_bsdiag[7] = 0u;
    g0245d_bsdiag[8] = (unsigned int)(*value & 0xFFFFFFFFu);
    return kIOReturnSuccess;
  }
  IOReturn reportMediaState(bool *present, bool *changed) override {
    *present = fOnline;
    g0245d_bsdiag[3]++;
    g0245d_bsdiag[4] = fOnline ? 1u : 0u;
    if (g0245d_bsdiag[3] <= 8u) { g0245d_trace(fOnline ? "v1088 U3 mstate1" : "v1088 U3 mstate0"); }
    if (changed) { *changed = false; }
    return kIOReturnSuccess;
  }
  IOReturn reportRemovability(bool *value) override {
    *value = false; g0245d_bsdiag[1]++;
    if (g0245d_bsdiag[1] <= 8u) { g0245d_trace("v1088 U1 remov"); }
    return kIOReturnSuccess;
  }
  IOReturn reportWriteProtection(bool *value) override {
    *value = false; g0245d_bsdiag[9]++;
    if (g0245d_bsdiag[9] <= 8u) { g0245d_trace("v1088 U8 wp"); }
    return kIOReturnSuccess;
  }
'''),
    ("sync",
     '''  IOReturn doSynchronizeCache() override {
    return fOnline ? kIOReturnSuccess : kIOReturnNotReady;
  }
''',
     '''  IOReturn doSynchronizeCache() override {
    g0245d_bsdiag[12]++;
    return fOnline ? kIOReturnSuccess : kIOReturnNotReady;
  }
'''),
    ("wcache",
     '''  IOReturn getWriteCacheState(bool *value) override { *value = false; return kIOReturnSuccess; }
''',
     '''  IOReturn getWriteCacheState(bool *value) override { *value = false; g0245d_bsdiag[10]++; return kIOReturnSuccess; }
'''),
    ("start",
     '''bool NativeUfsBlock::start(IOService *provider)
{
  g0245d_ud_pv[6] = 0x51520006u; /* v1074: block start entered */
''',
     '''bool NativeUfsBlock::start(IOService *provider)
{
  g0245d_ud_pv[6] = 0x51520006u; /* v1074: block start entered */
  g0245d_bsdiag[15]++;
  if (g0245d_bsdiag[15] <= 8u) { g0245d_trace("v1088 UC start"); }
'''),
    ("awr",
     '''IOReturn NativeUfsBlock::doAsyncReadWrite(IOMemoryDescriptor *buffer, UInt64 block,
                                          UInt64 count, IOStorageAttributes *,
                                          IOStorageCompletion *completion)
{
  uint64_t done = 0;
''',
     '''IOReturn NativeUfsBlock::doAsyncReadWrite(IOMemoryDescriptor *buffer, UInt64 block,
                                          UInt64 count, IOStorageAttributes *,
                                          IOStorageCompletion *completion)
{
  g0245d_bsdiag[11]++;
  if (g0245d_bsdiag[11] <= 6u) { g0245d_trace("v1088 U9 awr"); }
  uint64_t done = 0;
'''),
], "g0245d_bsdiag")

print("PATCH1088 DONE")
