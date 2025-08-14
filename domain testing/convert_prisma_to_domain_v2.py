import re
import json

TYPE_COMPONENT_MAP = {
    "String": ("string", "TextField"),
    "Int": ("integer", "NumberField"),
    "Float": ("float", "NumberField"),
    "Boolean": ("boolean", "CheckboxField"),
    "DateTime": ("datetime", "DateTimeField"),
    "Json": ("json", "TextArea"),
    "Decimal": ("decimal", "NumberField"),
}

def get_status_field():
    return {
        "name": "status",
        "label": "Status",
        "type": "string",
        "componentType": "StatusField",
        "isOptional": False,
        "defaultValue": "ACTIVE",
        "description": "Current status of the entity",
        "isVisible": True,
        "validations": [
            {
                "rule": "enum",
                "items": [
                    {"label": "Active", "value": "ACTIVE"},
                    {"label": "Inactive", "value": "INACTIVE"}
                ],
                "errorMessage": "Please select a valid status."
            }
        ]
    }

def clean_related_entity_name(name):
    return name.replace("[]", "")

def extract_all_relations(prisma_schema_text):
    """
    First pass: Extract all @relation declarations to understand named relations
    """
    relations_registry = {}
    
    # Find all @relation patterns in the entire schema
    relation_patterns = re.findall(r'@relation\("([^"]+)"[^)]*\)', prisma_schema_text)
    for relation_name in relation_patterns:
        if relation_name not in relations_registry:
            relations_registry[relation_name] = []
    
    print(f"Found named relations: {list(relations_registry.keys())}")
    return relations_registry

def parse_field_line(line, model_name, relations_registry, unique_fk_fields=None):
    """
    Parse a single field line and determine if it's a relation
    """
    line = line.strip()
    if not line or line.startswith('//') or line.startswith('@@'):
        return None
    
    # Skip standard fields
    if any(excl in line for excl in ['id ', 'createdAt', 'updatedAt', 'createdBy', 'updatedBy']):
        return None
    
    parts = line.split()
    if len(parts) < 2:
        return None
    
    field_name = parts[0]
    field_type_raw = parts[1]
    is_optional = field_type_raw.endswith('?')
    field_type_clean = field_type_raw.rstrip('?').rstrip('[]').strip()
    
    # Check if it's a scalar array
    is_scalar_array = field_type_raw.endswith('[]') and field_type_clean in TYPE_COMPONENT_MAP
    if is_scalar_array:
        return {
            'type': 'scalar_array',
            'field_name': field_name,
            'field_type_raw': field_type_raw,
            'field_type_clean': field_type_clean,
            'is_optional': is_optional
        }
    
    # Check for @relation decorator
    relation_match = re.search(r'@relation\(([^)]*)\)', line)
    if relation_match:
        relation_args = relation_match.group(1)
        print(f"  Found relation: {field_name} with args: {relation_args}")
        
        # Extract relation name (first quoted string)
        relation_name_match = re.search(r'"([^"]+)"', relation_args)
        relation_name = relation_name_match.group(1) if relation_name_match else None
        
        # Check if it has fields (foreign key side)
        has_fields = 'fields:' in relation_args
        
        # Determine relation type
        if field_type_raw.endswith('[]'):
            relation_type = "one-to-many"
        elif has_fields:
            relation_type = "many-to-one"
        else:
            relation_type = "one-to-one"
          # Extract foreign key if present
        foreign_key = None
        is_unique_fk = False
        if has_fields:
            fields_match = re.search(r'fields:\s*\[([^\]]+)\]', relation_args)
            if fields_match:
                foreign_keys = [f.strip() for f in fields_match.group(1).split(',')]
                foreign_key = foreign_keys[0] if len(foreign_keys) == 1 else foreign_keys                # Check if the foreign key field has @unique constraint
                # We need to look for this field in the current model to see if it's unique
                if len(foreign_keys) == 1 and unique_fk_fields:
                    fk_field = foreign_keys[0]
                    is_unique_fk = f"{model_name}.{fk_field}" in unique_fk_fields
                else:
                    is_unique_fk = False
        
        return {
            'type': 'relation',
            'field_name': field_name,
            'field_type_raw': field_type_raw,
            'field_type_clean': field_type_clean,
            'is_optional': is_optional,
            'relation_name': relation_name,
            'relation_type': relation_type,
            'foreign_key': foreign_key,
            'has_fields': has_fields,
            'is_unique_fk': is_unique_fk
        }
    
    # Check if it's an implicit relation (type not in TYPE_COMPONENT_MAP)
    if field_type_clean not in TYPE_COMPONENT_MAP:
        if field_type_raw.endswith('[]'):
            relation_type = "one-to-many"
        elif is_optional:
            relation_type = "one-to-one"
        else:
            relation_type = "many-to-one"
        
        return {
            'type': 'relation',
            'field_name': field_name,
            'field_type_raw': field_type_raw,
            'field_type_clean': field_type_clean,
            'is_optional': is_optional,
            'relation_name': None,  # No explicit name
            'relation_type': relation_type,
            'foreign_key': None,
            'has_fields': False
        }
    
    # Regular scalar field
    return {
        'type': 'scalar',
        'field_name': field_name,
        'field_type_raw': field_type_raw,
        'field_type_clean': field_type_clean,
        'is_optional': is_optional,
        'is_unique': '@unique' in line
    }

def parse_prisma_models(prisma_schema_text, feature_name="Domain"):
    """
    Convert Prisma schema to domain JSON format with proper relation name handling
    """
    # First pass: extract named relations and identify unique foreign keys
    relations_registry = extract_all_relations(prisma_schema_text)
    
    # Extract unique foreign key fields to help identify one-to-one relationships
    unique_fk_fields = set()
    models = re.findall(r'model\s+(\w+)\s*{([^}]*)}', prisma_schema_text, re.DOTALL)
    for model_name, model_content in models:
        lines = model_content.strip().split('\n')
        for line in lines:
            line = line.strip()
            if '@unique' in line and line.split():
                # Extract field name
                parts = line.split()
                if len(parts) >= 2:
                    field_name = parts[0]
                    if field_name.endswith('Id') or '@unique' in line:
                        unique_fk_fields.add(f"{model_name}.{field_name}")
    
    print(f"Found unique foreign key fields: {unique_fk_fields}")
    
    # Build a registry for bidirectional relationship names
    relationship_names_registry = {}
    
    # Analyze all relations to determine consistent naming
    for model_name, model_content in models:
        lines = model_content.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line and not line.startswith('//'):
                field_info = parse_field_line(line, model_name, relations_registry, unique_fk_fields)
                if field_info and field_info['type'] == 'relation':
                    related_entity = clean_related_entity_name(field_info['field_type_clean'])
                    
                    # Create a consistent relationship identifier
                    if field_info['relation_name']:
                        # Named relation - use the explicit name
                        rel_key = field_info['relation_name']
                        relationship_names_registry[f"{model_name}->{related_entity}"] = rel_key
                        relationship_names_registry[f"{related_entity}->{model_name}"] = rel_key
                    else:
                        # Implicit relation - create consistent bidirectional name
                        sorted_models = sorted([model_name.lower(), related_entity.lower()])
                        
                        # For one-to-one relations, use sorted model names
                        if (field_info['relation_type'] == "one-to-one" or 
                            (field_info['relation_type'] == "many-to-one" and field_info.get('is_unique_fk', False))):
                            rel_key = f"{sorted_models[0]}_{sorted_models[1]}"
                        else:
                            # For one-to-many/many-to-one, use a consistent pattern
                            # The side with the foreign key determines the naming
                            if field_info['has_fields'] or field_info['relation_type'] == "many-to-one":
                                # This side has the foreign key
                                rel_key = f"{model_name.lower()}_{related_entity.lower()}"
                            else:
                                # The other side likely has the foreign key
                                rel_key = f"{related_entity.lower()}_{model_name.lower()}"
                        
                        # Store bidirectional mapping
                        relationship_names_registry[f"{model_name}->{related_entity}"] = rel_key
                        relationship_names_registry[f"{related_entity}->{model_name}"] = rel_key
    
    print(f"Relationship names registry: {relationship_names_registry}")
    
    model_blocks = re.findall(r'model\s+(\w+)\s*{([^}]*)}', prisma_schema_text, re.DOTALL)
    entities_dict = {}

    for model_name, body in model_blocks:
        print(f"\nProcessing model: {model_name}")
        
        entity = {
            "name": model_name,
            "label": model_name,
            "description": "",
            "type": "entity",
            "uniqueFields": [],
            "isHistory": True,
            "publish": False,
            "publishSettings": {
                "domain": False,
                "action": False,
                "model": False,
                "page": {
                    "component": [],
                    "isCreate": False,
                    "isUpdate": False,
                    "isDetail": False,
                    "isDelete": False,
                    "isSearch": False,
                    "views": []
                }
            },
            "isRecommendationEnabled": False,
            "fields": [],
            "relationships": [],
            "constraints": []
        }

        # Handle composite unique constraints
        composite_uniques = re.findall(r'@@unique\(\[([^\]]+)\]\)', body)
        for unique_fields_str in composite_uniques:
            unique_fields = [f.strip() for f in unique_fields_str.split(',')]
            entity["constraints"].append({
                "type": "unique",
                "fields": unique_fields,
                "description": f"Composite unique constraint on {', '.join(unique_fields)}"
            })

        # Remove composite unique constraints from body
        body = re.sub(r'@@unique\(\[[^\]]+\]\)', '', body)

        # Extract relation fields to exclude from scalar processing
        relation_fields_to_exclude = set()
        relation_field_refs = re.findall(r'@relation\([^)]*fields:\s*\[([^\]]+)\][^)]*\)', body)
        for ref_fields in relation_field_refs:
            fields = [f.strip() for f in ref_fields.split(',')]
            relation_fields_to_exclude.update(fields)

        # Process each line/field
        lines = body.strip().split('\n')
        for line in lines:
            if not line.strip():
                continue
            
            field_name_match = re.match(r'\s*(\w+)\s+', line)
            if field_name_match:
                field_name = field_name_match.group(1)
                if field_name in relation_fields_to_exclude:
                    continue            
            field_info = parse_field_line(line, model_name, relations_registry, unique_fk_fields)
            if not field_info:
                continue
            
            if field_info['type'] == 'relation':
                # Process relation
                related_entity = clean_related_entity_name(field_info['field_type_clean'])
                
                # Use the consistent relationship name from registry
                relationship_key = f"{model_name}->{related_entity}"
                relationship_name = relationship_names_registry.get(relationship_key, f"{model_name.lower()}_{field_info['field_name'].lower()}")
                
                rel_obj = {
                    "type": field_info['relation_type'],
                    "relatedEntity": related_entity,
                    "relationshipName": relationship_name,
                    "fieldName": field_info['field_name'],
                    "isOptional": field_info['is_optional'],
                    "feature": feature_name
                }
                  # Add foreign key info for many-to-one and one-to-one relations that have foreign keys
                if field_info['relation_type'] in ["many-to-one", "one-to-one"] and field_info['has_fields']:
                    if field_info['foreign_key']:
                        rel_obj["key"] = field_info['foreign_key']
                    else:
                        rel_obj["key"] = f"{field_info['field_name']}Id"
                    rel_obj["fields"] = "id"
                
                entity["relationships"].append(rel_obj)
                print(f"  Added {field_info['relation_type']} relation: {field_info['field_name']} -> {related_entity} (name: {relationship_name})")
            
            elif field_info['type'] == 'scalar_array':
                # Process scalar array
                json_type, base_component_type = TYPE_COMPONENT_MAP.get(field_info['field_type_clean'], ("string", "TextField"))
                
                if base_component_type == "TextField":
                    component_type = "TagField"
                elif base_component_type == "NumberField":
                    component_type = "MultiNumberField"
                else:
                    component_type = f"Multi{base_component_type}"
                
                json_type = f"array<{json_type}>"
                
                validations = []
                if not field_info['is_optional']:
                    validations.append({
                        "rule": "required",
                        "errorMessage": f"{field_info['field_name'].replace('_', ' ').title()} is required."
                    })
                
                field_json = {
                    "name": field_info['field_name'],
                    "label": field_info['field_name'].replace('_', ' ').title(),
                    "type": json_type,
                    "componentType": component_type,
                    "isOptional": field_info['is_optional'],
                    "description": "",
                    "isVisible": True,
                    "validations": validations
                }
                
                entity["fields"].append(field_json)
                print(f"  Added scalar array: {field_info['field_name']} -> {json_type}")
            
            elif field_info['type'] == 'scalar':
                # Process regular scalar field
                json_type, component_type = TYPE_COMPONENT_MAP.get(field_info['field_type_clean'], ("string", "TextField"))
                
                validations = []
                if not field_info['is_optional']:
                    validations.append({
                        "rule": "required",
                        "errorMessage": f"{field_info['field_name'].replace('_', ' ').title()} is required."
                    })
                
                # Phone validation
                if any(keyword in field_info['field_name'].lower() for keyword in ["phone", "contact"]):
                    validations.append({
                        "rule": "regex",
                        "value": r"^(\+91)?[6-9]\d{9}$",
                        "errorMessage": "Enter a valid phone number (e.g., +919876543210 or 9876543210)"
                    })
                
                # Email validation
                if field_info['field_name'].lower() == "email":
                    validations.append({
                        "rule": "regex",
                        "value": r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$",
                        "errorMessage": "Enter a valid email format like name@example.com"
                    })
                
                # Unique constraints
                if field_info.get('is_unique', False):
                    entity["uniqueFields"].append(field_info['field_name'])
                    entity["constraints"].append({
                        "type": "unique",
                        "fields": [field_info['field_name']],
                        "description": f"{field_info['field_name']} must be unique"
                    })
                
                field_json = {
                    "name": field_info['field_name'],
                    "label": field_info['field_name'].replace('_', ' ').title(),
                    "type": json_type,
                    "componentType": component_type,
                    "isOptional": field_info['is_optional'],
                    "description": "",
                    "isVisible": True,
                    "validations": validations
                }
                
                entity["fields"].append(field_json)

        # Add default status field if not present
        if not any(f["name"] == "status" for f in entity["fields"]):
            entity["fields"].append(get_status_field())

        entities_dict[model_name] = entity

    return list(entities_dict.values())

def main():
    input_file = 'Policy-Strategic-Planning-Management.prisma'
    output_file = 'Policy-Strategic-Planning-Management.json'

    # Extract feature name from filenameRisk-Management-Compliance
    feature_name = input_file.replace('.prisma', '').replace('_', ' ').title()

    with open(input_file, 'r', encoding='utf-8') as f:
        prisma_schema = f.read()

    print(f"Converting {input_file} to domain schema...")
    domain_schema = parse_prisma_models(prisma_schema, feature_name)

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(domain_schema, f, indent=2)

    print(f"\nDomain schema JSON generated and saved to {output_file}")
    print(f"Feature: {feature_name}")
    print(f"Total entities: {len(domain_schema)}")

if __name__ == "__main__":
    main()
