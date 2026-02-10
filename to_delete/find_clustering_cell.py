import json

with open('Cost_of_Speed-5.ipynb', encoding='utf-8') as f:
    nb = json.load(f)

# Find cell with clustering/StandardScaler
for i, cell in enumerate(nb['cells']):
    source = ''.join(cell.get('source', []))
    if 'StandardScaler' in source and 'fit_transform' in source:
        print(f"Found clustering in cell {i}")
        lines = source.split('\n')
        
        # Find the problem area
        for j, line in enumerate(lines):
            if 'X_scaled = scaler.fit_transform' in line:
                start = max(0, j - 15)
                end = min(len(lines), j + 10)
                print(f"\nContext (lines {start} to {end}):")
                for k in range(start, end):
                    prefix = ">>>" if k == j else "   "
                    print(f"{prefix} {k:3d}: {lines[k][:80]}")
                break
        break

