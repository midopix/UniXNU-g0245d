# 公开仓约定（发布清洁化）

> 本仓是**纯源码**发布仓。设备序列号、个人路径、主机名、任何凭据、Apple/OEM 二进制
> 一律不进仓。

## 一、脱敏规则

| 信息 | 仓内形态 |
|---|---|
| 设备序列号 | `$G0245D_SERIAL` / `<SERIAL>` 占位符 |
| 家目录（构建机） | `$HOME` |
| Windows 侧路径 | `<win-home>`、`<session>`，或仓库相对定位 |
| chip-id | `$G0245D_CHIP_ID` / `<CHIP-ID>` |

`scripts/desensitize.py` 按模式改写（不含任何真实敏感值，幂等，可反复跑）：

```sh
python3 scripts/desensitize.py <目录>
```

## 二、仓内不含什么（红线）

- **Apple 固件二进制**：kernelcache / IPSW / 系统卷 —— 受版权保护，仅本地保留。
- **OEM 固件镜像**：QFIL 的 aboot / tz / modem 等 —— `proprietary-files.txt` 只记
  哈希和路径清单，实体由使用者从官方渠道自取并校验。
- **运行材料的原始观察**：boot 镜像（`vNNNN-boot.img`）、EDL 读数原始 dump（`vals-*.bin`）、
  刷机/守望日志、每版解析输出 `p*.txt`、`nm*.txt` 符号表、截屏 —— 这些放云盘，不进仓。
- 个人绝对路径、设备序列号、主机名、设备种子、任何 token/凭据。

## 三、发布前自检

每次提交前跑（退出码非 0 即禁止发布）：

```sh
python3 scripts/linux/check-public-safety.py
```

它检查五类问题：设备序列号（`S` + 12 位数字）、个人绝对路径（`/home/<user>/`）、
WSL 挂载的 Windows 用户目录（`/mnt/<drive>/Users/<user>/`）、16 位数字 chip-id、
以及 >2MB 的非文本文件（防固件误入）。占位写法（`<user>`、`...`）和全同数字串
（日志里的 `0000000000000000`）不算命中。

> 注意这个闸门**不查** Windows 风格路径（`C:/Users/<name>/...`）和裸用户名；
> 这两类在发布前要人工/额外 grep 一遍。

## 四、记录校验（CI / 本地）

```sh
python3 scripts/check-repository.py            # porting.toml + pins
python3 scripts/check-repository.py --base REV # 另查：改动的非文档文件都有归属 area 且 findings/evidence 已更新
```

`ci/upstream/` 是上游 `UniXNU/UniXNU` 官方校验器与 `components.toml` 的钉住副本（schema commit
见 `ci/pins.toml`）；`ci/fork/components.toml` 在其上只加 `Msm8996Platform` 一条（SoC feed 提供、
上游目录未注册）。新增目录或改 `porting.toml` 覆盖范围时，把对应通配加进某个 area 的 `paths`，
并在 `ci/pins.toml` 同步哈希。
