"""
Verification script for LaTeX paper compilation
Checks that all referenced figures and tables exist
"""
import re
import os
from pathlib import Path

def extract_references(tex_file):
    """Extract figure and table references from LaTeX file"""
    with open(tex_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract figure references
    fig_refs = re.findall(r'\\includegraphics.*?\{([^}]+)\}', content)
    
    # Extract table input references
    table_refs = re.findall(r'\\input\{([^}]+\.tex)\}', content)
    
    # Extract label references
    label_refs = re.findall(r'\\ref\{([^}]+)\}', content)
    
    return fig_refs, table_refs, label_refs

def check_files_exist(file_list, base_path='.'):
    """Check if files exist"""
    missing = []
    existing = []
    
    for file in file_list:
        # Try different possible paths
        possible_paths = [
            Path(file),
            Path(base_path) / file,
            Path(base_path) / 'Output' / file,
            Path(base_path) / 'sections' / file
        ]
        
        found = False
        for path in possible_paths:
            if path.exists():
                existing.append(str(path))
                found = True
                break
        
        if not found:
            missing.append(file)
    
    return existing, missing

def main():
    print("="*80)
    print("PAPER VERIFICATION SCRIPT")
    print("="*80)
    
    # Check main LaTeX file
    main_file = 'the_hidden_costs_of_speed_REVISED.tex'
    
    if not os.path.exists(main_file):
        print(f"\n[ERROR] ERROR: Main file '{main_file}' not found!")
        return
    
    print(f"\n[OK] Found main file: {main_file}")
    
    # Extract references
    print("\nExtracting references...")
    fig_refs, table_refs, label_refs = extract_references(main_file)
    
    print(f"\nFound {len(fig_refs)} figure references")
    print(f"Found {len(table_refs)} table/section input references")
    print(f"Found {len(label_refs)} label references")
    
    # Check figures
    print("\n" + "="*80)
    print("CHECKING FIGURES")
    print("="*80)
    existing_figs, missing_figs = check_files_exist(fig_refs)
    
    print(f"\n[OK] Existing figures: {len(existing_figs)}")
    for fig in existing_figs[:5]:  # Show first 5
        print(f"  • {fig}")
    if len(existing_figs) > 5:
        print(f"  ... and {len(existing_figs) - 5} more")
    
    if missing_figs:
        print(f"\n[ERROR] Missing figures: {len(missing_figs)}")
        for fig in missing_figs:
            print(f"  • {fig}")
    else:
        print("\n[OK] All figures found!")
    
    # Check table/section files
    print("\n" + "="*80)
    print("CHECKING SECTIONS AND TABLES")
    print("="*80)
    existing_tables, missing_tables = check_files_exist(table_refs)
    
    print(f"\n[OK] Existing files: {len(existing_tables)}")
    for table in existing_tables:
        print(f"  • {table}")
    
    if missing_tables:
        print(f"\n[ERROR] Missing files: {len(missing_tables)}")
        for table in missing_tables:
            print(f"  • {table}")
    else:
        print("\n[OK] All section/table files found!")
    
    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    
    total_refs = len(fig_refs) + len(table_refs)
    total_found = len(existing_figs) + len(existing_tables)
    total_missing = len(missing_figs) + len(missing_tables)
    
    print(f"\nTotal references: {total_refs}")
    print(f"  [OK] Found: {total_found}")
    print(f"  [ERROR] Missing: {total_missing}")
    
    if total_missing == 0:
        print("\n[SUCCESS] ALL REFERENCES VERIFIED - READY TO COMPILE!")
        return True
    else:
        print(f"\n[WARNING] {total_missing} missing references - fix before compiling")
        return False

if __name__ == "__main__":
    success = main()
    
    if success:
        print("\n" + "="*80)
        print("NEXT STEPS")
        print("="*80)
        print("\n1. Compile with pdflatex:")
        print("   pdflatex the_hidden_costs_of_speed_REVISED.tex")
        print("\n2. Generate bibliography:")
        print("   bibtex the_hidden_costs_of_speed_REVISED")
        print("\n3. Compile again (twice):")
        print("   pdflatex the_hidden_costs_of_speed_REVISED.tex")
        print("   pdflatex the_hidden_costs_of_speed_REVISED.tex")

