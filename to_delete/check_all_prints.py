import json

with open('Cost_of_Speed-5.ipynb', encoding='utf-8') as f:
    nb = json.load(f)

cell_36 = nb['cells'][36]
source = ''.join(cell_36.get('source', []))
lines = source.split('\n')

# Find ALL prints with problematic variables
print("Searching for problematic prints...")
problematic = ['agg_mean', 'agg_lower', 'agg_upper', 'cv']

for var in problematic:
    print(f"\nSearching for '{var}':")
    for i, line in enumerate(lines):
        if var in line:
            print(f"  Line {i}: {line.strip()[:100]}")

