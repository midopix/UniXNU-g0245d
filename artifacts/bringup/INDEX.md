# bring-up 探针线（v1048–v1202）

这份目录保存的是 2026-12-26 → 2027-01-01 这一段的**每个版本的内核探针/改树脚本**，
和 `docs/bringup/HANDOFF-2027-01-01.md` 配套看。和 `artifacts/panel/` 一样，这里的
东西只有和文字材料放在一起才有用，所以随仓发布。

## 目录

| 路径 | 内容 |
|---|---|
| `vNNNN/patchNNNN*.py` | 该版对 XNU 树做的全部改动（探针、行为补丁、回退），幂等性看脚本里的 `assert count==1` |
| `forensics/` | 结局期（v1199–v1202）的取证脚本：bindfs 门（`peek_bf*`）、AMFI 头/接口（`peek_amfi*`、`peek_amfih`）、`/sbin/mount` 字符串（`peek_mstr`）、syscall 表与 `unix_syscall`（`peek_sc7/8`）、`libc` 表（`peek_libc*`）、日志与启动序（`peek_log*`）、`peek_se*`、`peek_ai*` |
| `tooling/` | 一条完整读写链样例（v1201/v1202）：`all1202b.sh`（编译 + 64KB 窗口校验）、`deploy1201.sh`、`flash-guard-1201.sh`、`watch1201.sh`、`read1201.ps1`、`parse1201.py`、`parse1200.py`、`dumpfsc.py`（按 nm 偏移直读槽位）、`pnp900e.ps1`（900E 枚举）、`flash-guard-stock.sh`（恢复原厂） |
| `kernel-state/` | `xnu-work-tracked-v1202.patch`（相对基树 `aca3beaa` 的合并 diff，154 文件）+ `xnu-untracked-v1202.list` |

**覆盖**：v1048–v1202 共 152 版（v1071–v1073 没有 patch 脚本）。带变体的版本：
`v1121`(b)、`v1170`(fix)、`v1187`(b)、`v1188`(b/c/d)、`v1190`(b)、`v1197`(b)、`v1200`(b)。
更早的 `patch_v796`/`v859–v862` 属面板线，已由 `artifacts/panel/` 覆盖，不收。
v1048–v1092 的逐版说明没有随仓文字（当时的进度记录不进仓），脚本本身是自解释的。

## 关键版本（结局段）

| 版本 | 干了什么 | 读数/结论 |
|---|---|---|
| v1193 | 探针环指认 `g0245d_force_write`（sleh.c user-abort 原地加写权限） | 共享页污染真凶 |
| v1194 | 该路径改交 `vm_fault` 做真 COW | `pa 0xa60c1 → 0xacc0e` |
| v1195 | 全部用户写缺页走 COW + 同页重复熔断 | **fsck 通过**；前移到 `mount-phase-1 exit(77)` |
| v1196 | fd1/2 write 探针 | `uw_n=0`（无效） |
| v1197 / v1197b | 在 `unix_syscall` 埋失败环；首版锚点不唯一（64/32 两条 AUDIT 路径） | 未进镜像，白刷 |
| v1198 | 唯一锚点 hook 生效 | fsc 环 32 槽被 ENOENT 打满 |
| v1199 | 过滤 `pid>=3 && errno!=ENOENT` | 6 条，末条 `sc=167 mount bindfs err=1 EPERM` |
| v1200 | `amfi==NULL` 分支放行 + 记名（`g0245d_ent_allow`） | 仍 77；`fsc_n/ent_n=0` 是窗口外假 0 |
| v1201 | 滚动环 `&31` + 槽位直读 | 29 槽有数，`slot28 sc=167 err=1` → `amfi != NULL` |
| v1202 | 放行挪到 AMFI **查询失败**分支；fsc/ent 数组挪进 64KB 窗 | 已入树，**未编译** |

## 不进仓的东西

按 `docs/PUBLISHING.md`：boot 镜像（`vNNNN-boot.img` 及原厂 `stock-boot.img`）、
EDL 原始读数 dump（`vals-*.bin`）、`watch/guard/all*.out` 运行日志、每版解析输出
`p*.txt`、`nm*.txt`（84 份 / 198 MB，可由内核镜像重出）、截屏、未跟踪文件实体
（存储头等，仅留 `.list`）。

> 注：`patchNNNN.py` 里的 `$HOME/...` 路径是按 `scripts/desensitize.py` 的规则改写后的
> 形态（`$HOME`、`<win-home>`、`<session>`、`$G0245D_SERIAL`），只作方法参考——
> 要再跑得按 `docs/bringup/HANDOFF-2027-01-01.md` 第 5 节换成自己的布局。
