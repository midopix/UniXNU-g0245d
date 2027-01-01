# Pinned record-validation inputs

This directory makes the Device documentation check independent of upstream drift.

- `upstream/scripts/porting-record.py` and `upstream/components.toml` are copies of
  UniXNU/UniXNU at the schema commit recorded in `pins.toml`. They are never edited here.
- `fork/components.toml` is the tested component catalog for this board. It adds the
  single `Msm8996Platform` entry supplied by the midopix msm8996 SoC feed, which the
  strict upstream catalog does not carry.
- `pins.toml` records the SHA-256 of every pinned input. `scripts/check-repository.py`
  verifies those hashes before using the files.

The official reusable workflow reads upstream's own `components.toml` and fails with
`device: unknown component Msm8996Platform`. The local check builds a temporary tools
root from the pinned files, so the unchanged official checker runs with a catalog
that knows this board. This is an explicit compatibility mode: it does not claim that
stock upstream main accepts the MSM8996 additions. Repository CI cannot prove kernel
or firmware reproducibility.

To refresh a pin, replace the file and its hash in `pins.toml` in the same commit,
then run `python3 scripts/check-repository.py`. See `ci/LICENSE` for the upstream
BSD-2-Clause-Patent license.
