#!/usr/bin/env python3
"""
Detailed Analysis Tool for Generated Domain Schema
"""
import json
import sys
import os

def analyze_generated_schema(json_file):
    """
    Analyze the generated domain schema JSON file
    """
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"📊 DETAILED ANALYSIS OF {json_file}")
        print("=" * 60)
        
        print(f"\n🎯 SUMMARY:")
        print(f"   Total Entities: {len(data)}")
        
        # Count fields and relationships
        total_fields = sum(len(entity.get('fields', [])) for entity in data)
        total_relationships = sum(len(entity.get('relationships', [])) for entity in data)
        
        print(f"   Total Fields: {total_fields}")
        print(f"   Total Relationships: {total_relationships}")
        
        print(f"\n📝 ALL ENTITIES:")
        for i, entity in enumerate(data, 1):
            name = entity.get('name', 'Unknown')
            field_count = len(entity.get('fields', []))
            rel_count = len(entity.get('relationships', []))
            
            print(f"   {i:2d}. {name:<25} ({field_count:2d} fields, {rel_count:2d} relations)")
        
        print(f"\n🔍 ENTITY DETAILS (First 5):")
        for i, entity in enumerate(data[:5], 1):
            name = entity.get('name', 'Unknown')
            fields = entity.get('fields', [])
            relationships = entity.get('relationships', [])
            
            print(f"\n   {i}. {name}:")
            print(f"      Fields: {[f.get('name') for f in fields[:5]]}{'...' if len(fields) > 5 else ''}")
            print(f"      Relations: {[r.get('relatedEntity') for r in relationships[:3]]}{'...' if len(relationships) > 3 else ''}")
        
        # Check for incomplete entities
        print(f"\n⚠️  POTENTIAL ISSUES:")
        incomplete_entities = []
        for entity in data:
            if len(entity.get('fields', [])) == 1:  # Only status field
                incomplete_entities.append(entity.get('name'))
        
        if incomplete_entities:
            print(f"   Entities with minimal fields: {incomplete_entities}")
        else:
            print(f"   ✅ All entities have proper field definitions")
            
        # Check for array fields
        array_fields = []
        for entity in data:
            for field in entity.get('fields', []):
                if 'array<' in field.get('type', ''):
                    array_fields.append(f"{entity.get('name')}.{field.get('name')}")
        
        if array_fields:
            print(f"   ✅ Array fields detected: {array_fields}")
            
        return data
        
    except FileNotFoundError:
        print(f"❌ File not found: {json_file}")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ JSON decode error: {e}")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def split_entities_to_separate_files(json_file):
    """
    Split the large JSON into separate files for each entity
    """
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        output_dir = "entities"
        os.makedirs(output_dir, exist_ok=True)
        
        print(f"📂 Creating separate files for {len(data)} entities...")
        
        for entity in data:
            entity_name = entity.get('name', 'Unknown')
            output_file = f"{output_dir}/{entity_name}.json"
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(entity, f, indent=2)
            
            print(f"✅ {entity_name} → {output_file}")
        
        print(f"\n🎉 All entities split into {output_dir}/ directory")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    json_file = sys.argv[1] if len(sys.argv) > 1 else 'prisma_domain_schema_fixed.json'
    
    print("🔧 Choose an option:")
    print("1. Analyze schema (default)")
    print("2. Split into separate entity files")
    
    choice = input("Enter choice (1/2): ").strip() or "1"
    
    if choice == "2":
        split_entities_to_separate_files(json_file)
    else:
        analyze_generated_schema(json_file)
    split_entities_to_separate_files(json_file)

if __name__ == "__main__":
    main()
