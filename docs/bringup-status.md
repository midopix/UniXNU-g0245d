# G0245D（MSM8996）UniXNU 构建交接说明

> 目标：在格力 G0245D（MSM8996 / iPhone10,3 同代 A11 之外的高通平台）上把 XNU 跑起来。
> 本文按**官方文档顺序**（unixnu.com/building → porting/steps → porting/uefi-firmware）组织，
> 所有数值均来自本机真实执行结果，未验证的项已明确标注「待验证」。

---

## 0. 一句话现状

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

## 3. 公司机从零复现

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

> **注意**：`unixnu.lock` 由 `fetch` 生成，设备仓里要提交它（当前设备仓尚未包含，见 §5.2）。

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

| 文件 | 状态 | 说明 |
|---|---|---|
| `porting.toml` | ❌ 缺 | 发布到官方设备目录必需，按 area 记录实现状态与证据 |
| `proprietary-files.txt` | ❌ 缺 | 记录每个厂商固件文件的来源与哈希 |
| `unixnu.lock` | ❌ 缺 | `./unixnu fetch` 后提交 |
| `README.md` | ⚠️ 模板 | 要写清板级范围、构建命令、设备记录链接 |
| `.github/workflows/porting-record.yml` | ⚠️ 模板 | 官方要求 `Porting record` 检查通过 |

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

1. **`/home/myth` 下的旧 clone 不能用于推送**：历史含序列号与家目录路径，只能构建。
2. **`tar -T` 用管道会截断**：打包镜像清单要先写文件再 `tar -T list`（曾漏 4 个镜像）。
3. **Windows 侧内联 `bash -c` 会吃掉引号和 `$(date)`**：所有多步命令写成 `.sh` 脚本再 `wsl.exe -- bash <绝对路径>` 执行。
4. **`fastboot` 不能并发**：两个进程抢 USB 会把 bootloader 会话打死（`devices` 仍列序列号但 `getvar` 全超时），只能拔插或长按电源 10 秒。
5. **构建树里的驱动可能是软链接**：改驱动前先 `llvm-nm -u` 确认新符号真的进了 `.a`，否则改的是副本。
6. **`tree` 之后不要再手改 `tree/` 里的文件**：会被下一次 `tree` 覆盖，改源仓。

---

## 7. 克隆后自检清单

```bash
# 1) 三个仓的提交对得上
git -C UniXNU-g0245d rev-parse --short HEAD            # 期待 4c32e1a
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
