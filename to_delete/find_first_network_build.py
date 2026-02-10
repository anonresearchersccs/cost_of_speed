import json

with open('Cost_of_Speed-6.ipynb', encoding='utf-8') as f:
    nb = json.load(f)

print("Buscando TODAS las construcciones de network_2017_multi...\n")

for i, cell in enumerate(nb['cells']):
    source = ''.join(cell.get('source', []))
    
    if 'builder.build_network' in source and ('1990' in source or '2017' in source):
        print(f"\nCell {i}: Network construction")
        lines = source.split('\n')
        
        # Find the build_network calls
        for j, line in enumerate(lines):
            if 'build_network(' in line:
                # Show context
                for k in range(j, min(j+7, len(lines))):
                    print(f"  {k}: {lines[k][:75]}")
                print()






