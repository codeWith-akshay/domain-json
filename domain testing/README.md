# Prisma to Domain Converter - Complete Guide

## 📚 Code की समझ (Understanding the Code)

### 🎯 Purpose
यह tool **Prisma schema files को JSON domain structure** में convert करता है। यह specially useful है जब आपको:
- Prisma models को UI forms में convert करना हो
- Domain-driven design के लिए JSON schema चाहिए
- Multiple databases के लिए consistent schema structure चाहिए

### 🏗️ Code Structure

```
convert_prisma_to_domain.py
├── TYPE_COMPONENT_MAP          # Prisma types → JSON types mapping
├── get_status_field()          # Default status field generator
├── clean_related_entity_name() # Utility function
├── parse_prisma_models()       # Main conversion logic
├── convert_multiple_prisma_files() # Batch processing
├── analyze_prisma_schema()     # Schema analysis
└── main()                      # Entry point
```

## 🔧 कैसे काम करता है (How it Works)

### Step 1: Model Extraction
```python
model_blocks = re.findall(r'model\s+(\w+)\s*{([^}]*)}', prisma_schema_text, re.DOTALL)
```
- सभी Prisma models को extract करता है
- Model name और body को separately store करता है

### Step 2: Field Processing
```python
# Field types को identify करता है
field_type_raw = parts[1]
is_optional = field_type_raw.endswith('?')
field_type_clean = field_type_raw.rstrip('?').strip()
```

### Step 3: Relation Detection
```python
# Three types of relations detect करता है:
# 1. @relation annotation वाले
# 2. Array fields (One-to-Many)
# 3. Foreign key fields (Many-to-One)
```

### Step 4: JSON Generation
```python
# Final JSON structure generate करता है:
{
    "name": "EntityName",
    "fields": [...],
    "relationships": [...],
    "constraints": [...]
}
```

## 📝 Usage Examples

### 1. Basic Usage
```python
# Single file convert करना
python convert_prisma_to_domain.py
```

### 2. Multiple Files
```python
# Multiple files को batch में convert करना
from convert_prisma_to_domain import convert_multiple_prisma_files

files = ['Purchase Management.prisma', 'Inventory.prisma']
results = convert_multiple_prisma_files(files)
```

### 3. Custom Feature Name
```python
# Custom feature name के साथ
with open('myschema.prisma', 'r') as f:
    schema = f.read()

domain_schema = parse_prisma_models(schema, "My Custom Feature")
```

## 🎨 Output Format

### Field Structure
```json
{
    "name": "fieldName",
    "label": "Field Name",
    "type": "string",
    "componentType": "TextField",
    "isOptional": false,
    "validations": [
        {
            "rule": "required",
            "errorMessage": "Field is required."
        }
    ]
}
```

### Relationship Structure
```json
{
    "type": "many-to-one",
    "relatedEntity": "RelatedEntity",
    "relationshipName": "entity_field",
    "fieldName": "fieldName",
    "isOptional": false,
    "feature": "Feature Name"
}
```

## 🔍 Supported Prisma Features

### ✅ Supported
- [x] Basic field types (String, Int, Float, Boolean, DateTime)
- [x] Optional fields (?)
- [x] Unique fields (@unique)
- [x] Relations (@relation)
- [x] One-to-Many relations (arrays)
- [x] Many-to-One relations (foreign keys)
- [x] Composite unique constraints (@@unique)
- [x] Enums (as validations)

### ❌ Not Yet Supported
- [ ] Complex Prisma functions
- [ ] Database-specific types
- [ ] Advanced constraints
- [ ] Indexes (@index)

## 🛠️ Customization

### 1. Add New Field Types
```python
TYPE_COMPONENT_MAP = {
    "String": ("string", "TextField"),
    "MyCustomType": ("custom", "CustomField"),  # Add this
    # ... existing types
}
```

### 2. Custom Validations
```python
# Add custom validation logic in parse_prisma_models()
if field_name.lower() == "my_special_field":
    validations.append({
        "rule": "custom",
        "value": "my_custom_rule",
        "errorMessage": "Custom validation message"
    })
```

### 3. Custom Relationship Handling
```python
# Modify relationship detection logic
if field_name.endswith("_ref"):
    is_relation = True
    related_entity = field_name.replace("_ref", "")
```

## 🐛 Common Issues और Solutions

### Issue 1: Relations Not Detected
**Problem**: Some relations are treated as normal fields
**Solution**: Check if field has proper @relation annotation

### Issue 2: Wrong Field Types
**Problem**: Custom types not recognized
**Solution**: Add custom types to TYPE_COMPONENT_MAP

### Issue 3: Validation Errors
**Problem**: Generated JSON has validation issues
**Solution**: Check field naming conventions and ensure proper escaping

## 📊 Performance Tips

1. **Large Files**: Process large Prisma files in chunks
2. **Memory Usage**: Use streaming for very large schemas
3. **Batch Processing**: Use convert_multiple_prisma_files() for multiple files

## 🔧 Advanced Usage

### Configuration File
```python
# config.py
CONVERSION_CONFIG = {
    "default_feature": "My Domain",
    "include_status_field": True,
    "custom_validations": True,
    "export_format": "json"  # or "yaml", "xml"
}
```

### Error Handling
```python
try:
    domain_schema = parse_prisma_models(schema_text, feature_name)
except Exception as e:
    print(f"Conversion failed: {e}")
    # Handle error appropriately
```

## 🎯 Best Practices

1. **Naming**: Use descriptive feature names
2. **Validation**: Always validate generated JSON
3. **Backup**: Keep original Prisma files as backup
4. **Testing**: Test with sample data before production use
5. **Documentation**: Document custom modifications

## 📈 Future Enhancements

- [ ] Support for more Prisma features
- [ ] GUI interface
- [ ] Real-time conversion
- [ ] Integration with popular frameworks
- [ ] Custom output formats (YAML, XML)

---

**Made with ❤️ for Domain-Driven Development**
