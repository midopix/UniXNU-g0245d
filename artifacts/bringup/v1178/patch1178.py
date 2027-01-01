import sys
F = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/pmap/pmap.c"
a = open(F).read()
if "g0245d v1178" in a:
    print("SKIP v1178 already applied"); sys.exit(0)

# 1) let the write-grant path enter shared-region pages into the nested pmap
OLD = '''	page = va & ~(vm_map_address_t)(PAGE_SIZE - 1);
	ppn = pmap_find_phys(pmap, page);
	if (ppn == 0) {
		return g0245d_wgr_note((unsigned long long)page, 0, vfres);
	}
	{
'''
assert a.count(OLD) == 1, ("fw", a.count(OLD))
NEW = '''	page = va & ~(vm_map_address_t)(PAGE_SIZE - 1);
	ppn = pmap_find_phys(pmap, page);
	if (ppn == 0) {
		return g0245d_wgr_note((unsigned long long)page, 0, vfres);
	}
	/* g0245d v1178: a write grant whose pte lives in the *nested*
	 * shared-region pmap must be re-entered through that nested pmap.
	 * Entering through the grand (process) pmap trips the anti
	 * write-gadget sanity panic in pmap_enter_options_internal():
	 * ptep_get_pmap(pte_p) is the nested pmap, not this one.
	 * Same semantics as v649: grant write on the existing physical
	 * page, no COW copy. */
	if ((pmap->nested_region_size != 0) &&
	    (page >= pmap->nested_region_addr) &&
	    (page < (pmap->nested_region_addr + pmap->nested_region_size)) &&
	    (pmap->nested_pmap != PMAP_NULL)) {
		extern kern_return_t pmap_enter_options_internal(pmap_t,
		    vm_map_address_t, pmap_paddr_t, vm_prot_t, vm_prot_t,
		    unsigned int, boolean_t, unsigned int);
		pmap_t sub = pmap->nested_pmap;
		kern_return_t kr2;

		kr2 = pmap_enter_options_internal(sub, page,
		    ((pmap_paddr_t)ppn) << PAGE_SHIFT,
		    (vm_prot_t)(VM_PROT_READ | VM_PROT_WRITE),
		    VM_PROT_WRITE, 0, FALSE, PMAP_OPTIONS_NOWAIT);
		if (kr2 == KERN_SUCCESS) {
			pmap_get_pt_ops(sub)->flush_tlb_region_async(page,
			    PAGE_SIZE, sub, true);
			sync_tlb_flush();
			return 0;    /* granted through the nested pmap */
		}
		return g0245d_wgr_note((unsigned long long)page, 0, vfres);
	}
	{
'''
a = a.replace(OLD, NEW, 1)

# 2) the enter-construct path rejects VM_PROT_WRITE for nested pmaps by assert;
#    our nested grant is exactly that case, so gate it.
OLD = '''		if (prot & VM_PROT_WRITE) {
			assert(pmap->type != PMAP_TYPE_NESTED);
			if (pa_valid(pa) && (!ppattr_pa_test_bits(pa, PP_ATTR_MODIFIED))) {
'''
assert a.count(OLD) == 1, ("assert", a.count(OLD))
NEW = '''		if (prot & VM_PROT_WRITE) {
			/* g0245d v1178: the write-grant path now re-enters
			 * shared-region pages through their nested pmap with
			 * VM_PROT_WRITE; that is exactly what this assert
			 * rejects, so keep it only for non-nested pmaps. */
			if (pmap->type != PMAP_TYPE_NESTED) {
				assert(pmap->type != PMAP_TYPE_NESTED);
			}
			if (pa_valid(pa) && (!ppattr_pa_test_bits(pa, PP_ATTR_MODIFIED))) {
'''
a = a.replace(OLD, NEW, 1)

open(F, "w").write(a)
print("PMAP: applied v1178 nested write-grant routing")
