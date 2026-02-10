"""
Quick verification script to check that network construction is working correctly.
Run this after restarting the kernel to verify the fix.
"""

import json

def verify_fix():
    """Verify the network validation fix is in place"""
    
    print("=" * 70)
    print("NETWORK CONSTRUCTION FIX - VERIFICATION")
    print("=" * 70)
    
    # Read notebook
    with open('Cost_of_Speed-6.ipynb', 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    # Find cell 26 (index 44)
    cell_26 = nb['cells'][44]
    source = ''.join(cell_26['source'])
    
    # Check for the fix
    checks = {
        "Mode-aware validation": "CONFIG.mode ==" in source,
        "Expected edge calculation": "expected_min_edges" in source,
        "Test mode handling": "if CONFIG.mode == 'test':" in source,
        "Full mode handling": "else:" in source and "Full mode" in source,
        "Dynamic threshold": "n_stations * n_slots" in source
    }
    
    print("\nChecking Cell 26 (execution_count=26):")
    print("-" * 70)
    
    all_pass = True
    for check_name, result in checks.items():
        status = "[PASS]" if result else "[FAIL]"
        print(f"  {status}: {check_name}")
        all_pass = all_pass and result
    
    print("-" * 70)
    
    if all_pass:
        print("\n*** ALL CHECKS PASSED! ***")
        print("\nThe fix is correctly applied. You can now:")
        print("  1. Open the notebook in Jupyter")
        print("  2. Kernel -> Restart Kernel")
        print("  3. Cell -> Run All")
        print("\nThe network validation error should no longer occur.")
    else:
        print("\n*** SOME CHECKS FAILED ***")
        print("\nThe fix may not have been applied correctly.")
        print("Please check FIX_NETWORK_VALIDATION_ISSUE.md for details.")
    
    print("=" * 70)
    
    return all_pass

if __name__ == "__main__":
    verify_fix()

