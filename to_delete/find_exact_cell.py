import json

with open('Cost_of_Speed-6.ipynb', encoding='utf-8') as f:
    nb = json.load(f)

# Find cell with this specific check
for i, cell in enumerate(nb['cells']):
    source = ''.join(cell.get('source', []))
    
    if "if 'network_2017_multi' not in globals() or 'network_1990_multi' not in globals():" in source:
        print(f"Found in cell {i}")
        print(f"\nShowing lines around the check:")
        
        lines = source.split('\n')
        for j, line in enumerate(lines):
            if 'network_2017_multi' in line and 'not in globals' in line:
                start = max(0, j-2)
                end = min(len(lines), j+20)
                for k in range(start, end):
                    print(f"{k:3d}: {lines[k][:80]}")
                break
        break






