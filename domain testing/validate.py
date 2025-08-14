import json

with open(r'c:\Users\aksha\Desktop\All domains\domain testing\Purchase Management.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f'Total entities: {len(data)}')
for i, entity in enumerate(data):
    name = entity.get('name', 'UNNAMED')
    fields_count = len(entity.get('fields', []))
    rels_count = len(entity.get('relationships', []))
    print(f'{i+1}. {name} - Fields: {fields_count} - Relationships: {rels_count}')
    
    # Check for required properties
    required_props = ['name', 'label', 'description', 'type', 'fields']
    missing = [prop for prop in required_props if prop not in entity]
    if missing:
        print(f'   MISSING: {missing}')

print('\nValidation complete!')
