#!/bin/bash
set -u
T=<win-home>/UniWork/<session>/UniWorkSpace/IM/.tmp
V=1202
echo "== patch1194:"
echo "patch v1202 already applied (CLI run) - building only"
sed -e "s/V=1094/V=$V/" "$T/run1094.sh" > "$T/run1202.sh"
bash "$T/run1202.sh"
echo "BUILD_RC=$?"
K=$HOME/g0245d-clean/auto/v${V}-board/kernel.macho.v${V}
/usr/bin/llvm-nm "$K" > "$T/nm1202.txt" 2>/dev/null
grep -c "g0245d_" "$T/nm1202.txt"
BL=$(grep -m1 " _g0245d_ga_gate$" "$T/nm1202.txt" | awk '{print $1}')
BW=$(( (0x${BL: -8} & 0xffffffff) - 26816 ))
echo "WINBASE=$(printf 0x%08x $BW)"
for s in g0245d_ga_gate g0245d_ga_thr g0245d_ga_lr g0245d_ga_tick g0245d_ga_op g0245d_ga_arg g0245d_ga_i g0245d_ga_n g0245d_gw_rescue_n g0245d_pmsg g0245d_pcaller64 g0245d_pmsg_ok g0245d_gw_rescue_g g0245d_gw_rescue_h g0245d_nth_lock64 g0245d_nth_lockw0 g0245d_nth_around g0245d_nth_gate_w g0245d_p1_nthr64 g0245d_nth_state g0245d_nth_wev g0245d_dump_curthr64 g0245d_msx_err g0245d_mock_lk g0245d_devhit g0245d_diskhit g0245d_sysos g0245d_op_n g0245d_op_code g0245d_op_dir g0245d_op_path g0245d_sr g0245d_sig g0245d_rn g0245d_rcode g0245d_sigfc g0245d_op_a1 g0245d_op_a2 g0245d_op_a3 g0245d_op_a4 g0245d_op_a5 g0245d_rerr g0245d_rval g0245d_vault g0245d_vnprobe g0245d_csb g0245d_srm g0245d_srf g0245d_srg g0245d_p1 g0245d_p1n g0245d_p1a g0245d_run_upc4 g0245d_run_ux04 g0245d_vf_va4 g0245d_exc g0245d_exc_n g0245d_p1die g0245d_run_g21 g0245d_run_g22 g0245d_run_pc16 g0245d_run_x4_8 g0245d_run_sp4 g0245d_run_lr4 g0245d_run_pcnt g0245d_run_same_n g0245d_run_kpc8 g0245d_run_kus8 g0245d_run_kn8 g0245d_run_kbase g0245d_io_rq_lba g0245d_io_rq_cnt g0245d_io_rq_tick g0245d_io_rq_lr g0245d_io_rq_n g0245d_cm_wis g0245d_cm_wdb g0245d_cm_n g0245d_bm_tag g0245d_bm_a g0245d_bm_b g0245d_bm_seq g0245d_bm_freq g0245d_bm_cnt g0245d_cmd_ti g0245d_cmd_tclr g0245d_cmd_tpoll g0245d_ufsreg g0245d_upm_before g0245d_upm_try g0245d_upm_after g0245d_upm_bench g0245d_upm_bok g0245d_upm_log g0245d_upm_n g0245d_cso g0245d_cso_n g0245d_pb g0245d_pb_n g0245d_csa g0245d_csa_n g0245d_exc_pc4 g0245d_exc_lr4 g0245d_exc_x4 g0245d_exc_sp4 g0245d_exc_far4 g0245d_exc_esr4 g0245d_exc_exn4 g0245d_vff_va4 g0245d_vff_pc4 g0245d_vff_lr4 g0245d_vff_kr4 g0245d_vff_tick4 g0245d_vff_ty4 g0245d_vff_n g0245d_exi g0245d_exi_n g0245d_aii g0245d_aii_n g0245d_sdai g0245d_sdai_n g0245d_sdai_e g0245d_pmx g0245d_pmx_n g0245d_d0 g0245d_d1 g0245d_cowf g0245d_cowf_n g0245d_wfb g0245d_wfb_n g0245d_dyr g0245d_dyr_n g0245d_dy g0245d_dy_n g0245d_pei g0245d_pei_n g0245d_dys g0245d_dys_n g0245d_dyrp g0245d_dyrp_i g0245d_dstab_n g0245d_a2 g0245d_uw g0245d_uwl g0245d_uwf g0245d_uw_n g0245d_fsc g0245d_fscp g0245d_fsc_n g0245d_ent g0245d_ent_n; do
  L=$(grep -m1 " _${s}$" "$T/nm1202.txt" | awk '{print $1}')
  [ -n "$L" ] || { echo "MISSING $s"; exit 1; }
  lo=$((0x${L: -8} & 0xffffffff))
  off=$((lo - BW))
  echo "$s off=$off"
  case "$s" in g0245d_io_rq_*|g0245d_cm_*|g0245d_bm_*|g0245d_cmd_*|g0245d_upm_*|g0245d_ufsreg) echo "WIN2SYM $s nm=0x${L: -8}";; *)
    [ $off -ge 0 ] && [ $off -le 65000 ] || { echo "OUT_OF_WINDOW $s"; exit 1; };;
  esac
done
echo "ALL1202 DONE"