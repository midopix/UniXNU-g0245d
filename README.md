# UniXNU-g0245d

Gree G0245D (格力手机·色界) device repository for UniXNU, format 2.

- Board: `g0245d`, SoC `msm8996`, OS profile `ios-16.5-20F66` (XNU 8796, 4 KiB pages).
- Build: `./unixnu defconfig g0245d_defconfig -D ../UniXNU-g0245d` then
  `fetch`, `status --json`, `tree`, `build kernel`.
- SoC support: `UniXNU-msm8996-common` (local override in `local.toml` until published).

## Status

Bring-up runs ahead of the configuration stage; the running log is
[`docs/bringup-status.md`](docs/bringup-status.md).

As of 2027-01-01 (v1202): the kernel boots to launchd, fsck passes since
v1195, and `mount-phase-1` stops with exit(77) — `mount(2)` of `bindfs`
returns `EPERM` at the `com.apple.private.bindfs-allow` entitlement gate.
v1202 relaxes the AMFI query-failure branch to record and allow the
entitlement; it is patched into the tree and awaits its build.

- Full hand-off: [`docs/handoff-2027-01-01.md`](docs/handoff-2027-01-01.md)
- Per-version kernel tree-edit scripts (v1048–v1202) and the consolidated
  kernel-state diff: [`artifacts/bringup/`](artifacts/bringup/)
- What may and may not be published here: [`docs/PUBLISHING.md`](docs/PUBLISHING.md)
