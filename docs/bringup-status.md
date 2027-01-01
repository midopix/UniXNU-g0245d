# G0245D（MSM8996）UniXNU 构建交接说明

> 目标：在格力 G0245D（MSM8996 / iPhone10,3 同代 A11 之外的高通平台）上把 XNU 跑起来。
> 本文按**官方文档顺序**（unixnu.com/building → porting/steps → porting/uefi-firmware）组织，
> 所有数值均来自本机真实执行结果，未验证的项已明确标注「待验证」。

---

> **2026-12-25 更新**：现在有两条线——本机是干净官方树（内核可编但没跑过），另一台机器是 v7xx→v987 补丁线，
> 已带官方 userdata 跑到 **pid1 exec**。**§8 是给另一台机器看的**：需要它上传哪些文件、v988 补丁怎么打。

---

## 0. 一句话现状（2026-12-21，本机这条线）

内核已经能完整编译 + 链接（`kernel.macho` 55,615,488 B），EFI 包已生成，**三个自有仓库全部在线**；
距离可刷写的 `boot.img` 只差 **UEFI 平台包（`uefi-g0245d`）里的板级数值和厂商 DXE 二进制**。

---

## 1. 仓库清单

按官方文档，一个移植由 **1 个上游仓 + 3 个自有仓**组成。

| 角色 | 仓库 | 当前提交 | 说明 |
|---|---|---|---|
| 上游构建器 | `UniXNU/UniXNU` | 本机 `733ec93`（官方 main，3,807★） | 提供 arch/OS profile、kits、构建脚本；**不要改** |
| 设备仓 | `midopix/UniXNU-g0245d` | `4c32e1a` | `board.toml`、defconfig、DTS、`os-profiles/`、`feeds.toml` |
| SoC 仓 | `midopix/UniXNU-msm8996-common` | `6705808` | `soc.toml`、`dts/msm8996.dtsi`、`drivers/Msm8996Platform` |
| UEFI 仓 | `midopix/uefi-g0245d` | `365f8816` | Mu-Silicium fork + `g0245dPkg`、`Msm8996Pkg`、`Configs/g0245d.toml` |

三个自有仓都带 `unixnu` GitHub topic（文档要求）。

```bash
git clone --recurse-submodules https://github.com/UniXNU/UniXNU.git     # 官方主仓（不是 fork）
git clone https://github.com/midopix/UniXNU-g0245d.git
git clone https://github.com/midopix/UniXNU-msm8996-common.git
git clone --recurse-submodules https://github.com/midopix/uefi-g0245d.git
```

> 注意区分：`Yuanchu000I/UniXNU` 是官方仓的一个 **fork**（0★、2026-12-03 后未更新），
> 不要用它当上游。文档与 `devices.toml` 里出现的 `Yuanchu000I/UniXUN-g0345d` 之类是另一台机器的参考仓，
> 只作参考，不参与我们的构建。

---

## 2. 本机已验证的结果

| 项 | 实测值 |
|---|---|
| 工具链 | `/opt/unixnu-linux`，clang 24.0.0git `58c46ba`（带 `__builtin_xnu_type_summary`） |
| feeds | `out/feeds` 704 MB（xnu / libpthread / libplatform / libdispatch / IOStorageFamily / AvailabilityVersions / corecrypto-2023 / mu_basecore） |
| IPSW 成员 | `out/ipsw/20F66` 49 MB（kernelcache.decompressed、DeviceTree.d22ap.im4p、trustcache） |
| 内核 | `kernel.macho` 55,615,488 B，md5 `2e3d58701bc9637ec8e57967320e3ed1` |
| 内核元数据 | `kernel.json` 15,996,812 B |
| EFI 包 | `UniXNU.efi` 108,544 B、`UniXNUDxe.efi` 14,336 B、`UniXNURamDiskDxe.efi` 16,896 B、`HelloPayload.efi` 19,968 B、`SampleDriver.efi` 9,216 B |
| 构建命令 | `defconfig / status / fetch / ipsw fetch / tree / build kernel / build package` 全部 `rc=0` |

---

## 3. 另一台机器从零复现

### 3.1 系统依赖（Ubuntu/Debian）

```bash
sudo apt install -y clang lld cmake ninja-build flex bison tcsh unifdef mtools device-tree-compiler \
                    python3 python3-pip pkg-config libssl-dev git curl
```

### 3.2 一次性工具链

```bash
cd UniXNU
sudo scripts/linux/setup-toolchain.py          # 装到 /opt/unixnu-linux
```

校验（必须看到 builtin 补丁生效）：

```bash
/opt/unixnu-linux/llvm/bin/clang --version     # clang version 24.0.0git
grep -r '__builtin_xnu_type_summary' scripts/linux/llvm-xnu-builtin-type.patch
```

### 3.3 配置本地路径

```bash
cp unixnu.example.toml unixnu.local.toml
```

```toml
[build]
device = "/绝对路径/UniXNU-g0245d"
jobs = 12
target = "DEBUG"
```

### 3.4 解析 + 取源 + 组装树

```bash
./unixnu defconfig g0245d_defconfig -D ../UniXNU-g0245d
./unixnu status --json | head -40          # 确认三层 profile 都解析到
./unixnu fetch                             # 704 MB，产出 unixnu.lock
./unixnu ipsw info                         # 必须显示 iPhone10,3 16.5 20F66
./unixnu ipsw fetch                        # 49 MB，从 Apple CDN
./unixnu tree
```

> **注意**：`unixnu.lock` 由 `fetch` 生成，已随仓提交（见仓库根 `unixnu.lock`）。

### 3.5 内核

```bash
./unixnu build kernel
```

关键点（这三条是踩坑后的结论，**都已在仓库里配好，不要手改脚本**）：

1. `board.toml` 的 `[kernel] archives` 一旦出现 `component:` 条目就进入显式模式，必须列全所有档案；
2. `CONFIG_XNU_CRYPTO_BOOTSTRAP="prelinked"`（源码模式会触发 `NativeAES requires the qualified original AES/crypto prelink closure`）；
3. 平台库靠 **defconfig** 里的两条接进链接（官方 "Develop a driver" 第 5 节）：

```ini
CONFIG_XNU_BUILD_ARCHIVES=y
CONFIG_XNU_EXTRA_LD_ARCHIVES="-Wl,-force_load,{tree}/build/msm8996-platform/libMsm8996Platform.a"
```

成功判据：`out/g0245d/ios-16.5-20F66/g0245d/kernel/kernel.macho` 存在且 `build rc=0`。

### 3.6 EFI 包

```bash
./unixnu build package
ls out/g0245d/ios-16.5-20F66/g0245d/package/Build/Out/AARCH64-DEBUG/
```

---

## 4. 还差什么（严格按官方顺序）

### 4.1 第一优先：UEFI 平台包（`uefi-g0245d`）

仓库已建、结构已就位，`g0245d.dsc / g0245d.fdf / Include/DXE.inc` 里已经追加了文档要求
"Required integration" 的 6 个模块（`UniXNU.inf`、`UniXNUDxe.inf`、`UniXNURamDiskDxe.inf`、
`DarwinBoot.inf`、`DiskIoDxe.inf`、`Fat.inf`）和 `HobLib` / `FdtLib` 映射。

**现在还编不过**，按阻塞顺序：

| # | 待办 | 具体做法 |
|---|---|---|
| 1 | 厂商 DXE 二进制 | `Include/DXE.inc` 引用 `Binaries/g0245d/QcomPkg/Drivers/{SmemDxe,ULogDxe,TzDxe,ChipInfoDxe,NpaDxe,CmdDbDxe,RpmhDxe,PdcDxe,...}.inf`。必须从**本机原厂固件**里取，走设备仓 `proprietary-files.txt` + `.cache/firmware` 流程，不能用别的机型 |
| 2 | `MemoryMapLib` | 目前还是 MSM8998 的内存图，要换成 G0245D 的：DDR 基址、reserved（SMEM/ADSP/NSS/TZ）、UEFI 区，并与 `[bootimg.dtb_node]` 的保留区一致 |
| 3 | `Resources/Configs/g0245d.toml` | `uefi_fd.base=0x8FC00000`、`size=0x300000` 是**占位值**，必须用 `aboot` 实际留空的地址区间校准，并同步到 BootShim 编译参数 |
| 4 | 平台外设 | UART 基址/时钟、GIC distributor、SDCC/UFS 控制器、MDSS+面板（1080×2160）、GPIO/触摸、PMI8994 电源与 PON 复位 |
| 5 | ACPI 表 | 继承来的 8998 表里只有 `GTDT/MADT/SPCR/DBG2/FACP` 有意义，其余可先删 |
| 6 | `DeviceBuild.py` | 里面还是旧机型名与分辨率（1080×2280），要改 1080×2160 |

完成后的验证顺序：

```bash
./unixnu build firmware --uefi ../uefi-g0245d    # 产出 FD，路径由 [firmware] fd 决定
./unixnu build payload
./unixnu bootimg --uefi ../uefi-g0245d           # 产出 boot.img + boot/boot.json
```

`boot/boot.json` 里必须满足：`ramdisk_bytes != 0`、firmware/DTB/ramdisk 三个路径与预期一致。

### 4.2 设备仓待补（文档 "Complete the repository" 要求）

| 文件 | 状态（2027-01-01） | 说明 |
|---|---|---|
| `porting.toml` | ✅ 真实记录 | 13 个 area 全量重写；firmware/cpu/memory/storage/packaging/diagnostics 为 device-verified，configuration/display 为 implemented，其余 planned |
| `proprietary-files.txt` | ✅ 哈希表 | 原厂 QFIL 包 43 项：sha256 / size / kind / 文件名（`scripts/extract-files.py` 生成） |
| `unixnu.lock` | ✅ 已提交 | `./unixnu fetch` 产物，8 个源（含 xnu `c54f35ca`） |
| `README.md` | ✅ 已改 | 板级范围、构建命令、状态、CI 徽标与链接 |
| `.github/workflows/porting-record.yml` | ✅ 本地化 | 上游目录缺 `Msm8996Platform`：改跑同一个官方校验器 + `ci/` 钉住的目录（`scripts/check-repository.py`，见 `ci/README.md`）；`package.yml` 模板副本已删（UEFI 线能编后再回来） |

> 上游 `UniXNU/UniXNU` 的 `components.toml` 注册 `Msm8996Platform` 之后，可切回官方
> reusable workflow（`uses: UniXNU/UniXNU/.github/workflows/porting-record.yml@main`）。

### 4.3 然后才是刷机与验证

1. `fastboot flash boot boot.img`（**同一时刻只允许一个 fastboot 进程**）；
2. 串口 115200 抓 `DarwinBoot` 日志，或用固件侧 Advanced Logger + QR 输出；
3. 按文档 `porting/bring-up` 逐步推进：PEI → DXE → UniXNU 菜单 → DarwinBoot 交棒 → XNU 早期启动；
4. 卡在 loader handoff 时按官方 "green bar" 诊断流程走。

---

## 5. 关键参数（照抄用）

| 参数 | 值 | 出处 |
|---|---|---|
| OS profile | `ios-16.5-20F66` | 设备仓 `os-profiles/` |
| IPSW URL | `https://updates.cdn-apple.com/2023SpringFCS/fullrestores/032-85130/6AB0D10A-8AF9-4F6C-8CF5-A1B315CABE88/iPhone10,3,iPhone10,6_16.5_20F66_Restore.ipsw` | profile `[ipsw]` |
| xnu | `8796.121.2` @ `c54f35ca767986246321eb901baf8f5ff7923f6a` | profile `[os]` |
| kernelcache sha256 | `e6fa75598f47b5a9460a60913e2ac8e4cd6cd60eb475bb31da65b68ffbcfdad5` | profile `[kernel.prelink]` |
| prelink slide | `-0x1000000` | 同上 |
| chip_id / board_id | `32789` / `6` | profile `[ipsw]` |
| 页大小 | 4096 | `board.toml` |
| 内核链接地址 | `0xfffffff007004000`（PLK 段 `0xfffffff004004000`） | 构建脚本 make 参数 |
| boot args | `-v serial=3 console=ttyHSL0,115200,n8` | `board.toml [payload]` |
| payload 卷 | `G0245D`，192 MiB | `board.toml [payload]` |

---

## 6. 踩过的坑（直接跳过）

1. **`$HOME` 下的旧 clone 不能用于推送**：历史含序列号与家目录路径，只能构建。
2. **`tar -T` 用管道会截断**：打包镜像清单要先写文件再 `tar -T list`（曾漏 4 个镜像）。
3. **Windows 侧内联 `bash -c` 会吃掉引号和 `$(date)`**：所有多步命令写成 `.sh` 脚本再 `wsl.exe -- bash <绝对路径>` 执行。
4. **`fastboot` 不能并发**：两个进程抢 USB 会把 bootloader 会话打死（`devices` 仍列序列号但 `getvar` 全超时），只能拔插或长按电源 10 秒。
5. **构建树里的驱动可能是软链接**：改驱动前先 `llvm-nm -u` 确认新符号真的进了 `.a`，否则改的是副本。
6. **`tree` 之后不要再手改 `tree/` 里的文件**：会被下一次 `tree` 覆盖，改源仓。

---

## 7. 克隆后自检清单

```bash
# 1) 三个仓的提交对得上
git -C UniXNU-g0245d rev-parse --short HEAD            # 期待 add8bfe（2027-01-01）
git -C UniXNU-msm8996-common rev-parse --short HEAD    # 期待 6705808
git -C uefi-g0245d rev-parse --short HEAD              # 期待 365f881

# 2) profile 链完整
./unixnu defconfig g0245d_defconfig -D ../UniXNU-g0245d
./unixnu status | grep -E 'arch|soc|os|device'

# 3) 平台库能编出来
./unixnu tree && ls -l out/g0245d/ios-16.5-20F66/g0245d/tree/build/msm8996-platform/libMsm8996Platform.a

# 4) 内核能复现同一个 md5
./unixnu build kernel && md5sum out/g0245d/ios-16.5-20F66/g0245d/kernel/kernel.macho
# 本机结果：2e3d58701bc9637ec8e57967320e3ed1
```

> 第 4 步的 md5 若不同属正常（不同 clang patch 版本 / 不同 `jobs`），只要 `rc=0` 且产物存在即算通过。

---

## 8. 2026-12-25 接续：v987 线的位置，以及另一台机器需要上传的东西

### 8.1 现在有两条线，分在不同机器

| | 本机（写这份文档的这台） | 另一台机器 |
|---|---|---|
| 树 | `~/build/UniXNU`（12-21 按官方文档从零重建的干净树） | `$HOME/g0245d-clean/UniXNU-runtime/`（v7xx → v987 补丁线） |
| 状态 | `build kernel` rc=0，`kernel.macho` md5 `2e3d58701bc9637ec8e57967320e3ed1`；**没有** `g0245d_rootdiag`/`g0245d_pin_text`，**没有** `NativeUfs8996` | v987 + 官方 userdata 已跑到 pid1 exec（`W st102 n2 u12248`；abort 落在 `__bcopyout+0x38` / `_load_init_program_at_path+0xa8`） |

**本机缺的就是另一台机器上那棵树。** `$HOME/g0245d-clean` 在本机不存在（12-21 清理时删掉了）；
D 盘备份里最新的东西只到 v981 时代，不含 v987 补丁栈：

| 位置 | 内容 | 时间 |
|---|---|---|
| `D:\G0245D-backup-20261221\` | 9 个仓镜像 + 122 个旧 boot.img（最高 v981） | 12-21 |
| `D:\G0245D\tree-archive\retired-buildtrees-2026-12-02.tar.gz` | 1.7G 退役构建树 | 12-02 |
| `D:\G0245D-repo-stage\` | 早期设备仓草稿（5.8M） | 12 月初 |
| `D:\G0245D\auto-flash\auto-pipeline.log` | 12-20 之后 D 盘没有新文件 | 12-20 |

本机 `IM/.tmp` 里还留着旧线的 `patch_v796.py … patch_v876.py`，能参考格式，但不含 v9xx。

### 8.2 本机已经做好的（就等上传）

- **`patch_v988.sh`**（在云盘 `G0245D/v988/`，也在本目录）：回答「根是 apfs 还是 mockfs」
  - `bsd/vfs/vfs_subr.c`：新增 `g0245d_rootfs_name[16]`；`vfs_mountroot()` 成功分支记 `vfsp->vfc_name`
  - `iokit/bsddev/IOKitBSDInit.cpp`：`g0245d_rootdiag()` 在 pin 2 之后加 pin 3 → `F %.8s`
  - `vfs_subr.c` 这半**已在本机官方树编译验证**：`unixnu kernel` rc=0，`kernel.macho` md5 `2bd1a210436b127c4cb16cbf4c359a94`
  - `IOKitBSDInit.cpp` 这半没在海跑过的树上编过，需要另一台机器那棵树

### 8.3 请另一台机器传到云盘 `G0245D/v987-tree/` 的东西

> 只要「树 + 脚本 + 配置」，**不要** IPSW / feeds / 大镜像（这些两边都能重建）。

| # | 要什么 | 为什么 |
|---|---|---|
| 1 | `tree` 的全部源码/脚本（排除 `.cache`、`build`） | 里面是 `drivers/NativeUfs8996/`（SHNGROOT 窗口逻辑）、`kits/`、`package/`、`patches/`、`scripts/`、`components.toml` |
| 2 | `.cache/xnu-work` 里被改过的文件及清单 | v7xx→v987 整条 xnu 补丁（`g0245d_rootdiag`、`g0245d_pin_text`、`g0245d_trace`、mockfs 相关） |
| 3 | 这一轮的 `patch_v9*.sh`（v980–v987 那段） | 知道每版改了什么，方便回退 / 复核 |
| 4 | `build987.sh` / `pack987.sh` / `verify_v987.sh` | 打包流程（含 7882 B 原厂尾怎么接到 `full-sig.img` 上） |
| 5 | 配置快照：`.config`、`tree/components.toml`、`unixnu.lock`、`board.toml`、`local.toml` | 另一台机器的 `.config`/`board.toml` 与 GitHub 上设备仓已不一致（如 `[kernel].archives` 是否带 mockfs） |
| 6 | 7882 B 原厂尾文件（若不在脚本引用的路径里） | `boot.img → full-sig.img` 需要 |
| 7 | `/opt/unixnu-linux/llvm/bin/clang --version` 输出 | 对齐工具链 |

### 8.4 一条命令把 1–5 打包（另一台机器执行）

```sh
TREE=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d
cd "$TREE" || exit 1

# 1) tree 源码/脚本（不含 .cache、build）
tar czf /tmp/g0245d-tree-src.tgz --exclude=.cache --exclude=build -C tree .

# 2) xnu-work 里改过的文件
if git -C tree/.cache/xnu-work rev-parse --git-dir >/dev/null 2>&1; then
  git -C tree/.cache/xnu-work status --porcelain=v1 > /tmp/g0245d-xnu-changed.txt
  (cd tree/.cache/xnu-work && git status --porcelain=v1 | awk '{print $2}' \
      | tar czf /tmp/g0245d-xnu-changed.tgz -T -)
else
  find tree/.cache/xnu-work -newer tree/.cache/xnu-work/Makefile -type f \
      \( -name '*.c' -o -name '*.cpp' -o -name '*.h' -o -name '*.s' -o -name '*.S' \) \
      > /tmp/g0245d-xnu-changed.txt
  tar czf /tmp/g0245d-xnu-changed.tgz -C tree/.cache/xnu-work -T /tmp/g0245d-xnu-changed.txt
fi

# 3) 配置快照
cp .config            /tmp/g0245d-dot-config
cp tree/components.toml /tmp/g0245d-components.toml
cp $HOME/unixnu/*.toml /tmp/ 2>/dev/null || true

ls -lh /tmp/g0245d-*.tgz /tmp/g0245d-*.txt /tmp/g0245d-* 2>/dev/null
```

把 `g0245d-tree-src.tgz`、`g0245d-xnu-changed.tgz`、`g0245d-xnu-changed.txt`、配置快照，
以及 `g0245d-wsl-scripts.tgz`（`tar czf g0245d-wsl-scripts.tgz -C <IM>/.tmp wsl`）一起传到云盘 `G0245D/v987-tree/`。

> 注意：`git status --porcelain` 只列已跟踪文件的改动，**未跟踪的新文件**要单独看
> `git status --short | grep '^??'`；若是后者请一并打进包。

### 8.5 拿到之后本机怎么继续

1. 解包覆盖本机 `~/build/UniXNU/out/g0245d/ios-16.5-20F66/g0245d/tree`，`xnu-work` 解包到 `tree/.cache/xnu-work`；
2. `bash patch_v988.sh <tree>`（vfs 那半已验证，IOKitBSDInit 那半靠 pin 锚点，缺失会直接报错停下）；
3. `./unixnu kernel --skip-setup -j 12 --kernelcache out/ipsw/20F66/kernelcache.decompressed`；
4. 按 `pack987.sh` 的步骤出 `kernel.macho` → `boot.img` → `full-sig.img`，传回云盘 `G0245D/v988/`。
---

## 9. 2027-01-01 接续：v988 → v1202，现在的状态

> 本节接着 §8。§8 里「另一台机器」那条线（v987 起 → 现在 v1202）是本轮工作的主线。
> 逐版的探针/改树脚本按版本收在 `artifacts/bringup/vNNNN/`，合并态内核 diff 在
> `artifacts/bringup/kernel-state/`，完整交接见 `docs/handoff-2027-01-01.md`。

### 9.1 这条线走到了哪里

| 阶段 | 结果 |
|---|---|
| 根文件系统 / pid 1 | rootfs 挂上，launchd 起来，进入 launchd boot-tasks |
| fsck | **通过**（v1195 起） |
| 现在卡在 | `mount-phase-1`（`/sbin/mount -P 1`，pid 3）→ `exit(77)` |

`exit(77)` = `EX_NOPERM`。v1199 的失败 syscall 环（`unix_syscall` 返回路径 +
`pid>=3 && errno!=ENOENT` 过滤）抓到末条：`sc=167 mount(type="bindfs") errno=1 EPERM`。
源码在 `bsd/miscfs/bindfs/bind_vfsops.c:146`：

```c
if (!native_bindfs_boot_mount && !IOCurrentTaskHasEntitlement("com.apple.private.bindfs-allow"))
    return EPERM;
```

`/sbin/mount` 里确实带这个 entitlement 名。内核侧 `IOTaskHasEntitlement()`
（`iokit/bsddev/IOKitBSDInit.cpp`）走 `amfi->OSEntitlements.queryEntitlementBooleanWithProc()`，
`amfi == NULL` 时返回 false。v1200 在 `amfi == NULL` 分支放行并记名 → 读数不变；
v1201 滚动环 + 按 nm 偏移直读槽位，证实 `amfi != NULL`、失败在查询本身。
**v1202**（已入树，未编译）把放行挪到「AMFI 查询失败」分支，并把读数数组挪进 64KB 窗口。

这一段的核心修复链：v1193 锁定共享页污染真凶 `g0245d_force_write`（`sleh.c` 对已驻留页
原地加写权限、不 COW）→ v1194 该路径改交 `vm_fault` 真 COW → v1195 推广到全部用户写缺页
并加同页熔断，**fsck 通过**，崩溃点前移到 `mount-phase-1`。

### 9.2 两条硬规则（后面都会再用到）

1. **读数窗口只有 64KB**（EDL 基址 `WINVA=0x07b08600`）：新探针数组必须定义在
   `arm_init.c` 窗口前部（`g0245d_ga_*` 附近），符号偏移 < 65536；v1200/v1201 读到
   `fsc_n=0` 是假象——`g0245d_fsc_n` 落在偏移 65744（窗外），数据靠 `dumpfsc.py`
   按 nm 偏移直读槽位救回。`allNNNN.sh` 的 `OUT_OF_WINDOW` 校验比真实窗口宽，别只信它。
2. **什么不进公开仓**：见 `docs/PUBLISHING.md`。boot 镜像、EDL 原始 dump、运行日志、
   每版解析 `p*.txt`、`nm*.txt`、截屏都留在云盘；仓里只收可复现的源码/脚本/文档。

### 9.3 下一步

1. 编译 v1202：补丁已在树里，**不要再跑 `patch1202.py`**（锚点已消耗）；
   构建脚本用不内嵌 patch 的 `all1202b.sh` 那一版；
2. deploy（Windows git-bash）→ 把 deploy 的 md5 写进 `EXPECT=` → `flash-guard` 唯一实例 →
   人手进 fastboot → 约 12 分钟后 `watch` 自动读数 → `parse1202.py`；
3. 期望：`ent` 环出现 `com.apple.private.bindfs-allow`，`mount-phase-1` 通过，
   读数后移到 `mount-phase-2` 或更后。

> 本轮（v1048–v1202）的逐版解读、读数、镜像不随仓发布，在云盘 `G0245D/` 下。

### 9.4 2027-01-01 仓整理（顺带）

- `porting.toml` 从上游 example 模板换成真实记录（13 area，状态取自 v1202 实测）；
- 设备文档 CI 此前 6 个提交全红（模板记录的 `device.name = "example"` 对不上 `board.toml`）。
  现改跑 `scripts/check-repository.py`：同一个官方校验器 + `ci/fork/components.toml` 加一条
  `Msm8996Platform`，`ci/pins.toml` 钉 SHA-256（上游 schema commit `1d7dcc7b`）；
- 补进仓：`LICENSE`（BSD-2-Clause-Patent）、`.gitattributes`、`proprietary-files.txt`（真实哈希表）、
  `scripts/extract-files.py`、`scripts/extract-qfil.sh`、`scripts/check-repository.py`、`ci/`；
- 删除模板残留：`.github/workflows/package.yml`（`REPLACE/uefi-example` 占位，OS 选项里没有 ios-16.5）、
  `configs/example_4k_defconfig`。
