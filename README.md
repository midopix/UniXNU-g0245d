# UniXNU-g0245d

Gree G0245D (格力手机·色界) device repository for UniXNU, format 2.

- Board: `g0245d`, SoC `msm8996`, OS profile `ipados-17.7.11-21H461`.
- Build: `./unixnu defconfig g0245d_defconfig -D ../UniXNU-g0245d` then
  `fetch`, `status --json`, `tree`, `build kernel`.
- SoC support: `UniXNU-msm8996-common` (local override in `local.toml` until published).
- Status: configuration stage only; no hardware drivers yet (UFS, display, input, GPU).
